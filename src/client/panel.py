import pygame

from src import constants
from src.client import god


class EntryLine:
    ALL_WORLD_ENTRYLINES = []
    ALL_MAIN_MENU_ENTRYLINES = []

    def __init__(self, main_menu, text_h_mult, text, placeholder, character_limit=None, extra_data=None, on_submit=None):
        self.text: str = text
        self.cursor = len(self.text)
        self.placeholder = placeholder
        self.text_h_mult = text_h_mult
        self.rect = pygame.Rect()
        self.focused = False
        self.cursor_visible = True
        self.last_blink = 0
        self.character_limit = character_limit
        self.extra_data = extra_data
        self.on_submit = on_submit
        self.error = False

        self.all_list = (
            EntryLine.ALL_MAIN_MENU_ENTRYLINES
            if main_menu
            else EntryLine.ALL_WORLD_ENTRYLINES
        )
        self.all_list.append(self)

    @property
    def color(self):
        if self.error:
            return constants.RED_BAD
        if not self.text:
            return constants.UI_INFO_DESCR_COL
        return "white"

    @property
    def outline_alpha(self):
        if self.focused:
            return constants.OPAQUE
        return constants.UI_PANEL_OUTLINE_ALPHA

    @property
    def do_show_cursor(self):
        return self.cursor_visible and self.focused

    def textinput_event(self, text):
        self.insert_text(text)

    def keydown_event(self, key, keymod):
        if keymod & pygame.KMOD_CTRL:
            if key == pygame.K_c:
                self.blink()
                pygame.scrap.put_text(self.text)
            elif key == pygame.K_v:
                self.blink()
                self.insert_text(pygame.scrap.get_text())
        elif keymod & pygame.KMOD_SHIFT:
            if key == pygame.K_BACKSPACE:
                self.blink()
                self.text = ""
                self.cursor = 0
                self.error = False
        else:
            if key == pygame.K_LEFT:
                self.blink()
                if self.cursor > 0:
                    self.cursor -= 1
            elif key == pygame.K_RIGHT:
                self.blink()
                if self.cursor < len(self.text):
                    self.cursor += 1
            elif key == pygame.K_UP:
                self.cursor = 0
                self.blink()
            elif key == pygame.K_DOWN:
                self.cursor = len(self.text)
                self.blink()
            elif key == pygame.K_BACKSPACE:
                self.blink()
                if self.error:
                    self.set_text("")
                else:
                    if self.cursor > 0:
                        self.text = self.text[: self.cursor - 1] + self.text[self.cursor :]
                        self.cursor -= 1
            elif key == pygame.K_DELETE:
                self.blink()
                if self.error:
                    self.set_text("")
                else:
                    if self.cursor < len(self.text):
                        self.text = self.text[: self.cursor] + self.text[self.cursor + 1 :]

    def insert_text(self, text):
        if self.error:
            self.set_text("")
        if not text:
            return
        if self.character_limit is not None:
            available = self.character_limit - len(self.text)
            extra = len(text) - available
            if extra > 0:
                if extra == len(text):
                    return
                text = text[: len(text) - extra]
        self.text = self.text[: self.cursor] + text + self.text[self.cursor :]
        self.cursor += len(text)

    def set_text(self, text, error=False):
        self.text = text
        self.cursor = len(self.text)
        self.error = error
        if error:
            for entry in self.all_list:
                entry.focused = False
            self.focused = True

    def blink(self):
        self.cursor_visible = True
        self.last_blink = pygame.time.get_ticks()

    def update(self, rect, clicked):
        self.rect = rect
        if clicked:
            if self.rect.collidepoint(god.input.mouse_screen):
                for entry in self.all_list:
                    entry.focused = False
                self.focused = True
                self.blink()
            else:
                self.focused = False

        if (
            pygame.time.get_ticks() - self.last_blink
            >= constants.UI_ENTRY_LINE_BLINK_COOLDOWN
        ):
            self.last_blink = pygame.time.get_ticks()
            self.cursor_visible = not self.cursor_visible

        text_h = self.rect.height * self.text_h_mult
        draw_text = self.text
        if self.text == "":
            draw_text = self.placeholder
        text_tex, text_rect = god.font.get_texture_and_rect(draw_text, "white", text_h)
        spacing = self.rect.height - text_h
        text_rect = text_rect.move_to(
            midleft=(self.rect.left + spacing, self.rect.centery)
        )
        cursor_text = self.text[: self.cursor]
        if cursor_text:
            left_size = god.font.get_texture_and_rect(cursor_text, "white", text_h)[
                1
            ].width
        else:
            left_size = 0
        cursor_rect = pygame.Rect(0, 0, 2, text_h).move_to(
            midleft=(text_rect.left + left_size, text_rect.centery)
        )
        return text_tex, text_rect, cursor_rect


class IconButton:
    def __init__(self, icon_name, corner_size, icon_mult=1):
        self.icon_name = icon_name
        self.icon_mult = icon_mult
        self.corner_size = corner_size
        self.hitbox = pygame.Rect()

    def clicked(self, event: pygame.Event):
        return event.button == pygame.BUTTON_LEFT and self.hitbox.collidepoint(
            event.pos
        )

    def render(self, rect: pygame.Rect):
        self.hitbox = rect
        cs = self.corner_size
        hover = rect.collidepoint(god.input.mouse_screen)
        if isinstance(self.corner_size, str):
            cs = min(self.hitbox.w, self.hitbox.h) * float(self.corner_size)
        render_panel(
            rect,
            cs,
            outline_alpha=constants.OPAQUE
            if hover
            else constants.UI_PANEL_OUTLINE_ALPHA,
        )
        icon = god.assets.icons_texs[self.icon_name]
        icon.alpha = constants.UI_ICON_BTN_ALPHA
        icon.draw(
            None,
            pygame.Rect(0, 0, rect.w * self.icon_mult, rect.h * self.icon_mult).move_to(
                center=rect.center
            ),
        )
        icon.alpha = constants.OPAQUE
        if hover:
            god.ui.cursor = constants.CURSOR_HOVER


