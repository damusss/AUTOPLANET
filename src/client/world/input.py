import pygame

from src import shared
from src import constants
from src.client import god
from src.object_data import BuildingOD


class WorldInput:
    def __init__(self):
        god.world_input = self
        self.input_dir = pygame.Vector2()
        self.place_time = 0
        self.place_pos = None
        self.drag_enabled = False
        self.research_dragging = False
        self.chat_open = False
        self.chat_open_frame = 0
        self.chat_buffer = ""
        self.chat_cursor = 0
        self.chat_message_offset = 0
        self.chat_cursor_visible = True
        self.chat_blink_time = 0

    def event_mousewheel(self, event: pygame.Event):
        if god.ui.can_interact_world():
            god.camera.zoom_event(event.y)
        elif god.ui.research_open:
            god.ui.research.zoom_event(event.y, pygame.mouse.get_pos())

    def event_mouseup(self, event: pygame.Event):
        self.drag_enabled = False
        if event.button not in [pygame.BUTTON_WHEELUP, pygame.BUTTON_WHEELDOWN]:
            self.research_dragging = False
        if event.button == pygame.BUTTON_RIGHT:
            god.ui.inventory.end_right_pan()
        elif event.button == pygame.BUTTON_LEFT:
            god.ui.inventory.end_left_pan()
        god.client.mail(
            constants.MAIL_INPUT_EVENT, input_type=event.type, button=event.button
        )

    def event_mousedown(self, event: pygame.Event):
        self.close_chat()
        if god.ui.inventory_open:
            god.ui.mouse_clicked(event)
        elif god.ui.research_open:
            if event.button in [
                pygame.BUTTON_LEFT,
                pygame.BUTTON_MIDDLE,
            ] and god.ui.research.view_rect.collidepoint(event.pos):
                self.research_dragging = True
        elif not god.ui.any_menu_open:
            god.ui.mouse_clicked_outside_inventory(event)
        if god.ui.can_interact_world():
            if (
                god.player.building_preview is not None
                and event.button == pygame.BUTTON_LEFT
            ):
                god.client.mail(
                    constants.MAIL_PLACE_BUILDING,
                    building_uid=god.player.building_preview.uid,
                    pos=tuple(god.input.mouse_world),
                )
                self.place_time = god.world.get_ticks()
                self.place_pos = god.input.mouse_world
            elif (
                event.button == pygame.BUTTON_LEFT
                and god.player.raycast is not None
                and god.player.raycast.type == constants.RAYCAST_BUILDING
                and not god.ui.inventory.floating_slot.empty
            ):
                god.client.mail(
                    constants.MAIL_DROP_IN_BUILDING,
                    item_uid=god.ui.inventory.floating_slot.item.uid,
                    amount=god.ui.inventory.floating_slot.amount,
                )
            elif (
                event.button == pygame.BUTTON_RIGHT
                and god.player.raycast is not None
                and god.player.raycast.type == constants.RAYCAST_BUILDING
                and not god.ui.inventory.floating_slot.empty
            ):
                god.client.mail(
                    constants.MAIL_DROP_IN_BUILDING,
                    item_uid=god.ui.inventory.floating_slot.item.uid,
                    amount=1,
                )
            elif (
                event.button == pygame.BUTTON_RIGHT
                and god.player.raycast is not None
                and god.player.raycast.type == constants.RAYCAST_BUILDING
            ):
                if god.player.edit_trajectory_bot is None:
                    god.client.mail(
                        constants.MAIL_BUILDING_INTERACT,
                        building_id=god.player.raycast.data[0],
                        unsubscribe=False,
                    )
                else:
                    available = god.player.edit_trajectory_validate_hover()
                    if available == constants.BUILDING_STATUS_AVAILABLE:
                        god.client.mail(
                            constants.MAIL_BOT_TRAJECTORY,
                            bot_id=god.player.edit_trajectory_bot,
                            kind=god.player.edit_trajectory_kind,
                            target_id=god.player.raycast.data[0],
                        )
                        god.player.edit_trajectory_kind = shared.other_kind(
                            god.player.edit_trajectory_kind
                        )
                    elif god.player.raycast.data[0] == god.player.edit_trajectory_bot:
                        for kind in [
                            constants.INVENTORY_KIND_INPUT,
                            constants.INVENTORY_KIND_OUTPUT,
                        ]:
                            god.client.mail(
                                constants.MAIL_BOT_TRAJECTORY,
                                bot_id=god.player.edit_trajectory_bot,
                                kind=kind,
                                target_id=None,
                            )

            elif (
                event.button == pygame.BUTTON_MIDDLE
                and not god.ui.any_menu_open
                and god.player.raycast is not None
                and god.player.raycast.type == constants.RAYCAST_BUILDING
                and god.player.raycast.object_data == BuildingOD.objects.bot
            ):
                if god.player.edit_trajectory_bot == god.player.raycast.data[0]:
                    god.player.set_edit_trajectory(None)
                    if god.player.count_item(god.player.raycast.object_data.item) >= 1:
                        god.player.set_building_preview(god.player.raycast.object_data)
                else:
                    god.player.set_edit_trajectory(god.player.raycast.data[0])
            elif (
                event.button == pygame.BUTTON_MIDDLE
                and not god.ui.any_menu_open
                and god.player.raycast is not None
                and god.player.raycast.type == constants.RAYCAST_BUILDING
                and god.player.raycast.object_data != BuildingOD.objects.bot
            ):
                if god.player.count_item(god.player.raycast.object_data.item) >= 1:
                    god.player.set_building_preview(god.player.raycast.object_data)
            elif (
                event.button == pygame.BUTTON_MIDDLE
                and not god.ui.any_menu_open
                and god.player.edit_trajectory_bot is not None
            ):
                if god.player.edit_trajectory_kind == constants.INVENTORY_KIND_INPUT:
                    god.player.edit_trajectory_kind = constants.INVENTORY_KIND_OUTPUT
                else:
                    god.player.edit_trajectory_kind = constants.INVENTORY_KIND_INPUT
            else:
                god.client.mail(
                    constants.MAIL_INPUT_EVENT,
                    input_type=event.type,
                    button=event.button,
                )

    def event_textinput(self, event: pygame.Event):
        if not self.chat_open or god.client.muted:
            return
        if self.chat_open_frame == 1:
            self.chat_open_frame = 0
        else:
            self.chat_insert(event.text)

    def event_keydown(self, event: pygame.Event):
        if self.chat_open:
            if god.client.muted:
                return
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_TAB:
                self.close_chat(clear_recent=True)
            elif event.key == pygame.K_RETURN:
                message = self.chat_buffer.strip()
                self.close_chat()
                self.chat_buffer = ""
                self.chat_cursor = 0
                if message != "":
                    god.client.mail(
                        constants.MAIL_SEND_MESSAGE,
                        message=message,
                    )
            if event.mod & pygame.KMOD_CTRL:
                if event.key == pygame.K_c:
                    pygame.scrap.put_text(self.chat_buffer)
                elif event.key == pygame.K_v:
                    self.chat_insert(pygame.scrap.get_text())
                elif event.key == pygame.K_UP:
                    if (
                        self.chat_message_offset
                        < len(god.world.chat_messages)
                        - constants.CHAT_VISIBLE_MESSAGE_COUNT
                    ):
                        self.chat_message_offset += 1
                elif event.key == pygame.K_DOWN:
                    if self.chat_message_offset > 0:
                        self.chat_message_offset -= 1
            elif event.mod & pygame.KMOD_SHIFT:
                if event.key == pygame.K_BACKSPACE:
                    self.chat_buffer = ""
                    self.chat_cursor = 0
                    self.chat_blink()
            else:
                move = 0
                if event.key == pygame.K_LEFT:
                    move = -1
                elif event.key == pygame.K_RIGHT:
                    move = 1
                elif event.key == pygame.K_UP:
                    self.chat_cursor = 0
                    self.chat_blink()
                elif event.key == pygame.K_DOWN:
                    self.chat_cursor = len(self.chat_buffer)
                    self.chat_blink()
                elif event.key == pygame.K_BACKSPACE:
                    if self.chat_cursor > 0:
                        self.chat_buffer = (
                            self.chat_buffer[: self.chat_cursor - 1]
                            + self.chat_buffer[self.chat_cursor :]
                        )
                        self.chat_cursor -= 1
                        self.chat_blink()
                elif event.key == pygame.K_DELETE:
                    if self.chat_cursor < len(self.chat_buffer):
                        self.chat_buffer = (
                            self.chat_buffer[: self.chat_cursor]
                            + self.chat_buffer[self.chat_cursor + 1 :]
                        )
                        self.chat_blink()
                if move != 0 and 0 <= self.chat_cursor + move <= len(self.chat_buffer):
                    self.chat_cursor += move
                    self.chat_blink()
        else:
            if event.key == pygame.K_BACKSLASH:
                god.world_rendering.debug = not god.world_rendering.debug
            elif event.key == pygame.K_F1:
                god.world_rendering.energy_debug = not god.world_rendering.energy_debug
            elif event.key == pygame.K_F2:
                god.world_rendering.trajectory_debug = (
                    not god.world_rendering.trajectory_debug
                )
            elif event.key == pygame.K_F3:
                god.world_rendering.computer_debug = (
                    not god.world_rendering.computer_debug
                )
            elif event.key == pygame.K_F4:
                god.world_rendering.potential_debug = (
                    not god.world_rendering.potential_debug
                )
            elif event.key == pygame.K_F5:
                god.world_rendering.sanitizer_debug = (
                    not god.world_rendering.sanitizer_debug
                )
            elif event.key == pygame.K_p:
                god.client.mail(constants.MAIL_TOGGLE_PAUSE)
            elif event.key == pygame.K_z:
                god.ui.drop_floating_slot()
            elif (
                pygame.K_1
                <= event.key
                <= pygame.K_1 + (constants.INVENTORY_HOTBAR_SIZE - 1)
            ):
                if not god.ui.any_menu_open:
                    god.ui.click_hotbar(event.key - pygame.K_1)
                elif (
                    god.ui.inventory_open
                    and god.ui.open_interface == god.ui.crafting_interface
                ):
                    idx = event.key - pygame.K_1
                    if idx < len(constants.CRAFTING_INTERFACE_SECTIONS):
                        god.ui.crafting_interface.selected_category = idx
            elif event.key == pygame.K_e:
                god.ui.toggle_inventory(True)
            elif event.key == pygame.K_TAB:
                god.ui.toggle_research()
            elif event.key == pygame.K_c:
                if not (event.mod & pygame.KMOD_CTRL) and god.ui.research_open:
                    god.ui.research.reset_camera()
            elif event.key == pygame.K_t:
                self.chat_open = True
                self.chat_open_frame = 1
                self.chat_blink()
                god.input.need_key_repeat_active()
                god.ui.overlay_menu_func = None
                god.ui.close_any_menu()
            elif event.key == pygame.K_ESCAPE:
                if event.mod & pygame.KMOD_SHIFT:
                    god.world.disconnect()
                else:
                    if god.ui.inventory_open and god.ui.overlay_menu_func is not None:
                        god.ui.overlay_menu_func = None
                    else:
                        god.player.set_building_preview(None)
                        god.player.set_edit_trajectory(None)
                        god.world_rendering.close_debug_layers()
                        god.ui.close_any_menu()
            elif event.key == pygame.K_q:
                god.player.set_building_preview(None)
                god.player.set_edit_trajectory(None)
                god.ui.inventory.floating_slot.source_slot = None
                god.client.mail(constants.MAIL_COPY_CONFIG, reset=True)
            if event.mod & pygame.KMOD_CTRL:
                if event.key == pygame.K_c:
                    god.client.mail(constants.MAIL_COPY_CONFIG, reset=False)
                elif event.key == pygame.K_v:
                    if self.can_paste_config():
                        god.client.mail(constants.MAIL_PASTE_CONFIG)
                elif event.key == pygame.K_z:
                    god.ui.drop_floating_slot(True)

    def close_chat(self, clear_recent=False):
        if self.chat_open:
            self.chat_message_offset = 0
            self.chat_open = False
            god.input.need_key_repeat_inactive()
            if clear_recent:
                god.world.recent_chat_messages.clear()

    def chat_blink(self):
        self.chat_cursor_visible = True
        self.chat_blink_time = god.world.get_ticks()

    def chat_insert(self, text):
        if len(text) == 0:
            return
        if len(self.chat_buffer) >= constants.CHAT_MESSAGE_MAX_LENGTH:
            return
        text = god.font.sanitize_text(text)
        self.chat_buffer = (
            self.chat_buffer[: self.chat_cursor]
            + text
            + self.chat_buffer[self.chat_cursor :]
        )
        self.chat_cursor += len(text)
        if len(self.chat_buffer) > constants.CHAT_MESSAGE_MAX_LENGTH:
            self.chat_buffer = self.chat_buffer[: constants.CHAT_MESSAGE_MAX_LENGTH]
            self.chat_cursor = min(self.chat_cursor, len(self.chat_buffer))
        self.chat_blink()

    def can_paste_config(self):
        return (
            god.player.raycast is not None
            and god.player.config_clipboard is not None
            and god.player.raycast.type == constants.RAYCAST_BUILDING
            and god.player.raycast.object_data.has_configuration
            and god.player.raycast.object_data
            == god.player.config_clipboard.building_od
        )

    def frame(self, screen_delta, mouse_difference: bool):
        input_dir = pygame.Vector2()
        pressed = pygame.key.get_pressed()
        mouse_pressed = pygame.mouse.get_pressed()

        if not self.chat_open:
            if pressed[pygame.K_a] or pressed[pygame.K_LEFT]:
                input_dir.x = -1
            if pressed[pygame.K_d] or pressed[pygame.K_RIGHT]:
                input_dir.x = 1
            if pressed[pygame.K_SPACE] or pressed[pygame.K_w] or pressed[pygame.K_UP]:
                input_dir.y = -1

        if god.ui.inventory_open:
            if god.ui.inventory.right_panning:
                god.ui.inventory.right_pan()
            if god.ui.inventory.left_panning:
                god.ui.inventory.left_pan()

        if self.research_dragging:
            if not god.ui.research_open:
                self.research_dragging = False
            god.ui.research.drag(screen_delta)

        if (
            mouse_pressed[0]
            and self.place_pos is not None
            and god.player.building_preview is not None
            and pygame.time.get_ticks() - self.place_time
            >= constants.DRAG_PLACE_START_COOLDOWN
        ):
            self.drag_enabled = True
            if god.input.mouse_world.distance_squared_to(self.place_pos) > 0.45 * 0.45:
                self.place_pos = god.input.mouse_world
                god.client.mail(
                    constants.MAIL_PLACE_BUILDING,
                    building_uid=god.player.building_preview.uid,
                    pos=tuple(god.input.mouse_world),
                )

        if (
            self.chat_open
            and god.world.get_ticks() - self.chat_blink_time
            > constants.CURSOR_BLINK_COOLDOWN
        ):
            self.chat_cursor_visible = not self.chat_cursor_visible
            self.chat_blink_time = god.world.get_ticks()

        if input_dir != self.input_dir:
            self.input_dir = input_dir
            god.player.running = abs(self.input_dir.x) > 1e-3
            god.client.mail(constants.MAIL_INPUT_DIR, dir=tuple(input_dir))

        if mouse_difference:
            god.client.mail(constants.MAIL_MOUSE_POS, pos=tuple(god.input.mouse_world))
