import noise
import hashlib

from src import constants
from src.server import god
from src.object_data import TileOD, VegetationOD


def derive_uint64(master_seed: int, *keys) -> int:
    h = hashlib.blake2b(digest_size=8)
    h.update(master_seed.to_bytes(8, "little", signed=False))
    for k in keys:
        h.update(str(k).encode("utf-8"))
        h.update(b"\x00")
    return int.from_bytes(h.digest(), "little")


def derive_offset(master_seed: int, feature: str, octave: int, axis: str) -> float:
    val = derive_uint64(master_seed, feature, octave, axis)
    return (val / (1 << constants.SEED_BITS)) * 256.0


class NoiseSettings:
    def __init__(
        self,
        master_seed,
        name,
        start_frequency,
        frequency_multiplier,
        persistence,
        octaves,
        stretch=(1, 1),
    ):
        self.start_frequency = start_frequency
        self.frequency_multiplier = frequency_multiplier
        self.persistence = persistence
        self.octaves = octaves
        self.stretch = stretch

        self.octave_offsets = [
            (
                derive_offset(master_seed, name, o, "x"),
                derive_offset(master_seed, name, o, "y"),
            )
            for o in range(octaves)
        ]

    def get_value(self, x, y):
        amplitude = 1.0
        frequency = self.start_frequency
        noise_sum = 0.0
        amplitude_sum = 0.0
        for ox, oy in self.octave_offsets:
            nx = (x * (frequency / self.stretch[0]) + ox) % 256.0
            ny = (y * (frequency / self.stretch[1]) + oy) % 256.0
            raw_noise = noise.pnoise2(nx, ny, octaves=1)
            noise_val = (raw_noise + 1) / 2
            noise_sum += noise_val * amplitude
            amplitude_sum += amplitude
            amplitude *= self.persistence
            frequency *= self.frequency_multiplier
        return noise_sum / amplitude_sum


class DistributionSettings:
    def __init__(self, master_seed, name, noise_settings, value_is_block, min_height=0):
        self.master_seed = master_seed
        self.name = name
        self.noise: NoiseSettings = NoiseSettings(master_seed, name, *noise_settings)
        self.value_is_block = value_is_block
        self.min_height = min_height

    def get_value(self, wx, wy):
        return (
            self.noise.get_value(
                wx,
                -wy,
            )
            if wy >= self.min_height
            else 1
        )

    def is_here_block(self, wx, wy):
        return self.get_value(wx, wy) <= self.value_is_block


ISLANDS_LAYER_HEIGHT = 80
ISLANDS_PAUSE_HEIGHT = 11
SURFACE_LAYER_HEIGHT = 6
SURFACE_HEIGHT_MULT = 30

UNDERGROUND_HEIGHT = 120
MOLD_LAYER_HEIGHT = 10
DEEP_UNDERGROUND_HEIGHT = 100


