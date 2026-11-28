import random
import math

import pygame

from src import shared
from src import constants
from src.client import god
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
        self.player = MainMenuPlayer()
        self.mode = constants.MAIN_MENU_TITLE

        self.title_gear_angle = 0
        self.new_gear_angle = 0

        self.new_collide_time = pygame.time.get_ticks()

        self.anim_started = False
        self.anim_target_pos = pygame.Vector2()
        self.anim_start_time = 0
        self.anim_end_time = -math.inf
        self.anim_start_zoom = 1
        self.anim_name = None
        self.anim_on_end = lambda: ...

        self.build()

    def on_new_collide(self):
        if (
            pygame.time.get_ticks() - self.new_collide_time
            < constants.MAIN_MENU_ANIM_COOLDOWN * 2
        ):
            return
        world_id = shared.get_world_id()
        while (
            world_id in god.main_menu.saved_planets
            or world_id in god.main_menu.deleted_world_ids
        ):
            world_id = shared.get_world_id()
        planet = SavedPlanet(world_id).generate_new()
        god.main_menu.new_planet(planet)
        self.new_collide_time = pygame.time.get_ticks()

    def on_back_anim_end(self):
        self.player.pos = pygame.Vector2(self.play_rect.center)
        self.player.angle = 0
        god.camera.zoom = constants.MAIN_MENU_START_ZOOM
        self.mode = constants.MAIN_MENU_TITLE

    def on_back_collide(self):
        if self.anim_started:
            return
        self.start_anim(self.on_back_anim_end, self.back_rect.center, "back")

    def on_play_anim_end(self):
        self.player.pos = pygame.Vector2(self.back_rect.center)
        self.player.angle = 0
        god.camera.zoom = constants.MAIN_MENU_START_ZOOM
        self.mode = constants.MAIN_MENU_PLAY

    def on_play_collide(self):
        if self.anim_started:
            return
        self.start_anim(self.on_play_anim_end, self.play_rect.center, "play")

    def on_quit_anim_end(self):
        god.windowing.quit()

    def on_quit_collide(self):
        if self.anim_started:
            return
        self.start_anim(
            self.on_quit_anim_end, self.quit_circle[0], "quit", ignore_cooldown=True
        )

    def start_anim(self, on_end, target_pos, name, ignore_cooldown=False):
        if self.anim_started:
            return
        if not ignore_cooldown and (
            pygame.time.get_ticks() - self.anim_end_time
            < constants.MAIN_MENU_ANIM_COOLDOWN
        ):
            return
        self.anim_started = True
        self.anim_start_time = pygame.time.get_ticks()
        self.anim_start_zoom = god.camera.zoom
        self.anim_on_end = on_end
        self.anim_target_pos = target_pos
        self.anim_name = name

    def build(self):
        self.build_title()
        self.build_quit()
        self.build_play()
        self.build_back()
        self.build_planets()
        horizontal_borders = self.title_hitbox.width
        scene_width = horizontal_borders * 3
        self.build_background(scene_width, constants.MAIN_MENU_SCENE_HEIGHT)

    def build_planets(self):
        self.build_new_planet()
        left = self.new_rect.left
        right = self.back_rect.right
        self.planets_floor_hitbox = pygame.FRect(
            left, constants.MAIN_MENU_PLANETS_FLOOR_Y, right - left, 1
        )
        wall = pygame.FRect(0, 0, 1, constants.MAIN_MENU_SCENE_HEIGHT * 2)
        self.planets_walls = [
            wall.move_to(midright=self.planets_floor_hitbox.midleft),
            wall.move_to(midleft=self.planets_floor_hitbox.midright),
        ]

    def build_new_planet(self):
        size = constants.MAIN_MENU_NEW_GEAR_SIZE
        self.new_rect = pygame.FRect(0, 0, size, size).move_to(
            midright=(
                self.back_rect.left + constants.MAIN_MENU_NEW_OFFSET,
                self.back_rect.centery + constants.MAIN_MENU_PLANET_Y_OFFSET,
            )
        )
        self.new_text_texture, new_text_rect = god.font.get_texture_and_rect(
            "NEW", "white", size * constants.MAIN_MENU_NEW_TEXT_HEIGHT_MULT
        )
        self.new_text_rect = new_text_rect.move_to(center=self.new_rect.center)
        shadow_mult = constants.MAIN_MENU_GALAXY_TEXT_SHADOW_MULT
        self.new_shadow_rect = pygame.FRect(
            0,
            0,
            self.new_text_rect.w * shadow_mult,
            self.new_text_rect.h * shadow_mult,
        ).move_to(center=self.new_text_rect.center)

    def build_play(self):
        size = constants.MAIN_MENU_PLAY_SIZE
        ox, oy = constants.MAIN_MENU_PLAY_TITLE_OFFSET
        rif_x, rif_y = (self.title_gear_planet_rect.centerx, self.title_hitbox.top)
        self.play_rect = pygame.FRect(0, 0, size, size).move_to(
            center=(rif_x + ox, rif_y - oy)
        )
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

    def build_back(self):
        size = constants.MAIN_MENU_BACK_SIZE
        self.back_rect = pygame.FRect(0, 0, size, size).move_to(
            center=self.play_rect.center
        )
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

    def build_background(self, scene_w, scene_h):
        background_rect = pygame.FRect(0, 0, scene_w, scene_h).move_to(center=(0, 0))
        scene_w = int(scene_w) + 1
        scene_h = int(scene_h) + 1
        self.build_stars(background_rect, scene_w, scene_h)
        self.build_dusts(background_rect, scene_w, scene_h)

    def build_dusts(self, background_rect: pygame.FRect, scene_w, scene_h):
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

    def build_stars(self, background_rect: pygame.FRect, scene_w, scene_h):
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
        self.stars_layer = MeshRenderingLayer(
            GeometryMesh(stars_mesh.vertices, stars_mesh.indices),
            god.assets.star_tex,
            background_rect,
        )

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

        wall = pygame.FRect(0, 0, 1, constants.MAIN_MENU_SCENE_HEIGHT * 2)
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
                self.anim_name = None
                self.anim_end_time = pygame.time.get_ticks()
                self.anim_on_end()
                self.anim_on_end = None
