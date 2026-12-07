import os
import sys
import hmac
import hashlib
import secrets
import subprocess
from queue import Queue

import pygame

from src import shared
from src import constants
from src import object_data
from src.client import god
from src.object_data import ItemOD, ResearchNodeOD
from src.client.input import Input
from src.client.assets import Assets
from src.client.camera import Camera
from src.client.windowing import Windowing
from src.client.connection import SocketConnection
from src.client.world.world import WorldState
from src.client.world.rendering import WorldRendering
from src.client.main_menu.main_menu import MainMenuState


class Client:
    def __init__(self):
        god.client = self
        object_data.load_all("assets/objects")
        self.abort = False
        self.mailbox = Queue()
        self.id = -1
        self.personal_id = "PERSONAL1" # temp
        self.owner_secret_key = secrets.token_hex(constants.AUTH_NONCE_BYTELEN)
        self.name = f"local_{os.getpid()}"
        self.muted = False
        self.mute_time = None
        self.unmute_after = None
        self.connection = SocketConnection(self)
        self.offline_localhost_server_process = None
        self.last_mail = None
        self.windowing = Windowing()
        world_renderering = WorldRendering()
        self.assets = Assets()
        self.camera = Camera()
        self.world = WorldState(world_renderering)
        self.main_menu = MainMenuState()
        self.input = Input()
        self.joining_world_id = None
        self.enter_state(self.main_menu)

    def mail(self, type_, **data):
        self.connection.mail(type_, data)

    def enter_state(self, state: WorldState | MainMenuState, *args, **kwargs):
        self.state = state
        self.state.on_enter(*args, **kwargs)

    def handle_mail(self, mail: shared.Mail):
        self.last_mail = god.world.get_ticks()
        if mail.compare(constants.MAIL_CONNECTION_ACCEPTED):
            self.connection.connection_accepted(mail)
            self.mail(constants.MAIL_CONNECT_INFO, name=self.name, personal_id=self.personal_id)
        elif mail.compare(constants.MAIL_CONNECTION_CONFIRMED):
            self.enter_state(self.world, self.joining_world_id)
            for player in mail.other_players:
                self.world.other_player_connect(player[0], player[1], player[2])
            auth_nonce: str | None = mail.auth_nonce
            if auth_nonce is not None:
                digest = hmac.new(
                    key=self.owner_secret_key.encode("utf-8"),
                    msg=auth_nonce.encode("utf-8"),
                    digestmod=hashlib.sha256,
                ).hexdigest()
                self.mail(constants.MAIL_AUTH_RESPONSE, digest=digest)
        elif mail.compare(constants.MAIL_CONNECTION_REJECTED):
            print(mail.reason)
            self.offline_localhost_server_process = None
            self.connection.disconnect()
            self.enter_state(self.main_menu, True)
        elif mail.compare(constants.MAIL_FORCE_DISCONNECT):
            self.connection.force_disconnected()
            if self.state is self.world:
                self.world.on_quit()
                self.enter_state(self.main_menu, was_playing=True)
            self.offline_localhost_server_process = None
        elif mail.compare(constants.MAIL_PLAYER_PHYSICS):
            self.world.player.update_physics(
                mail.mailarg(constants.MAILARG_POS),
                mail.mailarg(constants.MAILARG_VEL),
                mail.mailarg(constants.MAILARG_ENERGY),
                mail.mailarg(constants.MAILARG_RAYCAST),
                mail.mailarg(constants.MAILARG_CRAFT_QUEUE),
                mail.mailarg(constants.MAILARG_PET),
            )
            self.world.drops_data = mail.mailarg(constants.MAILARG_DROPS_DATA)
            self.world.moving_buildings_data = mail.mailarg(
                constants.MAILARG_MOVING_DATA
            )

            for other_player_id, other_player_data in mail.mailarg(
                constants.MAILARG_OTHER_PLAYERS
            ).items():
                if mail.missing_fields(
                    constants.MAILARG_POS,
                    constants.MAILARG_VEL,
                    constants.MAILARG_FRAME_KIND,
                    constants.MAILARG_FRAME_INDEX,
                    constants.MAILARG_BUILDING_PREVIEW,
                    constants.MAILARG_BREAK_DATA,
                    constants.MAILARG_PET,
                    constants.MAILARG_HAND_UID,
                    constants.MAILARG_MOUSE_WORLD,
                    cont_data=other_player_data,
                ):
                    continue

                other_player_id = int(other_player_id)
                if other_player_id not in self.world.other_players:
                    continue
                other_player = self.world.other_players[other_player_id]

                other_player.update_physics(
                    other_player_data[constants.MAILARG_POS],
                    other_player_data[constants.MAILARG_VEL],
                    other_player_data[constants.MAILARG_FRAME_KIND],
                    other_player_data[constants.MAILARG_FRAME_INDEX],
                    other_player_data[constants.MAILARG_BUILDING_PREVIEW],
                    other_player_data[constants.MAILARG_PET],
                    other_player_data[constants.MAILARG_HAND_UID],
                    other_player_data[constants.MAILARG_MOUSE_WORLD],
                    other_player_data[constants.MAILARG_BREAK_DATA],
                )
        elif mail.compare(constants.MAIL_PLAYER_STATS):
            self.world.player.update_health(mail.health)
        elif mail.compare(constants.MAIL_INVENTORY):
            self.world.player.update_inventory(mail.inventory, mail.hotbar)
        elif mail.compare(constants.MAIL_CHUNK_LOAD):
            self.world.load_chunks(mail.chunks, mail.refresh)
        elif mail.compare(constants.MAIL_CHUNK_UNLOAD):
            self.world.unload_chunks(mail.chunk_keys)
        elif mail.compare(constants.MAIL_OTHER_PLAYER_CONNECT):
            self.world.other_player_connect(mail.player_id, mail.pos, mail.name)
        elif mail.compare(constants.MAIL_OTHER_PLAYER_DISCONNECT):
            self.world.other_player_disconnect(mail.player_id)
        elif mail.compare(constants.MAIL_BREAK_START):
            time = mail.time
            if time == "now":
                time = god.world.get_ticks()
            self.world.player.break_start_time = time
            self.world.player.break_mult = mail.mult if mail.mult is not None else 1
        elif mail.compare(constants.MAIL_BUILDING_AVAILABLE_RESPONSE):
            self.world.player.building_available = mail.available
        elif mail.compare(constants.MAIL_REFRESH_BUILDING_INTERACT):
            if mail.broken:
                if god.ui.open_interface:
                    god.ui.toggle_inventory()
            else:
                self.world.rendering.ui.refresh_building_interact(
                    mail.base_data, mail.building_data
                )
        elif mail.compare(constants.MAIL_PAUSE_STATUS):
            self.world.paused = mail.paused
        elif mail.compare(constants.MAIL_UPDATE_CONFIG_CLIPBOARD):
            if mail.clipboard is not None:
                self.world.player.config_clipboard = (
                    shared.ConfigClipboard.from_client_data(mail.clipboard)
                )
            else:
                self.world.player.config_clipboard = None
        elif mail.compare(constants.MAIL_UPDATE_RESEARCH):
            if mail.unlocked_items_uids is not None:
                self.world.unlocked_items = {
                    ItemOD.get(uid) for uid in mail.unlocked_items_uids
                }
            if mail.researched_nodes_uids is not None:
                self.world.researched_nodes = {
                    ResearchNodeOD.get(uid) for uid in mail.researched_nodes_uids
                }
            if mail.research_progress is not None:
                self.world.research_progress = {
                    ResearchNodeOD.get(int(uid)): progress
                    for uid, progress in mail.research_progress.items()
                }
        elif mail.compare(constants.MAIL_UPDATE_RESEARCH_PROGRESS):
            self.world.research_progress[ResearchNodeOD.get(mail.node_uid)] = (
                mail.progress
            )
        elif mail.compare(constants.MAIL_NEW_MESSAGE):
            message = shared.ChatMessage.from_client_data(mail.message)
            message.embellish(
                self.name,
                [
                    player.name
                    for player in god.world.other_players.values()
                    if player.name
                ],
            )
            self.world.chat_messages.append(message)
            self.world.recent_chat_messages.append((message, self.world.get_ticks()))
        elif mail.compare(constants.MAIL_MUTED_STATUS):
            self.muted = mail.muted
            self.mute_time = (
                shared.eval_absolute_delta(mail.mute_time)
                if mail.mute_time is not None
                else None
            )
            self.unmute_after = (
                mail.unmute_after_s * 1000 if mail.unmute_after_s is not None else None
            )

    def disconnect(self):
        self.joining_world_id = None
        self.mailbox.queue.clear()
        self.last_mail = None
        if self.offline_localhost_server_process is not None:
            self.mail(constants.MAIL_ABORT)
            self.offline_localhost_server_process = None
            self.main_menu.localhost_listener_available = False
        else:
            self.connection.mail_disconnect()
        self.enter_state(self.main_menu, was_playing=True)

    def quit(self):
        self.abort = True
        self.disconnect()

    def singleplayer_localhost_launch_process(self, world_id):
        if self.offline_localhost_server_process is None:
            self.joining_world_id = world_id
            process = subprocess.Popen(
                [
                    sys.executable,
                    "main_server.py",
                    "-client_PID",
                    str(os.getpid()),
                    "-world_id",
                    world_id,
                ],
                stdin=subprocess.PIPE,
                text=True,
            )
            process.stdin.write(self.owner_secret_key + "\n")
            process.stdin.flush()
            process.stdin.close()
            self.offline_localhost_server_process = process

    def localhost_connect(self):
        if not self.connection.connected:
            self.connection.mail_connect()

    def frame(self):
        if (
            self.connection.connected
            and self.last_mail is not None
            and god.world.get_ticks() - self.last_mail
            >= constants.CLIENT_TIMEOUT * 1000
        ):
            shared.log(f"[C:{self.id}] Server timeout, disconnecting")
            self.disconnect()

        self.windowing.frame()
        for event in pygame.event.get():
            signal = self.windowing.event(event)
            if signal == "abort":
                self.quit()
                return

            self.input.event(event)
            self.state.event(event)

            if event.type == pygame.WINDOWRESIZED:
                self.state.window_resized()

        while self.mailbox.qsize() > 0:
            self.handle_mail(self.mailbox.get())

        self.input.frame()
        self.state.frame()
        self.connection.frame()
