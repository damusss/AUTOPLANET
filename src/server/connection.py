import json
import socket
import typing
from unittest import result

from src import shared
from src import constants

if typing.TYPE_CHECKING:
    from server.server import Server


class ClientConnection:
    def __init__(self, client_id, *args):
        self.client_id = client_id
        self.connected = True

    def mail(self, type_, data): ...


class SocketClientConnection(ClientConnection):
    def __init__(self, client_id, data, server):
        super().__init__(client_id, data, server)
        self.socket: socket.socket = data["socket"]
        self.server: Server = server
        self.recv_buffer = bytearray()

    def mail(self, type_, data):
        if not self.connected:
            return
        sock = {"type": type_, "data": data}
        sock = json.dumps(sock, separators=constants.JSON_SEPS) + "\n"
        try:
            self.socket.sendall(sock.encode("utf-8"))
        except ConnectionResetError:
            self.server.connection.recv_error(self.client_id, "failed to send mail")


class ServerConnection:
    def __init__(self, server):
        self.server: Server = server

    def frame(self): ...
    def close(self): ...


class SocketServerConnection(ServerConnection):
    def __init__(self, server):
        super().__init__(server)
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind((constants.SERVER_SOCKET_ADDR, constants.SERVER_SOCKET_PORT))
        self.socket.listen()
        self.socket.setblocking(False)
        shared.log(
            f"[S] Server socket initialized and bound to {constants.SERVER_SOCKET_ADDR}:{constants.SERVER_SOCKET_PORT}"
        )

    def close(self):
        self.socket.close()

    def put_mail(self, type_, client_id, data):
        if shared.Mail.validate(type_, data, cts=True):
            self.server.mailbox.put(shared.Mail(type_, client_id, data))
        # count how many times a client is invalid and disconnect it

    def listen_incoming_connections(self):
        try:
            conn, _addr = self.socket.accept()
            conn.setblocking(False)
            self.put_mail(constants.MAIL_CONNECT, None, {"socket": conn})
        except BlockingIOError:
            ...

    def recv_error(self, client_id, reason: str = "", kick=True):
        if kick:
            self.put_mail(constants.MAIL_DISCONNECT, client_id, {})
        if reason:
            shared.log(f"Client disconnected due to poll error: {reason}")

    def reject_illegal_constants(self, constant: str):
        raise ValueError(f"Illegal non-standard constant: {constant}")

    def poll_clients(self):
        for cid, client in list(self.server.clients.items()):
            connection = client.connection
            try:
                data_chunk = connection.socket.recv(constants.SOCKET_RECV)
            except BlockingIOError:
                continue
            except OSError as e:
                self.recv_error(cid, str(e))
                continue

            if not data_chunk:
                self.recv_error(cid, "missing data chunk")
                continue

            connection.recv_buffer.extend(data_chunk)

            messages_processed = 0
            while (
                messages_processed < constants.CLIENT_MAX_MESSAGES_PER_FRAME
            ):
                newline_idx = connection.recv_buffer.find(b"\n")
                if newline_idx == -1:
                    break

                if newline_idx > constants.CLIENT_MAX_LINE_BYTES:
                    connection.recv_buffer.clear()
                    self.recv_error(cid, "message line exceeds size limit")
                    break

                line = connection.recv_buffer[:newline_idx]
                del connection.recv_buffer[: newline_idx + 1]

                if not line.strip():
                    continue

                try:
                    raw_message = json.loads(
                        line.decode("utf-8"),
                        parse_constant=self.reject_illegal_constants,
                    )
                except (UnicodeDecodeError, ValueError, RecursionError) as e:
                    self.recv_error(cid, str(e), kick=False)
                    continue

                if not isinstance(raw_message, dict):
                    self.recv_error(
                        cid, "message root must be a dictionary", kick=False
                    )
                    continue

                mail_type = raw_message.get("type")
                mail_data = raw_message.get("data")

                if type(mail_type) is not int or not isinstance(mail_data, dict):
                    self.recv_error(cid, "invalid mail dictionary", kick=False)
                    continue

                self.put_mail(mail_type, cid, mail_data)
                messages_processed += 1

            if (
                b"\n" not in connection.recv_buffer
                and len(connection.recv_buffer) > constants.CLIENT_MAX_LINE_BYTES
            ):
                connection.recv_buffer.clear()
                self.recv_error(cid, "incomplete message exceeds buffer size limit")
            elif len(connection.recv_buffer) > constants.CLIENT_MAX_BUFFER_BYTES:
                connection.recv_buffer.clear()
                self.recv_error(cid, "receive buffer overflow")

    def frame(self):
        self.listen_incoming_connections()
        self.poll_clients()
