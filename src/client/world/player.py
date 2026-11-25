import pygame

from src import shared
from src import constants
from src.client import god
from src.object_data import ItemOD, BuildingOD
from src.client.world.chunk import LightData

if constants.NEW_RENDER:
    from pygame._render import Texture
else:
    from pygame._sdl2 import Texture


class Pet:
    def __init__(self, item_uid: int, pos, direction):
        self.pet_od: ItemOD = ItemOD.get(item_uid)
        self.pos = pygame.Vector2(pos)
        self.direction = direction


class PlayerLike:
    name: str
    pos: pygame.Vector2
    vel: pygame.Vector2
    texture: Texture | None
    light: LightData
    name_texture: Texture
    pet: Pet | None
    frame_index: int
    frame_kind: str

    def get_hand_info(self):...


class OtherPlayer(PlayerLike):
    def __init__(self, pos, player_id, name):
        self.id = player_id
        self.name = name
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2()
        self.frame_kind = constants.PLAYER_IDLE
        self.frame_index = 0
        self.building_preview: list | None = None
        self.break_data: tuple[int, tuple[float, float], float] | list | None = None
        self.pet: Pet | None = None
        self.hand: ItemOD|None = None
        self.mouse_world = pygame.Vector2()
        frames = god.assets.player_texs[self.frame_kind]
        self.texture = frames[int(self.frame_index) % len(frames)]
        self.light = LightData(
            f"other_player_{player_id}",
            constants.PLAYER_LIGHT_RADIUS,
            constants.PLAYER_LIGHT_INTENSITY,
            constants.PLAYER_LIGHT_COLOR,
        )

    def get_hand_info(self):
        return self.hand, self.mouse_world

    def update_physics(
        self, pos, vel, frame_kind, frame_index, building_preview, pet, hand_uid, mouse_world, break_data
    ):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.frame_kind = frame_kind
        self.frame_index = frame_index
        self.building_preview = building_preview
        self.pet = Pet(pet[0], (pet[1], pet[2]), pet[3]) if pet else None
        self.hand = ItemOD.get_or(hand_uid, None)
        self.mouse_world = pygame.Vector2(mouse_world)
        frames = god.assets.player_texs[self.frame_kind]
        self.texture = frames[int(self.frame_index) % len(frames)]
        if break_data is None:
            self.break_data = None
        else:
            self.break_data = [
                shared.eval_delta(break_data[0]),
                break_data[1],
                break_data[2],
                break_data[3],
            ]

    def frame(self):
        self.pos += self.vel * god.dt


