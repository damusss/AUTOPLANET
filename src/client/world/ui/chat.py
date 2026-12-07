import pygame

from src import shared
from src import constants
from src.client import god
from src.client.panel import render_panel


class ChatUI:
    def __init__(self):
        self.b = 0

    def get_lines(self, text: str, text_h: float, wraplength):
        cur_y = 0
        cur_x = 0
        lines = []
        line = []
        for i, char in enumerate(text):
            if char == "\n":
                lines.append(line)
                line = []
                cur_x = 0
                cur_y += text_h
                continue
            cw = god.font.get_char_width(char, text_h)
            if cur_x + cw >= wraplength:
                lines.append(line)
                line = [(char, cw, i)]
                cur_x = cw
                cur_y += text_h
            else:
                line.append((char, cw, i))
                cur_x += cw
        if len(line) > 0:
            lines.append(line)
        return lines

    def render(self, b):
        if not god.world_input.chat_open and not god.world.recent_chat_messages:
            return
        self.b = b
        win_w, win_h = god.windowing.size
        left_offset = 0
        if len(god.player.craft_queue) > 0:
            left_offset = win_w * constants.UI_CRAFT_QUEUE_SLOT_SIZE_MULT + b * 2
        hotbar_slot = win_w * constants.UI_HOTBAR_SLOT_SIZE_MULT
        bottom_offset = hotbar_slot + b * 2
        right = (
            win_w / 2
            + (
                hotbar_slot * constants.INVENTORY_HOTBAR_SIZE
                + b * (constants.INVENTORY_HOTBAR_SIZE - 1)
            )
            / 2
        )
        width = right - left_offset
        space = constants.UI_CHAT_MESSAGE_Y_SPACING_MULT * win_h
        text_left = left_offset + space
        text_h = constants.UI_CHAT_TEXT_H_MULT * win_h
        height = space
        cursor = win_h - bottom_offset - space
        to_draw = []
        wraplength = width - space * 2
        god.assets.white_tex.color = "white"
        god.assets.white_tex.alpha = constants.OPAQUE

        fade_mult = 1
        messages: list[shared.ChatMessage] = []
        older = None
        newer = None

        if god.world_input.chat_open:
            offset = god.world_input.chat_message_offset
            messages = god.world.chat_messages[
                -constants.CHAT_VISIBLE_MESSAGE_COUNT - offset : -offset or None
            ]
            if offset > 0:
                newer = offset
            older = (
                len(god.world.chat_messages)
                - constants.CHAT_VISIBLE_MESSAGE_COUNT
                - offset
            )
            if older <= 0:
                older = None

            if god.client.muted:
                if (
                    god.client.mute_time is not None
                    and god.client.unmute_after is not None
                ):
                    elapsed = pygame.time.get_ticks() - god.client.mute_time
                    time_left = int((god.client.unmute_after - elapsed) / 1000) + 1
                    mute_info = (
                        f"You are currently muted. Timeout ends in {time_left} seconds."
                    )
                else:
                    mute_info = "You are currently muted indefinitely."
                lines = self.get_lines(mute_info, text_h, wraplength)
                color = constants.RED_BAD
                for line in reversed(lines):
                    height += text_h
                    cursor -= text_h
                    x = text_left
                    for char, cw, i in line:
                        tex, rect = god.font.get_texture_and_rect(char, "white", text_h)
                        to_draw.append((tex, color, rect.move_to(topleft=(x, cursor))))
                        x += cw
            else:
                red_after = None
                prefix = "> "
                text = f"{prefix}{god.world_input.chat_buffer}"
                if (
                    len(god.world_input.chat_buffer)
                    >= constants.CHAT_MESSAGE_MAX_LENGTH
                ):
                    red_after = len(god.world_input.chat_buffer) + 1
                    text += f" (maximum message length is {constants.CHAT_MESSAGE_MAX_LENGTH} characters)"
                lines = self.get_lines(text, text_h, wraplength)
                chat_cursor = god.world_input.chat_cursor + len(prefix)
                cursor_pos = None
                for line in reversed(lines):
                    height += text_h
                    cursor -= text_h
                    x = text_left
                    for char, cw, i in line:
                        tex, rect = god.font.get_texture_and_rect(char, "white", text_h)
                        rect = rect.move_to(topleft=(x, cursor))
                        color = "white"
                        if red_after is not None and i > red_after:
                            color = constants.RED_BAD
                        to_draw.append((tex, color, rect))
                        x += cw
                        if i + 1 == chat_cursor:
                            cursor_pos = (rect.x + cw, cursor)
                if god.world_input.chat_cursor_visible:
                    to_draw.append(
                        (
                            god.assets.white_tex,
                            "white",
                            pygame.Rect(cursor_pos[0], cursor_pos[1], 2, text_h),
                        )
                    )

            space_mult = 1
            if len(messages) > 0:
                space_mult = 2
            cursor -= space * space_mult
            height += space * space_mult
        else:
            recent_messages = god.world.recent_chat_messages[
                -constants.CHAT_VISIBLE_RECENT_MESSAGE_COUNT :
            ]
            messages = [msg[0] for msg in recent_messages]
            _, time = recent_messages[-1]
            elapsed = god.world.get_ticks() - time
            if elapsed < constants.CHAT_RECENT_OPAQUE_COOLDOWN:
                fade_mult = 1
            else:
                fading_since = elapsed - constants.CHAT_RECENT_OPAQUE_COOLDOWN
                fade_mult = 1 - (fading_since / constants.CHAT_RECENT_FADE_COOLDOWN)

        if newer is not None:
            tex, rect = god.font.get_texture_and_rect(
                f"{newer} more recent message{'s' if newer > 1 else ''} (ctrl + down)",
                "white",
                text_h,
            )
            height += rect.h
            cursor -= rect.h
            to_draw.append(
                (tex, constants.GRAY_LOG, rect.move_to(topleft=(text_left, cursor)))
            )
            height += space
            cursor -= space

        for message in reversed(messages):
            lines = self.get_lines(message.prefixed_message, text_h, wraplength)
            for line in reversed(lines):
                height += text_h
                cursor -= text_h
                x = text_left
                for char, cw, i in line:
                    color = message.colors[i]
                    tex, rect = god.font.get_texture_and_rect(char, "white", text_h)
                    to_draw.append((tex, color, rect.move_to(topleft=(x, cursor))))
                    x += cw
            cursor -= space
            height += space

        if older is not None:
            tex, rect = god.font.get_texture_and_rect(
                f"{older} older message{'s' if older > 1 else ''} (ctrl + up)",
                "white",
                text_h,
            )
            height += rect.h
            cursor -= rect.h
            to_draw.append(
                (tex, constants.GRAY_LOG, rect.move_to(topleft=(text_left, cursor)))
            )
            height += space
            cursor -= space

        render_panel(
            pygame.Rect(0, 0, width, height).move_to(
                bottomleft=(left_offset, win_h - bottom_offset)
            ),
            width * constants.UI_CHAT_CORNER_SIZE_MULT,
            1,
            bg_alpha=int(constants.UI_PANEL_BG_ALPHA * fade_mult),
            outline_alpha=int(constants.UI_PANEL_SUBTLE_OUTLINE_ALPHA * fade_mult),
        )

        for tex, color, rect in to_draw:
            tex.color = color
            tex.alpha = int(constants.OPAQUE * fade_mult)
            tex.draw(None, rect)
            tex.alpha = constants.OPAQUE
