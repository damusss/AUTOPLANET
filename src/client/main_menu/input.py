import pygame

from src import shared
from src import constants
from src.client import god


class MainMenuInput:
    def __init__(self):
        god.main_menu_input = self
        self.input_dir = pygame.Vector2()

    def event_mousewheel(self, event: pygame.Event):
        god.camera.zoom_event(event.y)

    def event_mouseup(self, event: pygame.Event): ...

    def event_mousedown(self, event: pygame.Event): ...

    def event_textinput(self, event: pygame.Event): ...

    def event_keydown(self, event: pygame.Event): ...

    def frame(self, screen_delta, mouse_difference: bool):
        input_dir = pygame.Vector2()
        pressed = pygame.key.get_pressed()

        if pressed[pygame.K_a] or pressed[pygame.K_LEFT]:
            input_dir.x = -1
        if pressed[pygame.K_d] or pressed[pygame.K_RIGHT]:
            input_dir.x = 1
        if pressed[pygame.K_SPACE] or pressed[pygame.K_w] or pressed[pygame.K_UP]:
            input_dir.y = -1

        self.input_dir = input_dir
        god.main_menu_scene.player.running = abs(input_dir.x) > 1e-3