def render_panel_bg(
    rect, corner_size, bg_alpha=constants.UI_PANEL_BG_ALPHA, bg_color="black"
):
    render_panel(rect, corner_size, 0, bg_alpha, 0, bg_color, None)


def render_rect_bg(rect, bg_alpha=constants.UI_PANEL_BG_ALPHA, bg_color="black"):
    white = god.assets.white_tex
    white.alpha = bg_alpha
    white.color = bg_color
    white.draw(None, rect)


def render_panel_outline(
    rect,
    corner_size,
    outline_width=constants.UI_OUTLINE_W,
    outline_alpha=constants.UI_PANEL_OUTLINE_ALPHA,
    outline_color="white",
):
    render_panel(
        rect, corner_size, outline_width, 0, outline_alpha, None, outline_color
    )


def get_corner_bg_texture(cs: float):
    cs = int(cs)
    if f"corner_bg_{cs}" in god.assets.cached_texs:
        bg_tex = god.assets.cached_texs[f"corner_bg_{cs}"]
    else:
        surf = pygame.Surface((cs, cs), pygame.SRCALPHA)
        pygame.draw.aacircle(surf, "white", (cs, cs), cs)
        bg_tex = god.assets.load_tex(surf)
        god.assets.cached_texs[f"corner_bg_{cs}"] = bg_tex
    return bg_tex


def render_panel(
    rect: pygame.FRect | pygame.Rect,
    corner_size,
    outline_width=constants.UI_OUTLINE_W,
    bg_alpha=constants.UI_PANEL_BG_ALPHA,
    outline_alpha=constants.UI_PANEL_OUTLINE_ALPHA,
    bg_color: pygame.typing.ColorLike | None = "black",
    outline_color: pygame.typing.ColorLike | None = "white",
    sharp_bg_corners=None,
):
    if sharp_bg_corners is None:
        sharp_bg_corners = []
    if not isinstance(rect, pygame.Rect | pygame.FRect):
        rect = pygame.FRect(rect)
    cs = corner_size
    if rect.w < cs * 2:
        rect.w = cs * 2
    if rect.h < cs * 2:
        rect.h = cs * 2
    cw = outline_width
    if bg_color is not None and cs > 0:
        bg_tex = get_corner_bg_texture(cs)
        bg_tex.alpha = bg_alpha
        bg_tex.color = bg_color
    else:
        bg_tex = None
    if outline_color is not None and cs > 0:
        if f"corner_outline_{cs}_{cw}" in god.assets.cached_texs:
            outline_tex = god.assets.cached_texs[f"corner_outline_{cs}_{cw}"]
        else:
            surf = pygame.Surface((cs, cs), pygame.SRCALPHA)
            pygame.draw.aacircle(surf, "white", (cs, cs), cs, cw)
            outline_tex = god.assets.load_tex(surf)
            god.assets.cached_texs[f"corner_outline_{cs}_{cw}"] = outline_tex
        outline_tex.alpha = outline_alpha
        outline_tex.color = outline_color
    else:
        outline_tex = None
    white = god.assets.white_tex
    if bg_color is not None:
        white.alpha = bg_alpha
        white.color = bg_color
        white.draw(None, (rect.x + cs, rect.y + cs, rect.w - cs * 2, rect.h - cs * 2))
    for size, a, color in [
        (cs, bg_alpha, bg_color),
        (cw, outline_alpha, outline_color),
    ]:
        if color is None:
            continue
        white.alpha = a
        white.color = color
        if cs * 2 < rect.w:
            white.draw(None, (rect.x + cs, rect.y, rect.w - cs * 2, size))
            white.draw(None, (rect.x + cs, rect.bottom - size, rect.w - cs * 2, size))
        if cs * 2 < rect.h:
            y_add = 0
            h_sub = 0
            if cs == 0:
                y_add = 1
                h_sub = 2
            white.draw(
                None, (rect.x, rect.y + cs + y_add, size, rect.h - cs * 2 - h_sub)
            )
            white.draw(
                None,
                (rect.right - size, rect.y + cs + y_add, size, rect.h - cs * 2 - h_sub),
            )
    for tex in [bg_tex, outline_tex]:
        if tex is None:
            continue
        (tex if tex is outline_tex or "tl" not in sharp_bg_corners else white).draw(
            None, (rect.x, rect.y, cs, cs)
        )
        (tex if tex is outline_tex or "tr" not in sharp_bg_corners else white).draw(
            None, (rect.right - cs, rect.y, cs, cs), flip_x=True
        )
        (tex if tex is outline_tex or "bl" not in sharp_bg_corners else white).draw(
            None, (rect.x, rect.bottom - cs, cs, cs), flip_y=True
        )
        (tex if tex is outline_tex or "br" not in sharp_bg_corners else white).draw(
            None, (rect.right - cs, rect.bottom - cs, cs, cs), flip_x=True, flip_y=True
        )
