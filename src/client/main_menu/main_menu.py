import os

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

        self.saved_planets: dict[str, SavedPlanet] = {}
        self.deleted_world_ids: set[str] = set()
        self.load_planets()

        self.input = MainMenuInput()
        self.scene = MainMenuScene()
        self.rendering = MainMenuRendering()

    def load_planets(self):
        root = constants.DATA_ROOT / "worlds"
        for world_id in os.listdir(root):
            if os.path.exists(root / f"{world_id}/deleted.json"):
                self.deleted_world_ids.add(world_id)
                continue
            planet = SavedPlanet(world_id).load_from_disk()
            self.saved_planets[world_id] = planet

    def new_planet(self, planet: SavedPlanet):
        self.saved_planets[planet.world_id] = planet

    def on_quit(self):
        for planet in self.saved_planets.values():
            planet.save_to_disk()

    def on_enter(self):
        god.camera.pos = pygame.Vector2(constants.MAIN_MENU_CAMERA_POS)
        god.camera.zoom = constants.MAIN_MENU_START_ZOOM
        self.scene.player.pos = pygame.Vector2(constants.MAIN_MENU_START_POS)
        shared.time_get_ticks = pygame.time.get_ticks

    def window_resized(self): ...

    def event(self, e): ...

    def frame(self):
        ms = self.clock.tick(constants.CLIENT_MAIN_MENU_FPS)
        god.dt = self.dt = pygame.math.clamp((ms / 1000), 0, 1 / 30)

        god.camera.frame(self.scene.player.pos)  # actual position
        self.scene.frame()

        self.fps = self.clock.get_fps()
        god.windowing.title = f"AUTOPLANET Client ({self.fps:.0f} FPS)"

        self.rendering.render()
