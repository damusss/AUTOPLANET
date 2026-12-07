import hmac
import psutil
import secrets
import hashlib
from queue import Queue

import pygame

from src import shared
from src import constants
from src import object_data
from src.server import god
from src.timerc import timerc
from src.object_data import BuildingOD
from src.server.world import World
from src.server.commands import CommandsDispatcher
from src.server.connection import (
    SocketClientConnection,
    SocketServerConnection,
)


class ClientInterface:
    def __init__(self, id_, data, server: "Server"):
        self.name = None
        self.personal_id = None
        self.id = id_

        self.server = server
        self.connection = SocketClientConnection(id_, data, server)
        self.last_heartbeat = pygame.time.get_ticks()

        self.owner = False
        self.pending_auth_nonce = None

        self.muted = False
        self.mute_time = None
        self.unmute_after = None

        self.kicked = False

    def kick(self):
        self.kicked = True
        self.server.connection.put_mail(constants.MAIL_DISCONNECT, self.id, {})

    def mute(self, seconds: float | None):
        was_muted = self.muted
        self.muted = True
        if seconds is not None:
            self.mute_time = pygame.time.get_ticks()
            self.unmute_after = seconds * 1000
        else:
            if was_muted:
                return
            self.mute_time = None
            self.unmute_after = None
        self.mail(
            constants.MAIL_MUTED_STATUS,
            muted=True,
            mute_time=shared.eval_absolute_delta(self.mute_time)
            if self.mute_time is not None
            else None,
            unmute_after_s=seconds,
        )

    def unmute(self):
        if not self.muted:
            return
        self.muted = False
        self.mute_time = None
        self.unmute_after = None
        self.mail(
            constants.MAIL_MUTED_STATUS,
            muted=False,
            mute_time=None,
            unmute_after_s=None,
        )

    def mail(self, type_, **data):
        self.connection.mail(type_, data)

    def heartbeat(self):
        self.last_heartbeat = pygame.time.get_ticks()


