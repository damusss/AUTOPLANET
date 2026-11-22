import pygame

from src import shared
from src import constants
from src.client import god
from src.object_data import BuildingOD





class Input:
    def __init__(self):
        god.user_input = self

        self.mouse_screen = pygame.Vector2()
        self.mouse_world = pygame.Vector2()

        # temp connect to server
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m, mod=0))

    def event(self, event: pygame.Event):
        state_input = god.client.state.input
        if event.type == pygame.MOUSEWHEEL:
            state_input.event_mousewheel(event)
        if event.type == pygame.MOUSEBUTTONUP:
            state_input.event_mouseup(event)
        if event.type == pygame.MOUSEBUTTONDOWN:
            state_input.event_mousedown(event)
        if event.type == pygame.TEXTINPUT:
            state_input.event_textinput(event)
        if event.type == pygame.KEYDOWN:
            state_input.event_keydown(event)

    def frame(self):
        prev_screen = self.mouse_screen
        self.mouse_screen = pygame.Vector2(pygame.mouse.get_pos())
        screen_delta = self.mouse_screen - prev_screen
        mouse_world = pygame.Vector2(self.mouse_world)
        self.mouse_world = god.camera.from_screen(self.mouse_screen)

        god.client.state.input.frame(screen_delta, mouse_world != self.mouse_world)


