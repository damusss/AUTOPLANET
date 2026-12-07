import pygame

from src import shared
from src import constants
from src.client import god

from src.client.panel import EntryLine


class MainMenuInput:
    def __init__(self):
        god.main_menu_input = self
        self.clicked_count = 0
        self.speed_modifier = False
        self.input_dir = pygame.Vector2()
        self.requested_cursor = None
        self.last_cursor = None

    def event_mousewheel(self, event: pygame.Event):
        if god.main_menu_scene.anim_started:
            return
        god.camera.zoom_event(event.y)

    def event_mouseup(self, event: pygame.Event):
        if event.button == pygame.BUTTON_LEFT:
            self.clicked_count = 2

    def event_mousedown(self, event: pygame.Event): ...

    def event_textinput(self, event: pygame.Event):
        for entry in EntryLine.ALL_MAIN_MENU_ENTRYLINES:
            if entry.focused:
                entry.textinput_event(event.text)

    def event_keydown(self, event: pygame.Event):
        if event.key == pygame.K_s and event.mod & pygame.KMOD_CTRL:
            god.main_menu.save()
            return
        if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
            any_unfocused = False
            for entry in EntryLine.ALL_MAIN_MENU_ENTRYLINES:
                entry.focused = False
                any_unfocused = True
                if event.key == pygame.K_RETURN and entry.on_submit is not None:
                    entry.on_submit(entry.extra_data)
            if any_unfocused:
                return
        else:
            for entry in EntryLine.ALL_MAIN_MENU_ENTRYLINES:
                if entry.focused:
                    entry.keydown_event(event.key, event.mod)
                    return

    def clicked(self):
        return self.clicked_count > 0

    def report_hovering(self):
        self.requested_cursor = constants.CURSOR_HOVER

    def apply_cursor(self):
        selected = constants.CURSOR_IDLE_UI
        if self.requested_cursor is not None:
            selected = self.requested_cursor
        if selected != self.last_cursor or self.last_cursor is None:
            pygame.mouse.set_cursor(selected)
        self.last_cursor = selected
        self.requested_cursor = None

    def frame(self, screen_delta, mouse_difference: bool):
        input_dir = pygame.Vector2()
        pressed = pygame.key.get_pressed()

        input_stolen = False
        if any(entry.focused for entry in EntryLine.ALL_MAIN_MENU_ENTRYLINES):
            input_stolen = True

        if not input_stolen:
            if pressed[pygame.K_a] or pressed[pygame.K_LEFT]:
                input_dir.x = -1
            if pressed[pygame.K_d] or pressed[pygame.K_RIGHT]:
                input_dir.x = 1
            if pressed[pygame.K_SPACE] or pressed[pygame.K_w] or pressed[pygame.K_UP]:
                input_dir.y = -1

            if pressed[pygame.K_LSHIFT]:
                self.speed_modifier = True
            else:
                self.speed_modifier = False

        self.input_dir = input_dir
        god.main_menu_scene.player.running = abs(input_dir.x) > 1e-3

        if self.clicked_count > 0:
            self.clicked_count -= 1

        if any(entry.focused for entry in EntryLine.ALL_MAIN_MENU_ENTRYLINES):
            god.input.need_key_repeat_active()
        else:
            god.input.need_key_repeat_inactive()