class Server:
    def __init__(self, client_pid, world_id, owner_secret_key):
        god.server = self
        object_data.load_all("assets/objects")
        self.abort = False
        self.client_PID = client_pid
        self.last_client_check = pygame.time.get_ticks()
        self.owner_secret_key = owner_secret_key
        self.owner_claimed = False
        self.free_client_id = 1
        self.mailbox: Queue[shared.Mail] = Queue()
        self.world = World(world_id)
        self.clients: dict[int, ClientInterface] = {}
        self.chat_messages: list[shared.ChatMessage] = []
        self.commands_dispatcher = CommandsDispatcher()
        self.connection = SocketServerConnection(self)
        self.frozen = False
        if self.client_PID is not None:
            shared.log(
                f"[S] Server started with offline localhost mode (client PID={self.client_PID})"
            )
        else:
            shared.log("[S] Server started with multiplayer mode")

    def freeze(self):
        if self.world.paused:
            self.world.unpause()
        self.frozen = True
        timerc.pause()
        shared.log("[S] Server frozen (no clients connected)")

    def unfreeze(self):
        self.frozen = False
        timerc.resume()
        shared.log("[S] Server unfrozen")

    def add_chat_message(
        self,
        sender: ClientInterface | None,
        message_text: str,
        kind: str,
        exclude_ids: set[int] | None = None,
        include_only_ids: set[int] | None = None,
        log_message=True,
        from_server=False,
        private=False,
    ):
        if sender is None:
            sender_id = -1
            sender_name = "server"
        else:
            sender_id = sender.id
            sender_name = sender.name
        if len(message_text) > constants.CHAT_MESSAGE_MAX_LENGTH:
            message_text = message_text[: constants.CHAT_MESSAGE_MAX_LENGTH]
        message = shared.ChatMessage(
            sender_id, sender_name, message_text, kind, private
        )
        if log_message:
            self.chat_messages.append(message)
            if len(self.chat_messages) >= constants.CHAT_MAX_LENGTH:
                self.chat_messages = self.chat_messages[
                    constants.CHAT_OVERFLOW_REMOVE_AMOUNT :
                ]
        if from_server or not message.is_secret:
            if include_only_ids is None:
                for client in self.clients.values():
                    if exclude_ids is not None and client.id in exclude_ids:
                        continue
                    client.mail(
                        constants.MAIL_NEW_MESSAGE, message=message.get_client_data()
                    )
            else:
                for include_id in include_only_ids:
                    client = self.clients.get(include_id, None)
                    if client is None:
                        continue
                    client.mail(
                        constants.MAIL_NEW_MESSAGE, message=message.get_client_data()
                    )
        if from_server:
            return
        if message.is_command:
            if sender.id not in self.world.players:
                return
            player = self.world.players[sender.id]
            self.commands_dispatcher.dispatch(player, message)
        elif message.is_easter_egg_trigger:
            self.server_chat_message(constants.CHAT_EASTER_EGG_RESPONSE)

    def server_chat_message(
        self,
        message: str,
        kind: str = constants.CHAT_MESSAGE_LOG,
        exclude_ids: set[int] | None = None,
        include_only_ids: set[int] | None = None,
        log_message=True,
    ):
        self.add_chat_message(
            None,
            message,
            kind,
            exclude_ids,
            include_only_ids,
            log_message,
            from_server=True,
        )

    def handle_mail(self, mail: shared.Mail):
        if mail.compare(constants.MAIL_ABORT):
            if self.client_PID is not None:
                self.abort = True
        elif mail.compare(constants.MAIL_CONNECT):
            id_ = self.free_client_id
            self.free_client_id += 1
            client = ClientInterface(id_, mail.data, self)
            self.clients[id_] = client
            client.mail(constants.MAIL_CONNECTION_ACCEPTED)
            shared.log(f"[S] Client connection accepted (ID={client.id})")
        elif mail.compare(constants.MAIL_CONNECT_INFO):
            if mail.client_id in self.clients:
                client = self.clients[mail.client_id]
                valid = True
                reason = None
                if len(mail.name) > constants.CLIENT_NAME_MAX_LENGTH:
                    valid = False
                    reason = "Player name is too long."
                if valid and mail.name in (constants.SELF_TAG, constants.OTHER_TAG):
                    valid = False
                    reason = f"Names '{constants.SELF_TAG}' and '{constants.OTHER_TAG}' are reserved."
                if valid:
                    for c in self.clients.values():
                        if c.id == client.id:
                            continue
                        if c.name == mail.name:
                            valid = False
                            reason = "Another player shares the same name."
                            break
                        elif c.personal_id == mail.personal_id:
                            valid = False
                            reason = "Another player shares the same personal ID. Possible double joining attempt."
                            break
                if not valid:
                    client.mail(constants.MAIL_CONNECTION_REJECTED, reason=reason)
                    self.clients.pop(client.id)
                    if self.client_PID is not None and not self.owner_claimed:
                        self.abort = True
                else:
                    client.name = mail.name
                    client.personal_id = mail.personal_id

                    other_players = []
                    for player in self.world.players.values():
                        player.client.mail(
                            constants.MAIL_OTHER_PLAYER_CONNECT,
                            player_id=client.id,
                            pos=(0, 0),
                            name=client.name,
                        )
                        other_players.append(
                            (player.client.id, (0, 0), player.client.name)
                        )

                    new_player = self.world.player_connect(client)

                    if self.owner_secret_key is not None:
                        auth_nonce = secrets.token_hex(constants.AUTH_NONCE_BYTELEN)
                        client.pending_auth_nonce = auth_nonce
                    else:
                        auth_nonce = None

                    client.mail(
                        constants.MAIL_CONNECTION_CONFIRMED,
                        other_players=other_players,
                        auth_nonce=auth_nonce,
                    )

                    god.world.research.notify_research_info([new_player], True)
                    self.server_chat_message(
                        f"{client.name} joined the game",
                        constants.CHAT_MESSAGE_ANNOUNCEMENT,
                        exclude_ids={mail.client_id},
                    )
                    if self.frozen:
                        self.unfreeze()

        elif mail.compare(constants.MAIL_AUTH_RESPONSE):
            if (
                self.owner_secret_key is not None
                and not self.owner_claimed
                and mail.client_id in self.clients
                and mail.client_id in self.world.players
            ):
                client = self.clients[mail.client_id]
                player = self.world.players[mail.client_id]
                pending_nonce = client.pending_auth_nonce
                client.pending_auth_nonce = None
                if pending_nonce is not None:
                    client_digest: str = mail.digest
                    expected_digest = hmac.new(
                        key=self.owner_secret_key.encode("utf-8"),
                        msg=pending_nonce.encode("utf-8"),
                        digestmod=hashlib.sha256,
                    ).hexdigest()
                    if hmac.compare_digest(
                        client_digest.encode("utf-8"), expected_digest.encode("utf-8")
                    ):
                        client.owner = True
                        self.owner_claimed = True
                        player.make_owner()
        elif mail.compare(constants.MAIL_DISCONNECT):
            if mail.client_id in self.clients:
                client = self.clients.pop(mail.client_id)
                self.world.player_disconnect(client)
                for player in self.world.players.values():
                    player.client.mail(
                        constants.MAIL_OTHER_PLAYER_DISCONNECT, player_id=client.id
                    )
                client.mail(constants.MAIL_FORCE_DISCONNECT)
                shared.log(
                    f"[S] Client disconnected (name={client.name}, ID={client.id})"
                )
                self.server_chat_message(
                    f"{client.name} left the game", constants.CHAT_MESSAGE_ANNOUNCEMENT
                )
                if self.client_PID is not None and client.owner:
                    self.abort = True
                if client.owner:
                    self.owner_claimed = False
            if len(self.clients) <= 0:
                self.freeze()
        elif mail.compare(constants.MAIL_HEARTBEAT):
            if mail.client_id in self.clients:
                self.clients[mail.client_id].heartbeat()
                if mail.local_client_id != mail.client_id:
                    # problem! what should we do?
                    ...
        elif mail.compare(constants.MAIL_INPUT_DIR):
            if mail.client_id in self.clients:
                self.world.players[mail.client_id].client_input_dir = pygame.Vector2(
                    mail.dir
                )
        elif mail.compare(constants.MAIL_INPUT_EVENT):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                if (
                    mail.input_type == pygame.MOUSEBUTTONDOWN
                    and mail.button == pygame.BUTTON_LEFT
                ):
                    player.client_mouse_pressing = True
                if (
                    mail.input_type == pygame.MOUSEBUTTONUP
                    and mail.button == pygame.BUTTON_LEFT
                ):
                    player.client_mouse_pressing = False
                # handle key event when needed. no key reported, but action to allow for key binds
        elif mail.compare(constants.MAIL_MOUSE_POS):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                player.client_mouse_pos = pygame.Vector2(mail.pos)
        elif mail.compare(constants.MAIL_ANIMATION_UPDATE):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                player.client_frame_kind = mail.frame_kind
                player.client_frame_index = mail.frame_index
        elif mail.compare(constants.MAIL_INVENTORY_ACTION):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                player.inventory.client_action(
                    mail.action, mail.source, mail.dest, mail.amount
                )
        elif mail.compare(constants.MAIL_HOTBAR_ACTION):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                player.client_hotbar_action(mail.i, mail.item_uid)
        elif mail.compare(constants.MAIL_CRAFT_REQUEST):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                player.try_craft_item(mail.item_uid)
        elif mail.compare(constants.MAIL_BUILDING_AVAILABLE):
            if mail.client_id in self.world.players and BuildingOD.exists(
                mail.building_uid
            ):
                player = self.world.players[mail.client_id]
                available = self.world.can_place_building(
                    BuildingOD.get(mail.building_uid), pygame.Vector2(mail.pos), player
                )
                player.client_building_preview = [
                    mail.pos,
                    mail.building_uid,
                    available,
                ]
                player.client_building_preview_clear_after = 10
                player.client.mail(
                    constants.MAIL_BUILDING_AVAILABLE_RESPONSE, available=available
                )
        elif mail.compare(constants.MAIL_PLACE_BUILDING):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                self.world.try_place_building(
                    mail.building_uid, pygame.Vector2(mail.pos), player
                )
        elif mail.compare(constants.MAIL_BUILDING_INTERACT):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                self.world.building_interact(player, mail.building_id, mail.unsubscribe)
        elif mail.compare(constants.MAIL_BOT_TRAJECTORY):
            self.world.edit_bot_trajectory(
                mail.bot_id,
                mail.target_id,
                mail.kind,
            )
        elif mail.compare(constants.MAIL_BUILDING_CONFIG):
            if mail.building_id in self.world.buildings:
                building = self.world.buildings[mail.building_id]
                building.ext.on_client_config(mail)
        elif mail.compare(constants.MAIL_TOGGLE_PAUSE):
            if self.world.paused:
                self.world.unpause()
            else:
                self.world.pause()
            for client in self.clients.values():
                client.mail(constants.MAIL_PAUSE_STATUS, paused=self.world.paused)
        elif mail.compare(constants.MAIL_COPY_CONFIG):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                self.world.copy_config(player, mail.reset)
        elif mail.compare(constants.MAIL_PASTE_CONFIG):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                self.world.paste_config(player)
        elif mail.compare(constants.MAIL_SUBSCRIBE_RESEARCH):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                self.world.research.subscribe_player(player, mail.unsubscribe)
        elif mail.compare(constants.MAIL_DROP_IN_BUILDING):
            if mail.client_id in self.world.players:
                player = self.world.players[mail.client_id]
                self.world.drop_in_building(player, mail.item_uid, mail.amount)
        elif mail.compare(constants.MAIL_SEND_MESSAGE):
            if mail.client_id in self.clients:
                client = self.clients[mail.client_id]
                if client.muted:
                    self.server_chat_message(
                        "Message could not be sent as you are muted.",
                        constants.CHAT_MESSAGE_ERROR,
                        include_only_ids={client.id},
                        log_message=False,
                    )
                else:
                    self.add_chat_message(
                        client, mail.message, constants.CHAT_MESSAGE_USER
                    )

    def force_disconnect(self, client: ClientInterface, timeout=False):
        self.clients.pop(client.id)
        self.world.player_disconnect(client)
        client.mail(constants.MAIL_FORCE_DISCONNECT)
        shared.log(
            f"[S] {'Client timeout' if timeout else 'Kicked client'} (name={client.name}, ID={client.id})"
        )

    def quit(self):
        for client in self.clients.values():
            client.mail(constants.MAIL_FORCE_DISCONNECT)
        self.connection.close()

    def run(self):
        while not self.abort:
            if self.client_PID is not None and (
                pygame.time.get_ticks() - self.last_client_check
                >= constants.CLIENT_PID_COOLDOWN
            ):
                self.last_client_check = pygame.time.get_ticks()
                if not psutil.pid_exists(self.client_PID):
                    shared.log("[S] Offline client process not found, shutting down\n")
                    self.abort = True
            while self.mailbox.qsize() > 0:
                self.handle_mail(self.mailbox.get())
            if not self.frozen:
                self.world.frame()
            else:
                self.world.dt = god.dt = 0
            self.connection.frame()
            now = pygame.time.get_ticks()
            for client in list(self.clients.values()):
                if now - client.last_heartbeat >= constants.HEARTBEAT_TIMEOUT * 1000:
                    self.force_disconnect(client, True)
                elif (
                    client.muted
                    and client.unmute_after is not None
                    and client.mute_time is not None
                    and now - client.mute_time > client.unmute_after
                ):
                    client.unmute()
                    self.server_chat_message(
                        f"{client.name} was unmuted (timeout ended)."
                    )
        self.quit()