class Terrain:
    def __init__(self, master_seed: int):
        self.master_seed = master_seed

        self.surface_noise = NoiseSettings(master_seed, "surface", 0.04, 1.2, 0.2, 5)

        self.core_caves = DistributionSettings(
            master_seed, "core_caves", (0.04, 1.2, 0.5, 5), 0.45
        )
        self.iron_ore = DistributionSettings(
            master_seed, "iron_ore", (0.02, 1.2, 0.5, 5), 0.38, 5
        )
        self.copper_ore = DistributionSettings(
            master_seed, "copper_ore", (0.03, 1.2, 0.5, 5), 0.35, 20
        )
        self.mold = DistributionSettings(
            master_seed, "mold", (0.047, 2.0, 0.4, 3), 0.36, 15
        )
        self.ammonia_deposit = DistributionSettings(
            master_seed, "ammonia_deposit", (0.06, 1.5, 0.5, 4, (1, 4.0)), 0.35, 25
        )
        self.underground_ores = [self.iron_ore, self.ammonia_deposit, self.copper_ore]

        islands_noise = (0.048, 2.0, 0.12, 2)
        self.islands_a = DistributionSettings(
            master_seed, "islands_a", islands_noise, 0.80
        )
        self.islands_b = DistributionSettings(
            master_seed, "islands_b", islands_noise, 0.80
        )

        self.oxygen_plant = DistributionSettings(
            master_seed, "oxygen_plant", (0.38, 1, 1, 1), 0.33
        )
        self.light_tree = DistributionSettings(
            master_seed, "light_tree", (0.53, 1, 1, 1), 0.24
        )
        self.nylium_grass = DistributionSettings(
            master_seed, "nylium_grass", (0.15, 2, 0.5, 2), 0.55
        )
        self.flowers = DistributionSettings(
            master_seed, "flowers", (0.25, 2, 0.5, 2), 0.38
        )
        self.cactus = DistributionSettings(
            master_seed, "cactus", (0.15, 2, 0.5, 2), 0.47
        )
        self.cave_bulb = DistributionSettings(
            master_seed, "cave_bulb", (0.12, 2, 0.4, 2), 0.32
        )
        self.cave_bloom = DistributionSettings(
            master_seed, "cave_bloom", (0.12, 2, 0.5, 2), 0.28
        )

    def get_surface_height(self, wx):
        return -int(self.surface_noise.get_value(wx, 0) * SURFACE_HEIGHT_MULT)

    def island_is_block(self, rel_y, wx):
        if rel_y <= ISLANDS_PAUSE_HEIGHT:
            return False
        val_a = self.islands_a.get_value(wx, rel_y)
        val_b = self.islands_b.get_value(wx, rel_y)
        combined_noise = val_a + val_b
        return combined_noise <= self.islands_a.value_is_block

    def islands_biome_handler(self, rel_y, wx, abs_y):
        abs_rel_y = abs(rel_y)
        if abs_rel_y <= ISLANDS_PAUSE_HEIGHT:
            return None, None

        if self.island_is_block(abs_rel_y, wx):
            is_block_top = self.island_is_block(abs_rel_y + 1, wx)
            is_block_bottom = self.island_is_block(abs_rel_y - 1, wx)
            is_block_left = self.island_is_block(abs_rel_y, wx - 1)
            is_block_right = self.island_is_block(abs_rel_y, wx + 1)

            if not is_block_top and not is_block_bottom:
                return None, None
            if not is_block_left and not is_block_right:
                return None, None

            tile_type = TileOD.objects.nylium
            plant_data = None

            if not is_block_top or abs_rel_y + 1 > ISLANDS_LAYER_HEIGHT:
                tile_type = TileOD.objects.nylium_surface
                if self.oxygen_plant.is_here_block(wx, abs_rel_y):
                    plant_data = [wx, abs_y - 1, VegetationOD.objects.oxygen_plant]
                elif self.cactus.is_here_block(wx, abs_rel_y):
                    plant_data = [wx, abs_y - 1, VegetationOD.objects.cactus]

            return [tile_type.uid, 1, 0], plant_data
        return None, None

    def nylium_biome_handler(self, rel_y, wx, abs_y):
        tile_type = TileOD.objects.nylium
        plant_data = None
        if rel_y == 0:
            tile_type = TileOD.objects.nylium_surface
            if self.light_tree.is_here_block(wx, rel_y):
                plant_data = [wx, abs_y - 1, VegetationOD.objects.light_tree]
            elif self.flowers.is_here_block(wx, rel_y):
                plant_data = [wx, abs_y - 1, VegetationOD.objects.flowers]
            elif self.nylium_grass.is_here_block(wx, rel_y):
                plant_data = [wx, abs_y - 1, VegetationOD.objects.nylium_grass]
        return [tile_type.uid, 1, 0], plant_data

    def underground_biome_handler(self, rel_y, wx, abs_y):
        solid = 1
        ore_amount = 1000
        tile_type = TileOD.objects.core
        plant_data = None
        if self.core_caves.is_here_block(wx, rel_y):
            solid = 0
        for ore in self.underground_ores:
            if ore.is_here_block(wx, rel_y):
                tile_type = TileOD.get(ore.name)
        if solid == 0 and tile_type == TileOD.objects.core:
            if self.cave_bloom.is_here_block(wx, rel_y):
                plant_data = [wx, abs_y, VegetationOD.objects.cave_bloom]
            elif self.cave_bulb.is_here_block(wx, rel_y):
                plant_data = [wx, abs_y, VegetationOD.objects.cave_bulb]
        if solid == 1 and self.mold.is_here_block(wx, rel_y):
            tile_type = TileOD.objects.mold_patch
        if wx == 0:  # TEMP
            solid = 0
        return [tile_type.uid, solid, ore_amount], plant_data

    def mold_layer_biome_handler(self, _rel_y, _wx, _abs_y):
        return [TileOD.objects.mold_patch.uid, 1, 0], None

    def deep_underground_biome_handler(self, _rel_y, _wx, _abs_y):
        return [TileOD.objects.iron_ore.uid, 1, 1000], None

    def last_biome_handler(self, _rel_y, _wx, _abs_y):
        return [TileOD.objects.diamond_ore.uid, 1, 1000], None

    def get_biome_handler(self, wy, surface_height):
        rel_y = wy - surface_height
        if rel_y < 0:
            if abs(rel_y) > ISLANDS_LAYER_HEIGHT:
                return None, 0
            return self.islands_biome_handler, rel_y
        for height, func in [
            (SURFACE_LAYER_HEIGHT, self.nylium_biome_handler),
            (UNDERGROUND_HEIGHT, self.underground_biome_handler),
            (MOLD_LAYER_HEIGHT, self.mold_layer_biome_handler),
            (DEEP_UNDERGROUND_HEIGHT, self.deep_underground_biome_handler),
        ]:
            if rel_y < height:
                return func, rel_y
            rel_y -= height
        return self.last_biome_handler, rel_y
