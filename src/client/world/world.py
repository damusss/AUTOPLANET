import datetime

import pygame

from src import shared
from src import constants
from src.client import god
from src.object_data import ResearchNodeOD, ItemOD
from src.client.world.chunk import Chunk, BuildingDataHolder
from src.client.world.input import WorldInput
from src.client.world.rendering import WorldRendering
from src.client.world.player import Player, OtherPlayer


class WorldState:
    def __init__(self, rendering):
        god.world = self
        self.world_id = None
        self.dt = 0
        self.fps = 0
        self.paused = False
        self.session_start_date = None
        self.cumulative_pause_ticks = 0
        self.clock = pygame.Clock()
        self.input = WorldInput()
        self.rendering: WorldRendering = rendering
        self.player = Player()
        self.loaded_chunks: dict[str, Chunk] = {}
        self.visible_lights = [self.player.light]
        self.no_energy_buildings: list[BuildingDataHolder] = []
        self.other_players: dict[int, OtherPlayer] = {}
        self.drops_data = []
        self.moving_buildings_data = {}
        self.bots_anim_offset = {}
        self.unlocked_items: set[ItemOD] = set()
        self.researched_nodes: set[ResearchNodeOD] = set()
        self.research_progress: dict[ResearchNodeOD, int] = {}
        self.chat_messages: list[shared.ChatMessage] = []
        self.recent_chat_messages: list[tuple[shared.ChatMessage, int]] = []

    def cleanup_session(self):
        self.player = Player()
        self.visible_lights = [self.player.light]
        self.loaded_chunks = {}
        self.no_energy_buildings = []
        self.other_players = {}
        self.drops_data = []
        self.bots_anim_offset = {}
        self.moving_buildings_data = {}
        self.researched_nodes = set()
        self.research_progress = {}
        self.chat_messages = []
        self.recent_chat_messages = []
        self.world_id = None
        self.session_start_date = None
        self.rendering.close_debug_layers()
        self.rendering.ui.close_any_menu()

    def on_enter(self, world_id=None):
        god.camera.zoom = constants.WORLD_START_ZOOM
        god.camera.pos = pygame.Vector2(0, 0)
        shared.time_get_ticks = self.get_ticks
        self.world_id = world_id
        self.session_start_date = datetime.datetime.now()

    def disconnect(self):
        self.on_quit()
        god.client.disconnect()

    def get_ticks(self):
        return pygame.time.get_ticks() - self.cumulative_pause_ticks

    def other_player_connect(self, player_id, pos, name):
        new_player = self.other_players[player_id] = OtherPlayer(pos, player_id, name)
        self.visible_lights.append(new_player.light)

    def other_player_disconnect(self, player_id):
        if player_id not in self.other_players:
            return
        player = self.other_players[player_id]
        self.visible_lights.remove(player.light)
        self.other_players.pop(player_id)

    def window_resized(self):
        self.rendering.refresh_light_textures()

    def on_quit(self):
        if self.world_id is not None and self.session_start_date is not None:
            god.main_menu.update_planet_stats(self.world_id, self.session_start_date)

    def load_chunks(self, chunks, refresh):
        if refresh:
            self.unload_chunks(chunks)
        for ckey, cdata in chunks.items():
            chunk = Chunk(cdata)
            self.loaded_chunks[ckey] = chunk
            for light in chunk.lights:
                self.visible_lights.insert(0, light)
            for bd in chunk.static_buildings:
                if not bd.has_energy and bd.building_od.need_energy:
                    self.no_energy_buildings.append(bd)

    def unload_chunks(self, chunks):
        for ckey in chunks:
            if ckey in self.loaded_chunks:
                chunk = self.loaded_chunks.pop(ckey)
                chunk.unload()
                for light in chunk.lights:
                    try:
                        self.visible_lights.remove(light)
                    except ValueError:
                        ...
                for bd in chunk.static_buildings:
                    if not bd.has_energy and bd.building_od.need_energy:
                        try:
                            self.no_energy_buildings.remove(bd)
                        except ValueError:
                            ...

    def event(self, e): ...

    def frame(self):
        ms = self.clock.tick(constants.CLIENT_WORLD_FPS)
        god.dt = self.dt = (not self.paused) * pygame.math.clamp((ms / 1000), 0, 1 / 30)
        self.cumulative_pause_ticks += self.paused * ms

        if self.recent_chat_messages:
            _, time = self.recent_chat_messages[-1]
            if self.get_ticks() - time >= constants.CHAT_RECENT_COOLDOWN:
                self.recent_chat_messages.clear()

        god.camera.frame(self.player.pos)
        self.player.frame()
        for other_player in self.other_players.values():
            other_player.frame()

        self.fps = self.clock.get_fps()
        god.windowing.title = f"Client {self.fps:.0f} FPS"

        self.rendering.render()
