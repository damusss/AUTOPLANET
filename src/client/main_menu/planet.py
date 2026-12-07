import os
import json
import datetime
import random

import pygame

from src import shared
from src import constants
from src.client import god


class SavedPlanet:
    def __init__(self, world_id: str):
        self.world_id = world_id

    def generate_new(self, planet_icon_id: int, name: str, seed: int | None):
        self.name = name
        if planet_icon_id == -1:
            if god.main_menu.unused_planet_icon_ids:
                self.planet_icon_id = random.choice(
                    list(god.main_menu.unused_planet_icon_ids)
                )
            else:
                self.planet_icon_id = random.randint(
                    0, len(god.assets.main_menu_planet_icons) - 1
                )
        else:
            self.planet_icon_id = planet_icon_id
        self.create_date = datetime.datetime.now()
        self.last_play_date = None
        self.play_time = 0
        if seed is None:
            self.master_seed = shared.get_random_master_seed()
        else:
            self.master_seed = seed
        return self

    def load_from_disk(self):
        root = constants.DATA_ROOT / f"worlds/{self.world_id}"
        with open(root / "metadata.json", "r") as metadata_file:
            metadata = json.load(metadata_file)
            self.name = metadata["name"]
            self.planet_icon_id = metadata["planet_icon_id"]
            self.play_time = metadata["play_time"]
            self.master_seed = metadata["master_seed"]
            self.create_date = datetime.datetime.fromisoformat(metadata["create_date"])
            last_play_date = metadata["last_play_date"]
            self.last_play_date = (
                None
                if last_play_date is None
                else datetime.datetime.fromisoformat(last_play_date)
            )
        return self

    def save_to_disk(self):
        root = constants.DATA_ROOT / f"worlds/{self.world_id}"
        if not os.path.exists(root):
            os.mkdir(root)
        metadata = {
            "world_id": self.world_id,
            "name": self.name,
            "planet_icon_id": self.planet_icon_id,
            "create_date": self.create_date.isoformat(),
            "last_play_date": self.last_play_date.isoformat()
            if self.last_play_date is not None
            else None,
            "play_time": self.play_time,
            "master_seed": self.master_seed,
        }
        with open(root / "metadata.json", "w") as metadata_file:
            json.dump(metadata, metadata_file)
