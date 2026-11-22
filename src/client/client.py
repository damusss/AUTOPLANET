import os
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
from src.client.main_menu_state import MainMenuState
from src.client.world.player import Pet
from src.client.world.world_state import WorldState
from src.client.world.world_rendering import WorldRendering


class Client:
    def __init__(self):
        god.client = self
        object_data.load_all("assets/objects")
        self.abort = False
        self.windowing = Windowing()
        world_renderering = WorldRendering()
        self.assets = Assets()
        self.camera = Camera()
        self.world = WorldState(world_renderering)
        self.main_menu = MainMenuState()
        self.input = Input()
        self.mailbox = Queue()
        self.id = -1
        self.name = f"local_{os.getpid()}"
        self.connection = SocketConnection(self)
        self.offline_localhost_server_process = None
        self.last_mail = None
        self.enter_state(self.main_menu)

    def mail(self, type_, **data):
        self.connection.mail(type_, **data)

    def enter_state(self, state: WorldState | MainMenuState):
        self.state = state
        self.state.enter()

    def handle_mail(self, mail: shared.Mail):
        self.last_mail = god.world.get_ticks()
        if mail.compare(constants.MAIL_CONNECTION_ACCEPTED):
            self.connection.connection_accepted(mail)
            self.enter_state(self.world)
            shared.log(
                f"[C:{self.id}] Connected to server 'local' (client name={self.name})"
            )
            for player in mail.other_players:
                self.world.other_player_connect(player[0], player[1], player[2])
        elif mail.compare(constants.MAIL_FORCE_DISCONNECT):
            self.connection.force_disconnected()
            self.enter_state(self.main_menu)
            shared.log(
                f"[C:/{self.id}] Kicked from server 'local' (client name={self.name})"
            )
        elif mail.compare(constants.MAIL_CONFIRM_NAME):
            if self.name != mail.name:
                self.name = mail.name
        elif mail.compare(constants.MAIL_PLAYER_PHYSICS):
            self.world.player.pos = pygame.Vector2(mail.mailarg(constants.MAILARG_POS))
            self.world.player.vel = pygame.Vector2(mail.mailarg(constants.MAILARG_VEL))
            self.world.player.energy = mail.mailarg(constants.MAILARG_ENERGY)
            raycast = mail.mailarg(constants.MAILARG_RAYCAST)
            self.world.player.raycast = (
                shared.RaycastHit.from_client_data(raycast) if raycast else None
            )
            self.world.drops_data = mail.mailarg(constants.MAILARG_DROPS_DATA)
            self.world.moving_buildings_data = mail.mailarg(
                constants.MAILARG_MOVING_DATA
            )
            self.world.player.craft_queue = [
                shared.CraftQueueItem.from_client_data(data)
                for data in mail.mailarg(constants.MAILARG_CRAFT_QUEUE)
            ]
            pet = mail.mailarg(constants.MAILARG_PET)
            self.world.player.pet = (
                Pet(pet[0], (pet[1], pet[2]), pet[3]) if pet else None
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
                    cont_data=other_player_data,
                ):
                    continue
                other_player_id = int(other_player_id)
                if other_player_id not in self.world.other_players:
                    continue
                other_player = self.world.other_players[other_player_id]
                other_player.pos = pygame.Vector2(
                    other_player_data[constants.MAILARG_POS]
                )
                other_player.vel = pygame.Vector2(
                    other_player_data[constants.MAILARG_VEL]
                )
                other_player.frame_kind = other_player_data[
                    constants.MAILARG_FRAME_KIND
                ]
                other_player.frame_index = other_player_data[
                    constants.MAILARG_FRAME_INDEX
                ]
                other_player.building_preview = other_player_data[
                    constants.MAILARG_BUILDING_PREVIEW
                ]
                other_pet = other_player_data[constants.MAILARG_PET]
                other_player.pet = (
                    Pet(
                        other_pet[0],
                        (other_pet[1], other_pet[2]),
                        other_pet[3],
                    )
                    if other_pet
                    else None
                )
                other_break_data = other_player_data[constants.MAILARG_BREAK_DATA]
                if other_break_data is None:
                    other_player.break_data = None
                else:
                    other_player.break_data = [
                        shared.eval_delta(other_break_data[0]),
                        other_break_data[1],
                        other_break_data[2],
                        other_break_data[3],
                    ]

        elif mail.compare(constants.MAIL_PLAYER_STATS):
            prev_health = self.world.player.health
            self.world.player.health = mail.health
            self.world.player.update_inventory(mail.inventory, mail.hotbar)
            if (
                prev_health - self.world.player.health
                >= constants.DAMAGE_OVERLAY_SHOW_IF_DAMAGE_ATLEAST
            ):
                self.world.player.damage_time = self.world.get_ticks()
        elif mail.compare(constants.MAIL_CHUNK_LOAD):
            self.world.load_chunks(mail.chunks, mail.refresh)
        elif mail.compare(constants.MAIL_CHUNK_UNLOAD):
            self.world.unload_chunks(mail.chunk_keys)
        elif mail.compare(constants.MAIL_OTHER_PLAYER_CONNECT):
            self.world.other_player_connect(mail.player_id, mail.pos, mail.name)
        elif mail.compare(constants.MAIL_OTHER_PLAYER_DISCONNECT):
            self.world.other_player_disconnect(mail.player_id)
        elif mail.compare(constants.MAIL_OTHER_PLAYER_NAME):
            self.world.other_player_name(mail.player_id, mail.name)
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

    def disconnect(self):
        self.mailbox.queue.clear()
        self.last_mail = None
        self.connection.mail_disconnect()
        self.enter_state(self.main_menu)

    def quit(self):
        self.abort = True
        self.disconnect()
        if not constants.MULTIPLAYER:
            self.connection.mail(constants.MAIL_ABORT)
        shared.log(
            f"[C:/{self.id}] Disconnected from server 'local' (client name={self.name})"
        )

    def frame(self):
        if (
            self.last_mail is not None
            and god.world.get_ticks() - self.last_mail
            >= constants.CLIENT_TIMEOUT * 1000
        ):
            shared.log(f"[C:{self.id}] Server timeout, disconnecting")
            self.disconnect()
            return

        self.windowing.frame()
        for event in pygame.event.get():
            signal = self.windowing.event(event)
            if signal == "abort":
                self.quit()
                return

            self.input.event(event)
            self.state.event(event)

            if event.type == pygame.KEYDOWN and event.key == pygame.K_m:  # temp
                if not constants.MULTIPLAYER:
                    if self.offline_localhost_server_process is None:
                        self.offline_localhost_server_process = subprocess.Popen(
                            f"python main_server.py -client_PID {os.getpid()}"
                        )
                if not self.connection.connected:
                    self.connection.mail_connect()
                    shared.log(
                        f"[C:{self.name}] Sent connection request to server 'local'"
                    )

            elif event.type == pygame.WINDOWRESIZED:
                self.state.window_resized()

        while self.mailbox.qsize() > 0:
            self.handle_mail(self.mailbox.get())

        self.input.frame()
        self.state.frame()
        self.connection.frame()
