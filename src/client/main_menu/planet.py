import os
import json

import pygame

from src import shared
from src import constants
from src.client import god


class SavedPlanet:
    def __init__(self, world_id: str):
        self.world_id = world_id

    def generate_new(self):
        self.name = "New World"
        self.planet_icon_id = 0
        self.seeds = {}
        for seed_name in constants.SEED_NAMES_1D:
            self.seeds[seed_name] = shared.get_random_seed()
        for seed_name in constants.SEED_NAMES_2D:
            self.seeds[seed_name] = shared.get_random_2d_seed()
        return self

    def load_from_disk(self):
        root = constants.DATA_ROOT / f"worlds/{self.world_id}"
        with open(root / "metadata.json", "r") as metadata_file:
            metadata = json.load(metadata_file)
            self.name = metadata["name"]
            self.planet_icon_id = metadata["planet_icon_id"]
            self.seeds = metadata["seeds"]
        return self

    def save_to_disk(self):
        root = constants.DATA_ROOT / f"worlds/{self.world_id}"
        if not os.path.exists(root):
            os.mkdir(root)
        metadata = {
            "world_id": self.world_id,
            "name": self.name,
            "planet_icon_id": self.planet_icon_id,
            "seeds": self.seeds,
        }
        with open(root / "metadata.json", "w") as metadata_file:
            json.dump(metadata, metadata_file)
