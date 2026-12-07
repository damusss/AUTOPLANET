import sys
import argparse

import pygame

from src.server.server import Server


def parse_PID(value: str) -> int | None:
    if value == "null":
        return None
    try:
        return int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"must be an integer or 'null', got '{value}'")


class Main:
    def __init__(self):
        parser = argparse.ArgumentParser(description="AUTOPLANET server")

        parser.add_argument(
            "-client_PID",
            type=parse_PID,
            required=True,
            help="Host client PID or 'null'",
        )
        parser.add_argument(
            "-world_id", type=str, required=True, help="Target world identifier"
        )

        args = parser.parse_args()

        if not sys.stdin.isatty():
            raw_key = sys.stdin.readline().strip()
            owner_secret_key = None if (not raw_key or raw_key == "null") else raw_key
        else:
            owner_secret_key = None

        pygame.init()
        self.server = Server(
            args.client_PID, args.world_id, owner_secret_key
        )

    def run(self):
        self.server.run()


if __name__ == "__main__":
    main = Main()
    main.run()
