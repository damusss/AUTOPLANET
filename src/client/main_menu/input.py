import pygame

from src import shared
from src import constants
from src.client import god

class MainMenuInput:
    def __init__(self):
        god.main_menu_input = self

    def event_mousewheel(self, event: pygame.Event): ...

    def event_mouseup(self, event: pygame.Event): ...

    def event_mousedown(self, event: pygame.Event): ...

    def event_textinput(self, event: pygame.Event): ...

    def event_keydown(self, event: pygame.Event): ...

    def frame(self, screen_delta, mouse_difference: bool): ...