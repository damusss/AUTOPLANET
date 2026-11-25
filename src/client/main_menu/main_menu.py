import pygame

from src import shared
from src import constants
from src.client import god
from src.client.main_menu.input import MainMenuInput

class MainMenuState:
    def __init__(self):
        god.main_menu = self
        self.dt = 0
        self.fps = 0
        self.clock = pygame.Clock()
        self.input = MainMenuInput()
        # rendering object

    def enter(self):
        god.camera.pos = pygame.Vector2()
        shared.time_get_ticks = pygame.time.get_ticks

    def window_resized(self): ...

    def event(self, e): ...
    
    def frame(self):
        ms = self.clock.tick(constants.CLIENT_WORLD_FPS)
        god.dt = self.dt = (ms / 1000)

        god.camera.frame(pygame.Vector2()) # actual position

        self.fps = self.clock.get_fps()
        # set window title
        
        # render
