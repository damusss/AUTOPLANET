import json
import time
import socket
import typing
import psutil

from src import shared
from src import constants

if typing.TYPE_CHECKING:
    from src.client.client import Client


class Connection:
    def __init__(self, client):
        self.client: Client = client
        self.connected = False
        self.last_heartbeat = time.time()

    def mail(self, mail, data): ...
    def mail_connect(self): ...

    def frame(self):
        self.check_heartbeat()

    def disconnect(self):
        self.connected = False
        self.client.id = -1

    def mail_disconnect(self):
        self.mail(constants.MAIL_DISCONNECT, {})
        self.disconnect()

    def connection_accepted(self, mail):
        self.connected = True
        self.client.id = mail.client_id
        # self.mail(constants.MAIL_NAME, {"name": self.client.name})

    def force_disconnected(self):
        self.connected = False
        self.client.id = -1

    def check_heartbeat(self):
        if time.time() - self.last_heartbeat >= constants.HEARTBEAT:
            self.mail(constants.MAIL_HEARTBEAT, {"local_client_id": self.client.id})
            self.last_heartbeat = time.time()


class SocketConnection(Connection):
    def __init__(self, client):
        super().__init__(client)
        self.socket = None
        self.recv_buffer = bytearray()

    def mail(self, type_, data):
        if not self.connected:
            return
        sock = {"type": type_, "data": data}
        sock = json.dumps(sock, separators=constants.JSON_SEPS) + "\n"
        try:
            self.socket.sendall(sock.encode("utf-8"))
        except ConnectionResetError:
            self.force_disconnected()

    def mail_connect(self):
        if self.connected:
            return
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setblocking(False)
        self.socket.connect_ex(
            (constants.CLIENT_SOCKET_ADDR, constants.CLIENT_SOCKET_PORT)
        )
        # self.socket.connect(
        #    (constants.CLIENT_SOCKET_ADDR, constants.CLIENT_SOCKET_PORT)
        # )
        shared.log(
            f"[C] Client socket initialized and bound to {constants.CLIENT_SOCKET_ADDR}:{constants.CLIENT_SOCKET_PORT}"
        )

    def disconnect(self):
        super().disconnect()
        self.socket = None

    def force_disconnected(self):
        super().force_disconnected()
        self.socket = None
        self.recv_buffer.clear()

    def frame(self):
        if self.socket is None:
            return

        disconnected = False
        try:
            while True:
                data_chunk = self.socket.recv(constants.SOCKET_RECV)
                if not data_chunk:
                    disconnected = True
                    break
                self.recv_buffer.extend(data_chunk)
        except BlockingIOError:
            ...
        except OSError:
            disconnected = True

        while True:
            newline_idx = self.recv_buffer.find(b"\n")
            if newline_idx == -1:
                break

            line = self.recv_buffer[:newline_idx]
            del self.recv_buffer[: newline_idx + 1]

            if not line.strip():
                continue

            try:
                raw_message = json.loads(line.decode("utf-8"))
                if not isinstance(raw_message, dict):
                    continue
                mail_type = raw_message["type"]
                mail_data = raw_message["data"]
                if type(mail_type) is not int or not isinstance(mail_data, dict):
                    continue
            except UnicodeDecodeError, ValueError, KeyError, TypeError:
                continue

            if shared.Mail.validate(mail_type, mail_data):
                self.client.mailbox.put(
                    shared.Mail(mail_type, self.client.id, mail_data)
                )

        if disconnected:
            self.force_disconnected()
            return

        self.check_heartbeat()

    def is_tcp_port_listening(self, port: int, host: str) -> bool:
        target_ip = socket.gethostbyname(host)
        valid_ips = {target_ip, "0.0.0.0"}

        def matches(conn) -> bool:
            return (
                conn.status == psutil.CONN_LISTEN
                and bool(conn.laddr)
                and conn.laddr.port == port
                and conn.laddr.ip in valid_ips
            )

        try:
            return any(matches(c) for c in psutil.net_connections(kind="tcp4"))
        except psutil.AccessDenied:  # macOS without root
            for proc in psutil.process_iter():
                try:
                    if any(matches(c) for c in proc.net_connections(kind="tcp4")):
                        return True
                except (
                    psutil.NoSuchProcess,
                    psutil.AccessDenied,
                    psutil.ZombieProcess,
                ):
                    continue
            return False
