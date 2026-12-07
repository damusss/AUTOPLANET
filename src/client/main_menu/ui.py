import datetime
import itertools

import pygame

from src import shared
from src import constants
from src.client import god
from src.client.panel import EntryLine, render_panel, render_panel_outline


class MainMenuUI:
    def __init__(self):
        god.main_menu_ui = self

        self.selected_planet_icon = -1
        self.last_world_id = None
        self.new_entry = EntryLine(
            True,
            constants.MAIN_MENU_ENTRY_LINE_TEXT_HEIGHT_MULT,
            constants.MAIN_MENU_NEW_WORLD_NAME,
            "Enter world name...",
            constants.MAIN_MENU_WORLD_NAME_CHARACTER_LIMIT,
        )
        self.seed_entry = EntryLine(
            True,
            constants.MAIN_MENU_ENTRY_LINE_TEXT_HEIGHT_MULT,
            "random",
            "Enter a positive number or 'random'...",
            constants.SEED_MAX_CHARACTERS,
        )
        self.name_entry = EntryLine(
            True,
            constants.MAIN_MENU_ENTRY_LINE_TEXT_HEIGHT_MULT,
            "",
            "Rename the world and press enter...",
            constants.MAIN_MENU_WORLD_NAME_CHARACTER_LIMIT,
            extra_data=None,
            on_submit=self.on_planet_rename,
        )

    def render(self):
        self.render_new_planet()
        self.render_planet_info()

    def on_planet_rename(self, world_id):
        if world_id is None:
            return
        if self.name_entry.error:
            return
        text = self.name_entry.text.strip()
        if not text:
            self.name_entry.set_text("World name must not be empty", error=True)
            return
        planet = god.main_menu.saved_planets.get(world_id)
        if planet is None:
            return
        planet.name = text
        god.main_menu_scene.build_saved_planets()
        self.name_entry.set_text(text)

    def format_play_time(self, seconds: float):
        total_seconds = int(seconds)
        if total_seconds == 0:
            return "0 seconds"

        units = (
            ("day", 86400),
            ("hour", 3600),
            ("minute", 60),
            ("second", 1),
        )

        parts: list[str] = []
        remaining = total_seconds

        for name, unit_seconds in units:
            value, remaining = divmod(remaining, unit_seconds)
            if value:
                suffix = "" if value == 1 else "s"
                parts.append(f"{value} {name}{suffix}")

        if len(parts) == 1:
            return parts[0]
        if len(parts) == 2:
            return f"{parts[0]} and {parts[1]}"
        return f"{', '.join(parts[:-1])}, and {parts[-1]}"

    def format_date(self, date: datetime.datetime | None, now: datetime.datetime):
        if date is None:
            return "Never"

        if date.tzinfo is not None and now.tzinfo is not None:
            date = date.astimezone(now.tzinfo)

        delta = now - date
        if delta < datetime.timedelta(0):
            return "In the future"

        dt_date = date.date()
        today = now.date()
        yesterday = today - datetime.timedelta(days=1)

        if dt_date == today:
            if delta > datetime.timedelta(hours=12):
                return f"Today at {date:%H:%M}"

            total_seconds = int(delta.total_seconds())
            if total_seconds < 60:
                suffix = "" if total_seconds == 1 else "s"
                return f"{total_seconds} second{suffix} ago"

            hours, remainder = divmod(total_seconds, 3600)
            minutes = remainder // 60

            parts: list[str] = []
            if hours:
                parts.append(f"{hours} hour{'' if hours == 1 else 's'}")
            if minutes:
                parts.append(f"{minutes} minute{'' if minutes == 1 else 's'}")

            return f"{' and '.join(parts)} ago"

        if dt_date == yesterday:
            return f"Yesterday at {date:%H:%M}"

        if date.year == now.year:
            return f"{date.day} {date:%B} {date.year}"
        return f"{date.day} {date:%B}"

    def render_planet_info(self):
        self.name_entry.extra_data = None
        world_id = god.main_menu_scene.player.hovering_world_id
        if god.main_menu_scene.anim_started or god.main_menu_scene.mode != constants.MAIN_MENU_PLAY or world_id is None:
            return
        planet = god.main_menu.saved_planets[world_id]
        now = datetime.datetime.now()
        if self.last_world_id != world_id:
            self.name_entry.set_text(planet.name)
        self.last_world_id = world_id
        self.name_entry.extra_data = world_id

        input_clicked = god.main_menu_input.clicked()
        width = god.windowing.width * constants.MAIN_MENU_PLANET_PANEL_WIDTH_MULT
        cs = width * constants.MAIN_MENU_PLANET_CORNER_SIZE_MULT
        spacing = width * constants.MAIN_MENU_PLANET_SPACING_MULT

        floor_screen = god.camera.to_screen(
            (
                god.main_menu_scene.planets_data[world_id]["rect"].centerx,
                god.main_menu_scene.planets_floor_hitbox.top,
            )
        )
        box = pygame.FRect(
            floor_screen.x - width / 2, floor_screen.y + spacing * 2, width, spacing
        )

        entry_h = width * constants.MAIN_MENU_PLANET_ENTRY_LINE_HEIGHT_MULT
        name_entry_rect = pygame.Rect(
            box.left + spacing, box.bottom, width - spacing * 2, entry_h
        )
        name_tex, name_rect, name_cursor_rect = self.name_entry.update(
            name_entry_rect, input_clicked
        )
        if not self.name_entry.focused and name_entry_rect.collidepoint(
            god.input.mouse_screen
        ):
            god.main_menu_input.report_hovering()
        box.h += entry_h + spacing

        text_h = width * constants.MAIN_MENU_PLANET_TEXT_HEIGHT_MULT

        to_draw = []
        for label, value, kind in [
            ("Last Played", planet.last_play_date, "date"),
            ("Play Time", planet.play_time, "time"),
            ("Master Seed", planet.master_seed, None),
            ("Created", planet.create_date, "date"),
        ]:
            label_tex, label_rect = god.font.get_texture_and_rect(
                label, "white", text_h
            )
            label_rect = label_rect.move_to(topleft=(box.left + spacing, box.bottom))
            if kind == "date":
                text = self.format_date(value, now)
            elif kind == "time":
                text = self.format_play_time(value)
            else:
                text = str(value)
            text_tex, text_rect = god.font.get_texture_and_rect(text, "white", text_h)
            text_rect = text_rect.move_to(topright=(box.right - spacing, box.bottom))
            to_draw.append((label_tex, label_rect, constants.UI_INFO_DESCR_COL))
            to_draw.append((text_tex, text_rect, "white"))
            box.h += text_h + spacing

        render_panel(box, cs)

        render_panel(
            name_entry_rect,
            cs,
            outline_alpha=self.name_entry.outline_alpha,
        )
        name_tex.color = self.name_entry.color
        name_tex.draw(None, name_rect)
        if self.name_entry.do_show_cursor:
            god.assets.white_tex.color = "white"
            god.assets.white_tex.alpha = constants.OPAQUE
            god.assets.white_tex.draw(None, name_cursor_rect)

        for texture, rect, color in to_draw:
            texture.color = color
            texture.draw(None, rect)

    def render_new_planet(self):
        if (
            god.main_menu_scene.mode != constants.MAIN_MENU_PLAY
            or not god.main_menu_scene.player.hovering_new
        ):
            self.new_entry.focused = False
            self.seed_entry.focused = False
            return

        input_clicked = god.main_menu_input.clicked()

        width = god.windowing.width * constants.MAIN_MENU_NEW_PLANET_PANEL_WIDTH_MULT
        cs = width * constants.MAIN_MENU_PLANET_CORNER_SIZE_MULT
        spacing = width * constants.MAIN_MENU_PLANET_SPACING_MULT

        floor_screen = god.camera.to_screen(
            (
                god.main_menu_scene.new_rect.centerx,
                god.main_menu_scene.planets_floor_hitbox.top,
            )
        )
        box = pygame.FRect(
            floor_screen.x - width / 2, floor_screen.y + spacing * 2, width, spacing
        )

        entry_h = width * constants.MAIN_MENU_NEW_PLANET_ENTRY_LINE_HEIGHT_MULT
        entry_top = box.bottom
        box.h += entry_h + spacing
        name_entry_rect = pygame.Rect(
            box.left + spacing, entry_top, width - spacing * 2, entry_h
        )
        name_tex, name_rect, name_cursor_rect = self.new_entry.update(
            name_entry_rect, input_clicked
        )
        if not self.new_entry.focused and name_entry_rect.collidepoint(
            god.input.mouse_screen
        ):
            god.main_menu_input.report_hovering()

        text_h = width * constants.MAIN_MENU_NEW_PLANET_TEXT_HEIGHT_MULT

        seed_title_tex, seed_title_rect = god.font.get_texture_and_rect(
            "Master Seed:", "white", text_h
        )
        seed_title_rect = seed_title_rect.move_to(midtop=box.midbottom)
        box.h += seed_title_rect.h + spacing

        seed_entry_rect = pygame.Rect(
            box.left + spacing, box.bottom, width - spacing * 2, entry_h
        )
        box.h += entry_h + spacing
        seed_tex, seed_rect, seed_cursor_rect = self.seed_entry.update(
            seed_entry_rect, input_clicked
        )
        if not self.seed_entry.focused and seed_entry_rect.collidepoint(
            god.input.mouse_screen
        ):
            god.main_menu_input.report_hovering()

        random_spacing = spacing / 2
        random_seed_rect = pygame.Rect(
            0, 0, entry_h - random_spacing, entry_h - random_spacing
        ).move_to(
            midright=(
                seed_entry_rect.right - random_spacing / 2,
                seed_entry_rect.centery,
            )
        )
        random_seed_hovering = random_seed_rect.collidepoint(god.input.mouse_screen)
        if random_seed_hovering:
            god.main_menu_input.report_hovering()
            if input_clicked:
                self.seed_entry.set_text("random")

        icons_title_tex, icons_title_rect = god.font.get_texture_and_rect(
            "Icon:", "white", text_h
        )
        icons_title_rect = icons_title_rect.move_to(midtop=box.midbottom)
        box.h += icons_title_rect.h + spacing

        icons = []
        icon_size = (
            width - spacing * (2 + constants.MAIN_MENU_PLANET_ICON_ROW_COUNT - 1)
        ) / constants.MAIN_MENU_PLANET_ICON_ROW_COUNT

        random_icon = god.assets.icons_texs["random"]

        icon_y = box.bottom
        for row in itertools.batched(
            list(range(-1, len(god.assets.main_menu_planet_icons))),
            constants.MAIN_MENU_PLANET_ICON_ROW_COUNT,
        ):
            icon_x = box.left + spacing
            for icon_id in row:
                tex_spacing = spacing / 2
                if icon_id == -1:
                    icon_tex = random_icon
                    tex_spacing = 0
                else:
                    icon_tex = god.assets.main_menu_planet_icons[icon_id]
                icon_rect = pygame.Rect(icon_x, icon_y, icon_size, icon_size)

                icon_draw_rect = pygame.Rect(
                    icon_x + tex_spacing,
                    icon_y + tex_spacing,
                    icon_size - tex_spacing * 2,
                    icon_size - tex_spacing * 2,
                )
                panel = 0
                if icon_id == self.selected_planet_icon:
                    panel = 2
                elif icon_rect.collidepoint(god.input.mouse_screen):
                    panel = 1
                    god.main_menu_input.report_hovering()
                    if input_clicked:
                        self.selected_planet_icon = icon_id
                icons.append((icon_tex, icon_rect, icon_draw_rect, panel))
                icon_x += icon_size + spacing
            icon_y += icon_size + spacing
            box.h += icon_size + spacing

        render_panel(box, cs)

        render_panel(
            name_entry_rect,
            cs,
            outline_alpha=self.new_entry.outline_alpha,
        )
        name_tex.color = self.new_entry.color
        name_tex.draw(None, name_rect)
        if self.new_entry.do_show_cursor:
            god.assets.white_tex.color = "white"
            god.assets.white_tex.alpha = constants.OPAQUE
            god.assets.white_tex.draw(None, name_cursor_rect)

        seed_title_tex.draw(None, seed_title_rect)

        render_panel(seed_entry_rect, cs, outline_alpha=self.seed_entry.outline_alpha)
        seed_tex.color = self.seed_entry.color
        seed_tex.draw(None, seed_rect)
        if self.seed_entry.do_show_cursor:
            god.assets.white_tex.color = "white"
            god.assets.white_tex.alpha = constants.OPAQUE
            god.assets.white_tex.draw(None, seed_cursor_rect)

        random_icon.alpha = (
            constants.OPAQUE
            if random_seed_hovering
            else constants.UI_PANEL_OUTLINE_ALPHA
        )
        random_icon.draw(None, random_seed_rect)
        random_icon.alpha = constants.OPAQUE

        icons_title_tex.draw(None, icons_title_rect)

        for texture, rect, draw_rect, panel in icons:
            texture.alpha = constants.OPAQUE
            texture.draw(None, draw_rect)
            if panel != 0:
                render_panel_outline(
                    rect,
                    cs,
                    outline_alpha=constants.OPAQUE
                    if panel == 2
                    else constants.UI_PANEL_OUTLINE_ALPHA,
                )
