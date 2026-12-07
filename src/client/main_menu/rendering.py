import pygame

from src import shared
from src import constants
from src.client import god
from src.object_data import BigStar
from src.client.main_menu.ui import MainMenuUI

if constants.NEW_RENDER:
    from pygame._render import Texture
else:
    from pygame._sdl2 import Texture


class MainMenuRendering:
    def __init__(self):
        self.renderer = god.windowing.renderer
        self.scene = god.main_menu_scene
        self.ui = MainMenuUI()

    def render(self):
        self.render_background()
        self.render_title()
        self.render_quit()
        self.render_play()
        self.render_back()
        self.render_localhost()
        self.render_new()
        self.render_planets()
        self.render_player()
        self.ui.render()

    def render_player(self):
        if self.scene.anim_started and god.camera.zoom >= 10:
            return
        player = self.scene.player
        player.texture.draw(
            None,
            god.camera.rect_to_screen(
                (
                    player.pos
                    - pygame.Vector2(constants.PLAYER_SIZE, constants.PLAYER_SIZE) / 2,
                    (constants.PLAYER_SIZE,) * 2,
                )
            ),
            flip_x=player.vel.x < 0,
            angle=player.angle,
        )
        """
        p, r = player.circle_hitbox
        pp, pr = self.scene.title_gear_planet_circle
        b = god.camera.rect_to_screen(((p[0]-r, p[1]-r), (r*2, r*2)))
        pb = god.camera.rect_to_screen(
            ((pp[0]-pr, pp[1]-pr),
            (pr*2, pr*2))
        )
        s = pygame.Surface(b.size, pygame.SRCALPHA)
        pygame.draw.circle(s, "red", (s.width/2, s.height/2), s.width/2, 1)
        ps = pygame.Surface(pb.size, pygame.SRCALPHA)
        pygame.draw.circle(ps, "yellow", (ps.width / 2, ps.height / 2), ps.width / 2, 1)

        t = Texture.from_surface(self.renderer, s)
        t.blend_mode = pygame.BLENDMODE_BLEND
        t2 = Texture.from_surface(self.renderer, ps)
        t2.blend_mode = pygame.BLENDMODE_BLEND
        t.draw(None, b)
        t2.draw(None, pb)
        """

    def render_planets(self):
        if self.scene.mode != constants.MAIN_MENU_PLAY:
            return

        for world_id, data in self.scene.planets_data.items():
            self.render_texture_and_shadow(
                data["planet_icon"], data["rect"], data["shadow_rect"]
            )
            god.assets.particle_tex.color = "black"
            god.assets.particle_tex.alpha = 180
            god.assets.particle_tex.draw(
                None, god.camera.rect_to_screen(data["name_shadow_rect"])
            )
            data["name_texture"].draw(
                None, god.camera.rect_to_screen(data["name_rect"])
            )
            if (
                god.main_menu_scene.anim_started
                and god.main_menu_scene.anim_name == "planet_join"
            ):
                continue
            if god.main_menu_scene.player.hovering_world_id == world_id:
                if god.main_menu.localhost_listener_available:
                    self.scene.planet_cant_play_tex.draw(
                        None, god.camera.rect_to_screen(data["cant_play_rect"])
                    )
                else:
                    self.scene.planet_help_tex.draw(
                        None, god.camera.rect_to_screen(data["help_rect"])
                    )

    def render_new(self):
        if self.scene.mode != constants.MAIN_MENU_PLAY:
            return
        self.render_texture_and_shadow(
            god.assets.main_menu_gear,
            self.scene.new_rect,
            self.scene.new_gear_shadow_rect,
            self.scene.new_gear_angle,
        )
        god.assets.particle_tex.color = "black"
        god.assets.particle_tex.alpha = 180
        god.assets.particle_tex.draw(
            None, god.camera.rect_to_screen(self.scene.new_shadow_rect)
        )
        self.scene.new_text_texture.draw(
            None, god.camera.rect_to_screen(self.scene.new_text_rect)
        )
        if god.main_menu_scene.player.hovering_new:
            self.scene.new_help_tex.draw(
                None, god.camera.rect_to_screen(self.scene.new_help_rect)
            )

    def render_localhost(self):
        if (
            self.scene.mode != constants.MAIN_MENU_PLAY
            or not god.main_menu.localhost_listener_available
        ):
            return

        god.assets.dust_star_particle_tex.color = (
            constants.MAIN_MENU_LOCALHOST_PLANET_DUST_COLOR
        )
        god.assets.dust_star_particle_tex.draw(
            None, god.camera.rect_to_screen(self.scene.localhost_dust_rect)
        )
        god.assets.main_menu_ringed_planet.draw(
            None, god.camera.rect_to_screen(self.scene.localhost_rect)
        )

        if self.scene.anim_started and self.scene.anim_name == "localhost_join":
            return

        god.assets.particle_tex.color = "black"
        god.assets.particle_tex.alpha = 180
        god.assets.particle_tex.draw(
            None, god.camera.rect_to_screen(self.scene.localhost_shadow_rect)
        )
        self.scene.localhost_text_tex.draw(
            None, god.camera.rect_to_screen(self.scene.localhost_text_rect)
        )

    def render_back(self):
        if self.scene.mode != constants.MAIN_MENU_PLAY:
            return

        god.assets.dust_star_particle_tex.color = (
            constants.MAIN_MENU_BLUE_GALAXY_DUST_COLOR
        )
        god.assets.dust_star_particle_tex.draw(
            None,
            god.camera.rect_to_screen(self.scene.back_dust_rect),
            angle=constants.MAIN_MENU_GALAXY_DUST_ANGLE,
        )
        god.assets.main_menu_blue_galaxy.draw(
            None, god.camera.rect_to_screen(self.scene.back_rect)
        )

        if self.scene.anim_started and self.scene.anim_name == "back":
            return

        god.assets.particle_tex.color = "black"
        god.assets.particle_tex.alpha = 180
        god.assets.particle_tex.draw(
            None, god.camera.rect_to_screen(self.scene.back_shadow_rect)
        )
        self.scene.back_text_texture.draw(
            None, god.camera.rect_to_screen(self.scene.back_text_rect)
        )

    def render_play(self):
        if self.scene.mode != constants.MAIN_MENU_TITLE:
            return

        god.assets.dust_star_particle_tex.color = (
            constants.MAIN_MENU_GREEN_GALAXY_DUST_COLOR
        )
        god.assets.dust_star_particle_tex.draw(
            None,
            god.camera.rect_to_screen(self.scene.play_dust_rect),
            angle=constants.MAIN_MENU_GALAXY_DUST_ANGLE,
        )
        god.assets.main_menu_green_galaxy.draw(
            None, god.camera.rect_to_screen(self.scene.play_rect)
        )

        if self.scene.anim_started and self.scene.anim_name == "play":
            return

        god.assets.particle_tex.color = "black"
        god.assets.particle_tex.alpha = 180
        god.assets.particle_tex.draw(
            None, god.camera.rect_to_screen(self.scene.play_shadow_rect)
        )
        self.scene.play_text_texture.draw(
            None, god.camera.rect_to_screen(self.scene.play_text_rect)
        )

    def render_quit(self):
        if self.scene.mode != constants.MAIN_MENU_TITLE:
            return

        god.assets.dust_star_particle_tex.color = BigStar.colors[0]
        god.assets.dust_star_particle_tex.draw(
            None, god.camera.rect_to_screen(self.scene.quit_dust_rect)
        )
        god.assets.main_menu_black_hole.draw(
            None, god.camera.rect_to_screen(self.scene.quit_rect)
        )

        if self.scene.anim_started and self.scene.anim_name == "quit":
            return

        god.assets.particle_tex.color = "black"
        god.assets.particle_tex.alpha = 200
        god.assets.particle_tex.draw(
            None, god.camera.rect_to_screen(self.scene.quit_text_rect)
        )
        self.scene.quit_text_texture.color = "white"
        self.scene.quit_text_texture.draw(
            None, god.camera.rect_to_screen(self.scene.quit_text_rect)
        )

    def render_title(self):
        if self.scene.mode != constants.MAIN_MENU_TITLE:
            return

        self.render_texture_and_shadow(
            self.scene.title_aut_texture,
            self.scene.title_aut_rect,
            self.scene.title_aut_shadow_rect,
        )
        self.render_texture_and_shadow(
            god.assets.main_menu_title_planet,
            self.scene.title_gear_planet_rect,
            self.scene.title_gear_planet_shadow_rect,
        )
        self.render_texture_and_shadow(
            god.assets.main_menu_gear,
            self.scene.title_gear_rect,
            self.scene.title_gear_shadow_rect,
            self.scene.title_gear_angle,
        )
        self.render_texture_and_shadow(
            self.scene.title_planet_texture,
            self.scene.title_planet_rect,
            self.scene.title_planet_shadow_rect,
        )

    def render_background(self):
        for star_layer in self.scene.star_layers:
            star_layer.render(self.renderer)
        for dust_layer in self.scene.dust_layers:
            dust_layer.render(self.renderer)

    def render_texture_and_shadow(self, texture, rect, shadow_rect, angle=0):
        texture.color = "black"
        texture.draw(None, god.camera.rect_to_screen(shadow_rect), angle=angle)
        texture.color = "white"
        texture.draw(None, god.camera.rect_to_screen(rect), angle=angle)
