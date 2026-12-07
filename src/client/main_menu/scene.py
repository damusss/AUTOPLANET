import functools
import random
import math

import pygame

from src import shared
from src import constants
from src.client import god
from src.client.panel import EntryLine
from src.object_data import Star, Dust, BlackHole
from src.client.main_menu.player import MainMenuPlayer
from src.client.main_menu.planet import SavedPlanet
from src.client.rendering import QuadsMesh, MeshRenderingLayer, TextureRenderingLayer

if constants.NEW_RENDER:
    from pygame._render import Texture, GeometryMesh
else:
    raise NotImplementedError


class MainMenuScene:
    def __init__(self):
        god.main_menu_scene = self
        self.mode = constants.MAIN_MENU_TITLE
        self.player = MainMenuPlayer()

        self.title_gear_angle = 0
        self.new_gear_angle = 0
        self.last_background_right = 0
        self.new_collide_time = pygame.time.get_ticks()

        self.anim_started = False
        self.anim_target_pos = pygame.Vector2()
        self.anim_start_time = 0
        self.anim_end_time = -math.inf
        self.anim_start_zoom = 1
        self.anim_name = None
        self.anim_on_end = lambda: ...

        self.build()

    def on_localhost_collide(self):
        if self.anim_started:
            return
        for entry in EntryLine.ALL_MAIN_MENU_ENTRYLINES:
            if entry.focused:
                return
        if not god.main_menu.localhost_listener_available:
            return
        self.start_anim(
            self.on_localhost_anim_end,
            self.localhost_rect.center,
            "localhost_join",
        )
        god.main_menu.start_play_localhost_world()

    def on_localhost_anim_end(self):
        god.main_menu.finalize_play_localhost_world()

    def on_planet_collide(self, world_id):
        if self.anim_started:
            return
        for entry in EntryLine.ALL_MAIN_MENU_ENTRYLINES:
            if entry.focused:
                return
        if god.main_menu.localhost_listener_available:
            return
        self.start_anim(
            functools.partial(self.on_planet_anim_end, world_id),
            self.planets_data[world_id]["rect"].center,
            "planet_join",
        )
        god.main_menu.start_play_world(world_id)

    def on_planet_anim_end(self, world_id):
        god.main_menu.finalize_play_world(world_id)

    def on_new_collide(self):
        if (
            pygame.time.get_ticks() - self.new_collide_time
            < constants.MAIN_MENU_ANIM_COOLDOWN * 2
        ):
            return
        if god.main_menu_ui.new_entry.error or god.main_menu_ui.seed_entry.error:
            self.new_collide_time = pygame.time.get_ticks()
            return

        name = god.main_menu_ui.new_entry.text.strip()
        if not name:
            god.main_menu_ui.new_entry.set_text(
                "World name must not be empty", error=True
            )
            self.new_collide_time = pygame.time.get_ticks()
            return

        seed, error = shared.validate_seed(god.main_menu_ui.seed_entry.text)
        if error is not None:
            god.main_menu_ui.seed_entry.set_text(error, error=True)
            self.new_collide_time = pygame.time.get_ticks()
            return

        world_id = shared.get_world_id()
        while (
            world_id in god.main_menu.saved_planets
            or world_id in god.main_menu.deleted_world_ids
        ):
            world_id = shared.get_world_id()

        planet = SavedPlanet(world_id).generate_new(
            god.main_menu_ui.selected_planet_icon,
            name,
            seed,
        )
        god.main_menu.new_planet(planet)

        god.main_menu_ui.selected_planet_icon = -1
        god.main_menu_ui.new_entry.set_text(constants.MAIN_MENU_NEW_WORLD_NAME)
        god.main_menu_ui.seed_entry.set_text("random")

        self.new_collide_time = pygame.time.get_ticks()
        self.build_planets()
        self.update_background(constants.MAIN_MENU_PLANET_SIZE * 2)

    def on_back_anim_end(self):
        self.player.hovering_world_id = None
        self.mode = constants.MAIN_MENU_TITLE

    def on_back_collide(self):
        if self.anim_started:
            return
        self.start_anim(
            self.on_back_anim_end, self.back_rect.center, "back", force_cooldown=True
        )

    def on_play_anim_end(self):
        self.player.hovering_world_id = None
        self.mode = constants.MAIN_MENU_PLAY

    def on_play_collide(self):
        if self.anim_started:
            return
        self.start_anim(
            self.on_play_anim_end, self.play_rect.center, "play", force_cooldown=True
        )

    def on_quit_anim_end(self):
        god.windowing.quit()

    def on_quit_collide(self):
        if self.anim_started:
            return
        self.start_anim(
            self.on_quit_anim_end, self.quit_circle[0], "quit", ignore_cooldown=True
        )

    def start_anim(
        self, on_end, target_pos, name, ignore_cooldown=False, force_cooldown=False
    ):
        if self.anim_started:
            return
        if (
            not ignore_cooldown
            and (self.anim_name == name or force_cooldown)
            and (
                pygame.time.get_ticks() - self.anim_end_time
                < constants.MAIN_MENU_ANIM_COOLDOWN
            )
        ):
            return
        self.anim_started = True
        self.anim_start_time = pygame.time.get_ticks()
        self.anim_start_zoom = god.camera.zoom
        self.anim_on_end = on_end
        self.anim_target_pos = pygame.Vector2(target_pos)
        self.anim_name = name

    def build(self):
        self.build_title()
        self.build_quit()
        self.build_play()
        self.build_back()
        self.build_planets()
        horizontal_borders = max(
            self.title_hitbox.width, self.planets_floor_hitbox.width
        )
        scene_width = horizontal_borders * 4
        self.build_background(scene_width)

    def build_planets(self):
        self.build_new_planet()
        self.build_localhost()
        planet_rightmost = self.build_saved_planets()
        left = self.localhost_rect.left
        right = self.back_rect.right
        right = max(right, planet_rightmost)
        self.planets_floor_hitbox = pygame.FRect(
            left, constants.MAIN_MENU_PLANETS_FLOOR_Y, right - left, 10
        )
        wall = pygame.FRect(0, 0, 10, constants.MAIN_MENU_SCENE_HEIGHT * 2)
        self.planets_walls = [
            wall.move_to(midright=self.planets_floor_hitbox.midleft),
            wall.move_to(midleft=self.planets_floor_hitbox.midright),
        ]

    def build_saved_planets(self):
        cursor = self.back_rect.right + constants.MAIN_MENU_PLANET_X_OFFSET
        y = self.back_rect.centery + constants.MAIN_MENU_PLANET_Y_OFFSET
        size = constants.MAIN_MENU_PLANET_SIZE
        spacing = constants.MAIN_MENU_PLANET_SPACING
        name_h = size * constants.MAIN_MENU_PLANET_NAME_HEIGHT_MULT
        shadow_mult = constants.MAIN_MENU_GALAXY_TEXT_SHADOW_MULT
        shadow_offset = size * constants.MAIN_MENU_GEAR_SHADOW_OFFSET_MULT
        self.planet_help_tex, help_rect = god.font.get_texture_and_rect(
            "Jump to play", "white", name_h / 1.5
        )
        self.planet_cant_play_tex, cant_play_rect = god.font.get_texture_and_rect(
            "Can't play\nA localhost server is already running", "red", name_h / 1.5
        )
        self.planets_data = {}
        for planet in god.main_menu.saved_planets.values():
            data: dict = {
                "planet_icon": god.assets.main_menu_planet_icons[planet.planet_icon_id],
            }
            rect = pygame.FRect(0, 0, size, size).move_to(midleft=(cursor, y))
            hover_rect = pygame.FRect(
                0, 0, size, constants.MAIN_MENU_SCENE_HEIGHT
            ).move_to(center=(rect.centerx, 0))
            data["rect"] = rect
            data["hover_rect"] = hover_rect
            data["circle"] = (
                pygame.Vector2(rect.center),
                max(rect.size) / 2,
                functools.partial(self.on_planet_collide, planet.world_id),
            )
            data["shadow_rect"] = pygame.FRect(0, 0, size, size).move_to(
                center=(rect.centerx + shadow_offset, rect.centery + shadow_offset)
            )
            name_tex, name_rect = god.font.get_texture_and_rect(
                planet.name, "white", name_h, size
            )
            name_rect = name_rect.move_to(center=rect.center)
            data["name_texture"] = name_tex
            data["name_rect"] = name_rect
            shadow_rect = pygame.FRect(
                0,
                0,
                name_rect.w * shadow_mult,
                name_rect.h * shadow_mult,
            ).move_to(center=name_rect.center)
            data["name_shadow_rect"] = shadow_rect
            data["help_rect"] = help_rect.move_to(
                midtop=(rect.centerx, rect.bottom + help_rect.h / 3)
            )
            data["cant_play_rect"] = cant_play_rect.move_to(
                midtop=(rect.centerx, rect.bottom + help_rect.h / 3)
            )

            cursor += size + spacing
            self.planets_data[planet.world_id] = data
        return cursor

    def build_new_planet(self):
        size = constants.MAIN_MENU_NEW_GEAR_SIZE
        self.new_rect = pygame.FRect(0, 0, size, size).move_to(
            midright=(
                self.back_rect.left + constants.MAIN_MENU_NEW_OFFSET,
                self.back_rect.centery + constants.MAIN_MENU_PLANET_Y_OFFSET,
            )
        )
        self.new_hover_rect = pygame.FRect(
            0, 0, size * 1.5, constants.MAIN_MENU_SCENE_HEIGHT
        ).move_to(center=(self.new_rect.centerx, 0))
        text_h = size * constants.MAIN_MENU_NEW_TEXT_HEIGHT_MULT
        self.new_text_texture, new_text_rect = god.font.get_texture_and_rect(
            "NEW", "white", text_h
        )
        self.new_text_rect = new_text_rect.move_to(center=self.new_rect.center)
        shadow_mult = constants.MAIN_MENU_GALAXY_TEXT_SHADOW_MULT
        self.new_shadow_rect = pygame.FRect(
            0,
            0,
            self.new_text_rect.w * shadow_mult,
            self.new_text_rect.h * shadow_mult,
        ).move_to(center=self.new_text_rect.center)
        gear_offset = size * constants.MAIN_MENU_GEAR_SHADOW_OFFSET_MULT
        self.new_gear_shadow_rect = pygame.FRect(0, 0, size, size).move_to(
            center=(
                self.new_rect.centerx + gear_offset,
                self.new_rect.centery + gear_offset,
            )
        )
        self.new_help_tex, help_rect = god.font.get_texture_and_rect(
            "Jump to create", "white", text_h / 3
        )
        self.new_help_rect = help_rect.move_to(midtop=self.new_rect.midbottom)

    def build_play(self):
        size = constants.MAIN_MENU_PLAY_SIZE
        ox, oy = constants.MAIN_MENU_PLAY_TITLE_OFFSET
        rif_x, rif_y = (self.title_gear_planet_rect.centerx, self.title_hitbox.top)
        self.play_rect = pygame.FRect(0, 0, size, size).move_to(
            center=(rif_x + ox, rif_y - oy)
        )
        self.play_dust_rect = pygame.FRect(
            0,
            0,
            size * constants.MAIN_MENU_GALAXY_DUST_WIDTH_MULT,
            size * constants.MAIN_MENU_GALAXY_DUST_HEIGHT_MULT,
        ).move_to(center=self.play_rect.center)
        self.play_text_texture, play_text_rect = god.font.get_texture_and_rect(
            "PLAY", "white", size * constants.MAIN_MENU_PLAY_TEXT_HEIGHT_MULT
        )
        self.play_text_rect = play_text_rect.move_to(center=self.play_rect.center)
        shadow_mult = constants.MAIN_MENU_GALAXY_TEXT_SHADOW_MULT
        self.play_shadow_rect = pygame.FRect(
            0,
            0,
            self.play_text_rect.w * shadow_mult,
            self.play_text_rect.h * shadow_mult,
        ).move_to(center=self.play_text_rect.center)

    def build_localhost(self):
        size = constants.MAIN_MENU_LOCALHOST_PLANET_SIZE
        ox, oy = constants.MAIN_MENU_LOCALHOST_PLANET_OFFSET
        self.localhost_rect = pygame.FRect(0, 0, size, size).move_to(
            midright=(self.new_rect.left + ox, self.back_rect.centery + oy)
        )
        self.localhost_dust_rect = pygame.FRect(0, 0, size / 1.5, size / 1.5).move_to(
            center=self.localhost_rect.center
        )
        self.localhost_text_tex, localhost_text_rect = god.font.get_texture_and_rect(
            "LOCALHOST\nWORLD",
            "white",
            size * constants.MAIN_MENU_LOCALHOST_TEXT_HEIGHT_MULT,
        )
        self.localhost_text_rect = localhost_text_rect.move_to(
            center=self.localhost_rect.center
        )
        shadow_mult = constants.MAIN_MENU_GALAXY_TEXT_SHADOW_MULT
        self.localhost_shadow_rect = pygame.FRect(
            0,
            0,
            self.localhost_text_rect.w * shadow_mult,
            self.localhost_text_rect.h * shadow_mult,
        ).move_to(center=self.localhost_text_rect.center)

    def build_back(self):
        size = constants.MAIN_MENU_BACK_SIZE
        self.back_rect = pygame.FRect(0, 0, size, size).move_to(
            center=self.play_rect.center
        )
        self.back_dust_rect = pygame.FRect(
            0,
            0,
            size * constants.MAIN_MENU_GALAXY_DUST_WIDTH_MULT,
            size * constants.MAIN_MENU_GALAXY_DUST_HEIGHT_MULT,
        ).move_to(center=self.back_rect.center)
        self.back_text_texture, back_text_rect = god.font.get_texture_and_rect(
            "BACK", "white", size * constants.MAIN_MENU_BACK_TEXT_HEIGHT_MULT
        )
        self.back_text_rect = back_text_rect.move_to(center=self.back_rect.center)
        shadow_mult = constants.MAIN_MENU_GALAXY_TEXT_SHADOW_MULT
        self.back_shadow_rect = pygame.FRect(
            0,
            0,
            self.back_text_rect.w * shadow_mult,
            self.back_text_rect.h * shadow_mult,
        ).move_to(center=self.back_text_rect.center)

    def build_quit(self):
        size = constants.MAIN_MENU_QUIT_SIZE
        ox, oy = constants.MAIN_MENU_QUIT_TITLE_OFFSET
        rif_x, rif_y = self.title_hitbox.topright
        self.quit_rect = pygame.FRect(0, 0, size, size).move_to(
            bottomright=(rif_x + ox, rif_y - oy)
        )
        event_horizon = size * constants.MAIN_MENU_BLACK_HOLE_HORIZON_MULT
        self.quit_circle = (
            pygame.Vector2(self.quit_rect.center),
            event_horizon / 2,
            self.on_quit_collide,
        )
        self.quit_dust_rect = pygame.FRect(
            0, 0, size * BlackHole.dust_scale, size * BlackHole.dust_scale
        ).move_to(center=self.quit_rect.center)
        self.quit_text_texture, quit_text_rect = god.font.get_texture_and_rect(
            "QUIT", "white", event_horizon * constants.MAIN_MENU_QUIT_TEXT_HEIGHT_MULT
        )
        self.quit_text_rect = quit_text_rect.move_to(center=self.quit_rect.center)

    def build_background(self, scene_w):
        scene_w = int(scene_w) + 1
        scene_h = int(constants.MAIN_MENU_SCENE_HEIGHT) + 1
        background_rect = pygame.FRect(0, 0, scene_w, scene_h).move_to(center=(0, 0))
        self.last_background_right = background_rect.right
        self.build_stars(background_rect, scene_w, scene_h, True)
        self.build_dusts(background_rect, scene_w, scene_h, True)

    def update_background(self, size):
        scene_w = int(size)
        scene_h = int(constants.MAIN_MENU_SCENE_HEIGHT) + 1
        background_rect = pygame.FRect(0, 0, scene_w, scene_h).move_to(
            midleft=(self.last_background_right, 0)
        )
        self.last_background_right = background_rect.right
        self.build_stars(background_rect, scene_w, scene_h, False)
        self.build_dusts(background_rect, scene_w, scene_h, False)

    def build_dusts(self, background_rect: pygame.FRect, scene_w, scene_h, reset=True):
        if reset:
            self.dust_layers: list[TextureRenderingLayer] = []
        chunk_area = constants.CHUNK_SIZE * constants.CHUNK_SIZE
        scene_area = background_rect.width * background_rect.height
        populate_factor = scene_area / chunk_area
        range_a = int(Dust.num_range[0] * populate_factor)
        range_b = int(Dust.num_range[1] * populate_factor)
        for i in range(random.randint(range_a, range_b)):
            size = random.uniform(*Dust.size_range)
            x, y = (
                random.uniform(0, background_rect.w),
                random.uniform(0, background_rect.h),
            )
            color = pygame.Color(Dust.gradient_a).lerp(
                Dust.gradient_b, random.uniform(0, 1)
            )
            layer = TextureRenderingLayer(
                god.assets.dust_particle_tex,
                pygame.FRect(
                    background_rect.x + x - size / 2,
                    background_rect.y + y - size / 2,
                    size,
                    size,
                ),
                color,
            )
            self.dust_layers.append(layer)

    def build_stars(self, background_rect: pygame.FRect, scene_w, scene_h, reset=True):
        if reset:
            self.star_layers = []
        stars_mesh = QuadsMesh()
        for cx in range(scene_w):
            for cy in range(scene_h):
                if random.uniform(0, 1) <= Star.chance:
                    sx = random.uniform(-0.1, 1.1) + cx
                    sy = random.uniform(-0.1, 1.1) + cy
                    ss = random.uniform(*Star.size_range)
                    stars_mesh.add(
                        pygame.Vector2(sx, sy),
                        ss,
                        (255, 255, 255, 255 * 0.8),
                    )
        layer = MeshRenderingLayer(
            GeometryMesh(stars_mesh.vertices, stars_mesh.indices),
            god.assets.star_tex,
            background_rect,
        )
        self.star_layers.append(layer)

    def build_title(self):
        self.title_aut_texture, title_aut_rect = god.font.get_texture_and_rect(
            "AUT", "white", constants.MAIN_MENU_TITLE_HEIGHT
        )
        self.title_planet_texture, title_planet_rect = god.font.get_texture_and_rect(
            "PLANET", "white", constants.MAIN_MENU_TITLE_HEIGHT
        )
        planet_size = (
            constants.MAIN_MENU_TITLE_HEIGHT
            * constants.MAIN_MENU_TITLE_PLANET_HEIGHT_MULT
        )
        gear_size = planet_size * constants.MAIN_MENU_GEAR_SIZE_MULT
        title_width = (
            title_aut_rect.w
            + constants.MAIN_MENU_TITLE_WORD_SPACING
            + planet_size
            + title_planet_rect.w
        )
        top = constants.MAIN_MENU_TITLE_TOP_Y
        self.title_aut_rect = title_aut_rect.move_to(topleft=(0 - title_width / 2, top))
        self.title_gear_planet_rect = pygame.FRect(
            0, 0, planet_size, planet_size
        ).move_to(midleft=self.title_aut_rect.midright)

        circle_center = pygame.Vector2(self.title_gear_planet_rect.center)
        circle_radius = min(self.title_gear_planet_rect.size) / 2
        radius_increase = (circle_radius * 2) * (7 / 60)
        circle_radius += radius_increase
        circle_center.y += radius_increase

        self.title_gear_planet_circle = (circle_center, circle_radius)
        self.title_planet_rect = title_planet_rect.move_to(
            topleft=(
                self.title_gear_planet_rect.right
                + constants.MAIN_MENU_TITLE_WORD_SPACING,
                top,
            )
        )
        self.title_hitbox = pygame.FRect(
            self.title_aut_rect.topleft, (title_width, constants.MAIN_MENU_TITLE_HEIGHT)
        )
        self.title_hitbox.top += (
            self.title_hitbox.h * constants.MAIN_MENU_TITLE_HITBOX_MOVE_MULT
        )
        self.title_gear_rect = pygame.FRect(0, 0, gear_size, gear_size).move_to(
            center=self.title_gear_planet_rect.center
        )
        gear_shadow_offset = gear_size * constants.MAIN_MENU_GEAR_SHADOW_OFFSET_MULT
        self.title_gear_shadow_rect = self.title_gear_rect.move(
            gear_shadow_offset, gear_shadow_offset
        )
        shadow_offset = gear_shadow_offset / 1.2
        self.title_gear_planet_shadow_rect = self.title_gear_planet_rect.move(
            shadow_offset, shadow_offset
        )
        self.title_aut_shadow_rect = self.title_aut_rect.move(
            shadow_offset, shadow_offset
        )
        self.title_planet_shadow_rect = self.title_planet_rect.move(
            shadow_offset, shadow_offset
        )

        wall = pygame.FRect(0, 0, 10, constants.MAIN_MENU_SCENE_HEIGHT * 2)
        self.title_walls = [
            wall.move_to(midright=self.title_hitbox.midleft),
            wall.move_to(midleft=self.title_hitbox.midright),
        ]

    def frame(self):
        self.title_gear_angle += god.dt * constants.MAIN_MENU_GEAR_ROTATE_SPEED
        self.new_gear_angle += god.dt * constants.MAIN_MENU_GEAR_ROTATE_SPEED
        if self.title_gear_angle > 360:
            self.title_gear_angle -= 360
        if self.new_gear_angle > 360:
            self.new_gear_angle -= 360

        hitboxes = []
        circles = []
        if self.mode == constants.MAIN_MENU_TITLE:
            hitboxes.append(self.title_hitbox)
            hitboxes += self.title_walls
            circles += [self.title_gear_planet_circle, self.quit_circle]
        elif self.mode == constants.MAIN_MENU_PLAY:
            hitboxes.append(self.planets_floor_hitbox)
            hitboxes.extend(self.planets_walls)
            circles += [data["circle"] for data in self.planets_data.values()]
        self.player.frame(hitboxes, circles)

        if self.anim_started:
            target_zoom = constants.MAIN_MENU_ANIM_TARGET_ZOOM
            t = (
                pygame.time.get_ticks() - self.anim_start_time
            ) / constants.MAIN_MENU_ANIM_ZOOM_TIME
            finised = False
            try:
                eased = 1 - math.sqrt(1 - t**4)
            except ValueError:
                finised = True
            else:
                god.camera.zoom = (
                    self.anim_start_zoom * (target_zoom / self.anim_start_zoom) ** eased
                )
            if finised or abs(god.camera.zoom - target_zoom) <= constants.ZERO:
                self.anim_started = False
                self.anim_end_time = pygame.time.get_ticks()
                god.camera.zoom = constants.MAIN_MENU_START_ZOOM
                self.player.reset_velocity()
                self.player.pos = self.anim_target_pos
                self.anim_on_end()
                self.anim_on_end = None
