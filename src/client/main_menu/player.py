import typing

import pygame

from src import shared
from src import constants
from src.client import god


class MainMenuPlayer:
    def __init__(self):
        self.pos = pygame.Vector2()
        self.vel = pygame.Vector2()
        self.slide_vel_x = 0
        self.input_dir = pygame.Vector2()
        self.running = False
        self.jumping = False
        self.frame_kind = constants.PLAYER_IDLE
        self.frame_index = 0
        self.last_frame = god.world.get_ticks()
        self.frame_speed = constants.IDLE_FRAME_SPEED
        self.frames = god.assets.player_idle_texs
        self.texture = self.frames[0]
        self.hovering_world_id = None
        self.hovering_new = False
        self.angle = 0

    @property
    def hitbox(self):
        return pygame.FRect(
            pygame.Vector2(
                self.pos.x - constants.PLAYER_HITBOX[0] / 2,
                self.pos.y - constants.PLAYER_HITBOX[1] / 2,
            )
            + constants.PLAYER_HITBOX_OFFSET,
            constants.PLAYER_HITBOX,
        )

    @property
    def circle_hitbox(self):
        hitbox = self.hitbox
        return hitbox.center, max(hitbox.size) / 2

    def reset_velocity(self):
        self.angle = 0
        self.vel = pygame.Vector2()
        self.slide_vel_x = 0
        self.input_dir = pygame.Vector2()

    def start_pos(self, feet_pos=None):
        self.reset_velocity()
        hitbox = self.hitbox
        center = pygame.Vector2(hitbox.center)
        if feet_pos is None:
            circle = god.main_menu_scene.title_gear_planet_circle
            hitbox.midbottom = (circle[0].x, circle[0].y - circle[1])
        else:
            hitbox.midbottom = feet_pos
        self.pos += hitbox.center - center

    def frame(
        self,
        hitboxes: list[pygame.FRect],
        circles: list[
            tuple[pygame.Vector2, float] | tuple[pygame.Vector2, float, typing.Callable]
        ],
    ):
        if god.main_menu_scene.anim_started:
            self.pos = self.pos.lerp(
                god.main_menu_scene.anim_target_pos,
                god.dt * constants.PLAYER_LERP_SPEED / 2,
            )
            self.texture = god.assets.player_idle_texs[-1]
            self.angle += god.dt * constants.MAIN_MENU_ANIM_ROTATE_SPEED
            return

        self.input_dir.x = pygame.math.lerp(
            self.input_dir.x,
            god.main_menu_input.input_dir.x,
            god.dt * constants.PLAYER_LERP_SPEED,
            True,
        )
        if self.pos.y > constants.MAIN_MENU_FLY_LIMIT:
            self.input_dir.y = god.main_menu_input.input_dir.y
        else:
            self.input_dir.y = 0

        speed = constants.MAIN_MENU_PLAYER_SPEED
        if god.main_menu_input.speed_modifier:
            speed *= 2
        self.vel.x = self.input_dir.x * speed + self.slide_vel_x
        self.vel.y += constants.GRAVITY * god.dt

        if abs(self.input_dir.y) > constants.ZERO:
            self.vel.y += (
                self.input_dir.y * constants.MAIN_MENU_PLAYER_JUMP_SPEED * god.dt
            )

        self.vel.y = pygame.math.clamp(
            self.vel.y, constants.PLAYER_MAX_VEL, constants.PLAYER_TERMINAL_VEL
        )

        self.pos.x += self.vel.x * god.dt
        self.collisions_x(hitboxes)
        self.pos.y += self.vel.y * god.dt
        self.collisions_y(hitboxes)

        on_circle = self.collisions_circles(circles)

        self.jumping = (abs(self.vel.y) > constants.ZERO) and not (
            on_circle and self.running
        )

        self.scene_collisions()

        if self.jumping:
            if self.running:
                self.texture = god.assets.player_run_texs[0]
                self.frame_kind = constants.PLAYER_RUN
            else:
                self.texture = god.assets.player_idle_texs[-1]
                self.frame_kind = constants.PLAYER_IDLE
        else:
            if self.running:
                frame_kind = constants.PLAYER_RUN
                if self.frames is not god.assets.player_run_texs:
                    self.frames = god.assets.player_run_texs
                    self.frame_speed = constants.RUN_FRAME_SPEED
                    self.frame_index = self.frame_index % len(self.frames)
            else:
                frame_kind = constants.PLAYER_IDLE
                if self.frames is not god.assets.player_idle_texs:
                    self.frames = god.assets.player_idle_texs
                    self.frame_speed = constants.IDLE_FRAME_SPEED
                    self.frame_index = self.frame_index % len(self.frames)

            if pygame.time.get_ticks() - self.last_frame >= self.frame_speed * 1000:
                self.last_frame = god.world.get_ticks()
                self.frame_index += 1
                if self.frame_index >= len(self.frames):
                    self.frame_index = 0
                self.texture = self.frames[self.frame_index]
                self.frame_kind = frame_kind

    def scene_collisions(self):
        self.hovering_new = False
        self.hovering_world_id = None
        if god.main_menu_scene.mode == constants.MAIN_MENU_TITLE:
            if self.hitbox.colliderect(god.main_menu_scene.play_text_rect):
                god.main_menu_scene.on_play_collide()
        elif god.main_menu_scene.mode == constants.MAIN_MENU_PLAY:
            hitbox = self.hitbox

            if hitbox.colliderect(god.main_menu_scene.back_text_rect):
                god.main_menu_scene.on_back_collide()
            elif hitbox.colliderect(god.main_menu_scene.new_text_rect):
                god.main_menu_scene.on_new_collide()
            elif hitbox.colliderect(god.main_menu_scene.localhost_text_rect):
                god.main_menu_scene.on_localhost_collide()

            if hitbox.colliderect(god.main_menu_scene.new_hover_rect):
                self.hovering_new = True
            for world_id, data in god.main_menu_scene.planets_data.items():
                if hitbox.colliderect(data["hover_rect"]):
                    self.hovering_world_id = world_id
                    break

    def collisions_circles(
        self,
        circles: list[
            tuple[pygame.Vector2, float] | tuple[pygame.Vector2, float, typing.Callable]
        ],
    ):
        player_center, player_radius = self.circle_hitbox
        on_circle = False
        hit_any = False
        hit_on_collide = None
        has_input = abs(god.main_menu_input.input_dir.x) > constants.ZERO

        for center, radius, *on_collide in circles:
            on_collide = on_collide[0] if on_collide else None

            delta = player_center - center
            dist_squared = delta.magnitude_squared()
            min_dist = player_radius + radius

            if dist_squared < min_dist * min_dist:
                hit_any = True
                hit_on_collide = on_collide
                if dist_squared > constants.ZERO:
                    dist = dist_squared**0.5
                    normal = delta / dist
                else:
                    dist = 0
                    normal = pygame.Vector2(0, -1)

                overlap = min_dist - dist
                self.pos += normal * overlap

                vel_into_circle = self.vel.dot(normal)
                if vel_into_circle < 0:
                    self.vel -= normal * vel_into_circle

                    if not has_input:
                        self.slide_vel_x = self.vel.x
                        self.input_dir.x = 0.0
                    else:
                        self.slide_vel_x = 0

                if normal.y < -0.5:
                    on_circle = True

        if not hit_any:
            self.slide_vel_x = pygame.math.lerp(
                self.slide_vel_x, 0.0, god.dt * constants.PLAYER_LERP_SPEED, True
            )
        if hit_on_collide is not None:
            hit_on_collide()

        return on_circle

    def collisions_x(self, rects: list[pygame.FRect]):
        prev_hitbox = self.hitbox
        hitbox = self.hitbox
        for rect in rects:
            if rect.colliderect(hitbox):
                if (
                    hitbox.bottom <= rect.top + constants.ZERO * 100
                    or hitbox.top >= rect.bottom - constants.ZERO * 100
                ):
                    continue
                do_break = False
                if rect.centerx > hitbox.right > rect.left:
                    hitbox.right = rect.left - constants.ZERO
                    self.vel.x = constants.ZERO
                    self.input_dir.x = 0
                    do_break = True
                elif rect.centerx < hitbox.left < rect.right:
                    hitbox.left = rect.right + constants.ZERO
                    self.vel.x = -constants.ZERO
                    self.input_dir.x = -constants.ZERO
                    do_break = True
                if do_break:
                    self.pos.x += hitbox.x - prev_hitbox.x
                    self.slide_vel_x = 0
                    break

    def collisions_y(self, rects: list[pygame.FRect]):
        prev_hitbox = self.hitbox
        hitbox = self.hitbox
        for rect in rects:
            if rect.colliderect(hitbox):
                do_break = False
                if rect.centery > hitbox.bottom > rect.top:
                    hitbox.bottom = rect.top
                    self.vel.y = 0
                    self.input_dir.y = 0
                    self.slide_vel_x = 0
                    do_break = True
                elif rect.centery < hitbox.top < rect.bottom:
                    hitbox.top = rect.bottom
                    self.vel.y = 0
                    do_break = True
                if do_break:
                    self.pos.y += hitbox.y - prev_hitbox.y
                    break
