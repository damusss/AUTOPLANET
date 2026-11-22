import math
import typing
import random

import pygame

from src import shared
from src import constants
from src.server import god
from src.object_data import ItemOD

if typing.TYPE_CHECKING:
    from src.server.player import Player
    from src.server.drop import Drop


class Pet:
    REGISTERED_PETS: typing.ClassVar[dict[str, type["Pet"]]] = {}

    def __init_subclass__(cls, name_id: str):
        Pet.REGISTERED_PETS[name_id] = cls

    @classmethod
    def get_pet(cls, player: Player, pet_od: ItemOD):
        return cls.REGISTERED_PETS[pet_od.name_id](player, pet_od)

    def __init__(self, player: Player, pet_od: ItemOD):
        self.player: Player = player
        self.pet_od: ItemOD = pet_od
        target = self.get_player_follow_target()
        self.pos: pygame.Vector2 = target
        self.target: pygame.Vector2 = target
        self.following: bool = True
        self.reach_speed: float = constants.PET_SPEED
        self.anim_offset = random.uniform(0, math.tau)
        self.hitbox = pygame.FRect(
            0, 0, constants.PET_SIZE, constants.PET_SIZE
        ).move_to(center=self.pos)

    def get_player_follow_target(self):
        direction = -1
        if self.player.vel.x < 0:
            direction = 1
        return self.player.pos + (
            constants.PET_FOLLOW_OFFSET[0] * direction,
            constants.PET_FOLLOW_OFFSET[1],
        )

    def follow_target(self):
        if self.following:
            self.target = self.get_player_follow_target()
            if self.player.vel.magnitude() > 5:
                speed = constants.PET_RUSH_SPEED
            else:
                speed = constants.PET_SPEED
            self.pos = self.pos.lerp(self.target, god.dt * speed)
        else:
            diff = self.target - self.pos
            if diff.magnitude_squared() != 0:
                self.pos += diff.normalize() * self.reach_speed * god.dt
        self.hitbox.center = self.pos

    def update(self):
        self.follow_target()

    def get_client_data(self):
        if abs(self.pos.x - self.target.x) < 0.1:
            if self.pos.x - self.player.pos.x > 0:
                direction = -1
            else:
                direction = 1
        else:
            if (self.pos.x - self.target.x) > 0:
                direction = -1
            else:
                direction = 1
        display_pos = self.pos + (
            0,
            shared.get_float_anim(
                constants.PET_SIZE / 2, constants.PET_ANIM_TIME_MULT, self.anim_offset
            ),
        )
        return [
            self.pet_od.uid,
            *shared.round_vec(display_pos),
            direction,
        ]


class LampPet(Pet, name_id="pet_lamp"):
    def __init__(self, player: Player, pet_od: ItemOD):
        super().__init__(player, pet_od)


class CollectorPet(Pet, name_id="pet_collector"):
    def __init__(self, player: Player, pet_od: ItemOD):
        super().__init__(player, pet_od)
        self.drop_target: Drop | None = None
        self.reach_speed = constants.COLLECTOR_PET_REACH_SPEED

    def update(self):
        self.follow_target()
        if self.drop_target is not None:
            self.target = self.drop_target.pos
            if self.drop_target.hitbox.colliderect(self.hitbox):
                if self.drop_target.alive:
                    self.drop_target.interact(self.player.inventory)
                self.drop_target = None
                self.following = True
        elif self.pos.distance_to(self.player.pos) < constants.COLLECTOR_PET_RADIUS:
            colliding_chunks = god.world.load_or_get_chunks(
                shared.get_chunk_keys_colliding_circle(
                    self.pos, constants.COLLECTOR_PET_RADIUS
                )
            )
            closest_drop: Drop | None = None
            closest_distance = math.inf
            for chunk in colliding_chunks:
                for drop in chunk.drops:
                    dist = drop.pos.distance_to(self.pos)
                    if (
                        dist < closest_distance
                        and dist < constants.COLLECTOR_PET_RADIUS
                        and drop.pos.distance_to(self.player.pos)
                        < constants.COLLECTOR_PET_RADIUS
                        and self.player.inventory.has_space(drop.item, 1)
                    ):
                        closest_drop = drop
                        closest_distance = dist
            if closest_drop is not None:
                self.drop_target = closest_drop
                self.target = self.drop_target.pos
                self.following = False
