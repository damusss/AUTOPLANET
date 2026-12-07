import pygame

from src import constants
from src.client import god


class Input:
    def __init__(self):
        god.input = self

        self.mouse_screen = pygame.Vector2()
        self.mouse_world = pygame.Vector2()

        self.key_repeat_active = False

        # temp connect to server
        # pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m, mod=0))

    def need_key_repeat_active(self):
        if not self.key_repeat_active:
            self.key_repeat_active = True
            pygame.key.set_repeat(*constants.KEY_REPEAT)

    def need_key_repeat_inactive(self):
        if self.key_repeat_active:
            self.key_repeat_active = False
            pygame.key.set_repeat()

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
