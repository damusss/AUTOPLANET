import os
import datetime
import threading

import pygame

from src import shared
from src import constants
from src.client import god
from src.client.main_menu.input import MainMenuInput
from src.client.main_menu.scene import MainMenuScene
from src.client.main_menu.rendering import MainMenuRendering
from src.client.main_menu.planet import SavedPlanet


class MainMenuState:
    def __init__(self):
        god.main_menu = self

        self.dt = 0
        self.fps = 0
        self.clock = pygame.Clock()
        self.localhost_listener_available = False
        self.last_localhost_check = 0

        self.load_planets()
        self.check_localhost_listener()

        self.input = MainMenuInput()
        self.scene = MainMenuScene()
        self.rendering = MainMenuRendering()

    def load_planets(self):
        root = constants.DATA_ROOT / "worlds"
        self.unused_planet_icon_ids: set[int] = set(
            range(len(god.assets.main_menu_planet_icons))
        )
        self.saved_planets: dict[str, SavedPlanet] = {}
        self.deleted_world_ids: set[str] = set()
        for world_id in os.listdir(root):
            if os.path.exists(root / f"{world_id}/deleted.json"):
                self.deleted_world_ids.add(world_id)
                continue
            planet = SavedPlanet(world_id).load_from_disk()
            self.unused_planet_icon_ids.discard(planet.planet_icon_id)
            self.saved_planets[world_id] = planet
        self.sort_planets()

    def sort_planets(self):
        self.saved_planets = dict(
            sorted(
                self.saved_planets.items(),
                reverse=True,
                key=lambda item: (
                    item[1].last_play_date
                    if item[1].last_play_date is not None
                    else item[1].create_date
                ),
            )
        )

    def new_planet(self, planet: SavedPlanet):
        self.saved_planets[planet.world_id] = planet
        self.unused_planet_icon_ids.discard(planet.planet_icon_id)
        self.sort_planets()

    def update_planet_stats(self, world_id, session_start: datetime.datetime):
        if world_id not in self.saved_planets:
            return
        planet = self.saved_planets[world_id]
        now = datetime.datetime.now()
        planet.last_play_date = now
        planet.play_time += (now - session_start).total_seconds()

    def start_play_world(self, world_id):
        god.client.singleplayer_localhost_launch_process(world_id)

    def clear_window_for_join(self):
        god.windowing.renderer.draw_color = "black"
        god.windowing.renderer.clear()
        self.rendering.render_background()
        god.windowing.renderer.present()

    def finalize_play_world(self, world_id):
        god.world.world_id = world_id
        self.clear_window_for_join()
        god.client.localhost_connect()

    def start_play_localhost_world(self):
        self.check_localhost_listener()

    def finalize_play_localhost_world(self):
        if not self.localhost_listener_available:
            return
        self.clear_window_for_join()
        god.client.localhost_connect()

    def async_check_localhost_listener(self):
        listening = god.client.connection.is_tcp_port_listening(
            constants.SERVER_SOCKET_PORT, constants.SERVER_SOCKET_ADDR
        )
        self.localhost_listener_available = listening

    def check_localhost_listener(self):
        self.last_localhost_check = pygame.time.get_ticks()
        thread = threading.Thread(target=self.async_check_localhost_listener)
        thread.daemon = True
        thread.start()

    def save(self):
        for planet in self.saved_planets.values():
            planet.save_to_disk()

    def on_quit(self):
        self.save()

    def on_enter(self, was_playing=False):
        world_id = god.world.world_id
        if was_playing:
            god.world.cleanup_session()
            self.scene.player.start_pos(
                (
                    self.scene.planets_data[world_id]["rect"].centerx
                    if world_id
                    else self.scene.back_rect.centerx,
                    self.scene.planets_floor_hitbox.top,
                )
            )
            god.camera.pos = self.scene.player.pos.copy()
            self.check_localhost_listener()
        else:
            self.scene.player.start_pos()
            god.camera.pos = pygame.Vector2(constants.MAIN_MENU_CAMERA_POS)

        god.camera.zoom = constants.MAIN_MENU_START_ZOOM
        shared.time_get_ticks = pygame.time.get_ticks
        self.scene.anim_started = False

    def window_resized(self): ...

    def event(self, e): ...

    def frame(self):
        if god.client.connection.socket is not None:
            return
        if (
            pygame.time.get_ticks() - self.last_localhost_check
            >= constants.MAIN_MENU_LOCALHOST_CHECK_COOLDOWN
        ):
            self.check_localhost_listener()

        ms = self.clock.tick(constants.CLIENT_MAIN_MENU_FPS)
        god.dt = self.dt = pygame.math.clamp((ms / 1000), 0, 1 / 30)

        god.camera.frame(
            self.scene.player.pos, self.scene.mode == constants.MAIN_MENU_PLAY
        )
        self.scene.frame()

        self.fps = self.clock.get_fps()
        god.windowing.title = f"AUTOPLANET Client ({self.fps:.0f} FPS)"

        self.rendering.render()
        self.input.apply_cursor()