class Player(PlayerLike):
    def __init__(self):
        god.player = self
        self.pos = pygame.Vector2(0, constants.PLAYER_SPAWN_Y)
        self.vel = pygame.Vector2()
        self.frame_index = 0
        self.frame_kind = constants.PLAYER_IDLE
        self.frame_speed = constants.IDLE_FRAME_SPEED
        self.frames = god.assets.player_idle_texs
        self.texture: Texture = self.frames[0]
        self.last_frame = god.world.get_ticks()
        self.running = False
        self.jumping = False
        self.energy = constants.PLAYER_MAX_ENERGY
        self.health = constants.PLAYER_MAX_HEALTH
        self.raycast: shared.RaycastHit | None = None
        self.config_clipboard: shared.ConfigClipboard | None = None
        self.edit_trajectory_bot = None
        self.edit_trajectory_kind = "input"
        self.break_start_time = None
        self.damage_time = -float("inf")
        self.break_mult = 1
        self.building_preview: BuildingOD | None = None
        self.building_available = constants.BUILDING_STATUS_OBSTRUCTED
        self.craft_queue: list[shared.CraftQueueItem] = []
        self.inventory_slots = [
            shared.Slot(
                None, 0, constants.INVENTORY_FILTER_SENTINEL_SHORTCUT, i, "player"
            )
            for i in range(constants.INVENTORY_SLOT_COUNT)
        ]
        for slot in self.inventory_slots:
            slot.hitbox = pygame.Rect()
        self.hotbar: list[shared.Slot] = [
            shared.Slot(None, 0, None, 0)
        ] * constants.INVENTORY_HOTBAR_SIZE
        self.light = LightData(
            "player",
            constants.PLAYER_LIGHT_RADIUS,
            constants.PLAYER_LIGHT_INTENSITY,
            constants.PLAYER_LIGHT_COLOR,
        )
        self.pet: Pet | None = None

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

    def get_hand_info(self):
        hand_slot = self.inventory_slots[constants.INVENTORY_HAND_I]
        return None if hand_slot.empty else hand_slot.item, god.input.mouse_world


    def set_building_preview(self, preview: BuildingOD | None):
        if preview is None:
            self.building_preview = None
            god.world_rendering.auto_energy_debug = False
            god.world_rendering.auto_computer_debug = False
            god.world_rendering.auto_sanitizer_debug = False
        else:
            self.building_preview = preview
            self.building_available = constants.BUILDING_STATUS_OBSTRUCTED
            if (
                self.building_preview.need_energy
                or self.building_preview.energy_endpoint_type
                not in [constants.ENDPOINT_MACHINE, constants.ENDPOINT_RESEARCH]
            ):
                god.world_rendering.auto_energy_debug = True
            if (
                self.building_preview.energy_endpoint_type
                == constants.ENDPOINT_RESEARCH
            ):
                god.world_rendering.auto_computer_debug = True
            if self.building_preview == BuildingOD.objects.mold_sanitizer:
                god.world_rendering.auto_sanitizer_debug = True

    def set_edit_trajectory(self, bid):
        if bid is None:
            self.edit_trajectory_bot = None
            self.edit_trajectory_kind = "input"
        else:
            self.edit_trajectory_bot = bid

    def edit_trajectory_validate_hover(self):
        if (
            self.raycast is not None
            and self.building_preview is None
            and self.raycast.type == constants.RAYCAST_BUILDING
            and self.raycast.data[0] != self.edit_trajectory_bot
        ):
            available = constants.BUILDING_STATUS_OBSTRUCTED
            if self.raycast.object_data.static and (
                (
                    self.raycast.object_data.inventory_kind
                    == constants.INVENTORY_KIND_IN_OUT
                )
                or (
                    self.edit_trajectory_kind == constants.INVENTORY_KIND_INPUT
                    and self.raycast.object_data.inventory_kind
                    == constants.INVENTORY_KIND_OUTPUT
                )
                or (
                    self.edit_trajectory_kind == constants.INVENTORY_KIND_OUTPUT
                    and self.raycast.object_data.inventory_kind
                    == constants.INVENTORY_KIND_INPUT
                )
            ):
                available = constants.BUILDING_STATUS_AVAILABLE
            return available
        return None

    def count_item(self, item):
        count = 0
        for slot in self.inventory_slots:
            if not slot.empty and slot.item == item:
                count += slot.amount
        return count

    def update_inventory(self, data, hotbar):
        for i, (uid, amount, filter_) in enumerate(data):
            prev_amount = self.inventory_slots[i].amount
            self.inventory_slots[i].item = ItemOD.get(uid) if uid is not None else None
            self.inventory_slots[i].amount = amount
            self.inventory_slots[i].filter = filter_
            if (
                prev_amount != amount
                and self.inventory_slots[i]
                is god.ui.inventory.floating_slot.source_slot
            ):
                god.ui.inventory.floating_slot.amount += amount - prev_amount
                if god.ui.inventory.floating_slot.amount <= 0:
                    god.ui.inventory.floating_slot.source_slot = None
        self.hotbar = [
            shared.Slot(None, 0, constants.INVENTORY_FILTER_SENTINEL_SHORTCUT, i)
            if shortcut is None
            else shared.Slot(
                ItemOD.get(shortcut),
                self.count_item(ItemOD.get(shortcut)),
                constants.INVENTORY_FILTER_SENTINEL_SHORTCUT,
                i,
            )
            for i, shortcut in enumerate(hotbar)
        ]

    def update_health(self, health: float):
        prev_health = self.health
        self.health = health
        if prev_health - self.health >= constants.DAMAGE_OVERLAY_SHOW_IF_DAMAGE_ATLEAST:
            self.damage_time = god.world.get_ticks()

    def update_physics(self, pos, vel, energy, raycast, craft_queue, pet):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.energy = energy
        self.raycast = (
            shared.RaycastHit.from_client_data(raycast) if raycast is not None else None
        )
        self.craft_queue = [
            shared.CraftQueueItem.from_client_data(data) for data in craft_queue
        ]
        self.pet = Pet(pet[0], (pet[1], pet[2]), pet[3]) if pet else None

    def frame(self):
        self.pos += self.vel * god.dt

        cur_frame = self.frame_index
        self.jumping = abs(self.vel.y) > constants.ZERO

        if not self.jumping:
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

            if god.world.get_ticks() - self.last_frame >= self.frame_speed * 1000:
                self.last_frame = god.world.get_ticks()
                self.frame_index += 1
                if self.frame_index >= len(self.frames):
                    self.frame_index = 0
                self.texture = self.frames[self.frame_index]
                self.frame_kind = frame_kind
        else:
            if not self.running:
                self.texture = god.assets.player_idle_texs[-1]
                self.frame_kind = constants.PLAYER_IDLE
            else:
                self.texture = god.assets.player_run_texs[0]
                self.frame_kind = constants.PLAYER_RUN

        #self.frame_kind = constants.PLAYER_RUN if self.running else constants.PLAYER_IDLE

        if cur_frame != self.frame_index:
            god.client.mail(
                constants.MAIL_ANIMATION_UPDATE,
                frame_kind=self.frame_kind,
                frame_index=self.frame_index,
            )
        if self.building_preview is not None:
            god.client.mail(
                constants.MAIL_BUILDING_AVAILABLE,
                building_uid=self.building_preview.uid,
                pos=tuple(god.input.mouse_world),
            )
            if self.count_item(self.building_preview.item) < 1:
                self.set_building_preview(None)
        if self.edit_trajectory_bot is not None:
            if self.edit_trajectory_bot not in god.world.moving_buildings_data:
                self.set_edit_trajectory(None)
