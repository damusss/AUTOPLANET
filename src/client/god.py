import typing

if typing.TYPE_CHECKING:
    from src.client.client import Client
    from src.client.input import Input
    from src.client.camera import Camera
    from src.client.assets import Assets, FontHandler
    from src.client.windowing import Windowing

    from src.client.world.world import WorldState
    from src.client.world.player import Player
    from src.client.world.input import WorldInput
    from src.client.world.rendering import WorldRendering
    from src.client.world.ui.screen_ui import ScreenUI

    from src.client.main_menu.main_menu import MainMenuState
    from src.client.main_menu.input import MainMenuInput
    from src.client.main_menu.scene import MainMenuScene
    from src.client.main_menu.ui import MainMenuUI

dt: float = 0
unit_px: float = 0

client: Client = None
input: Input = None
camera: Camera = None
assets: Assets = None
font: FontHandler = None
windowing: Windowing = None

world: WorldState = None
player: Player = None
world_input: WorldInput = None
world_rendering: WorldRendering = None
ui: ScreenUI = None

main_menu: MainMenuState = None
main_menu_input: MainMenuInput = None
main_menu_scene: MainMenuScene = None
main_menu_ui: MainMenuUI = None
