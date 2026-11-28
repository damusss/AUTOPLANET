import os

import pygame

from src import constants
from src.client.client import Client


class Main:
    def __init__(self):
        pygame.init()

        constants.DATA_ROOT.mkdir(exist_ok=True)
        for part in ("worlds",):
            path = constants.DATA_ROOT / part
            path.mkdir(exist_ok=True)

        self.client = Client()

    def run(self):
        while not self.client.abort:
            self.client.frame()


if __name__ == "__main__":
    main = Main()
    main.run()
