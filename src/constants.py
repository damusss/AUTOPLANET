import pygame
import string
import typing
import pathlib

# connection
MULTIPLAYER = False
OFFLINE_LOCALHOST = "offline_localhost"
ONLINE_LOCALHOST = "online_localhost"

CONNECT_MODE = OFFLINE_LOCALHOST

if CONNECT_MODE == OFFLINE_LOCALHOST:
    SERVER_SOCKET_ADDR = "localhost"
    CLIENT_SOCKET_ADDR = SERVER_SOCKET_ADDR
    SERVER_SOCKET_PORT = 5555
    CLIENT_SOCKET_PORT = SERVER_SOCKET_PORT
elif CONNECT_MODE == ONLINE_LOCALHOST:
    SERVER_SOCKET_ADDR = "localhost"
    SERVER_SOCKET_PORT = 5555
    CLIENT_SOCKET_ADDR = None  # "2.tcp.eu.ngrok.io"
    CLIENT_SOCKET_PORT = None  # 17812

SOCKET_RECV = 4096

HEARTBEAT_TIMEOUT = 10
HEARTBEAT = 1
CLIENT_PID_COOLDOWN = 3 * 1000
CLIENT_TIMEOUT = 10

CLIENT_NAME_MAX_LENGTH = 100

CLIENT_MAX_LINE_BYTES = 4096
CLIENT_MAX_MESSAGES_PER_FRAME = 32
CLIENT_MAX_BUFFER_BYTES = CLIENT_MAX_LINE_BYTES * 8

AUTH_NONCE_BYTELEN = 32
AUTH_NONCE_STRLEN = 64

# filesystem
DATA_ROOT = pathlib.Path("data/").absolute()

# main menu
MAIN_MENU_TITLE = "title"
MAIN_MENU_PLAY = "play"
MAIN_MENU_LOCALHOST_CHECK_COOLDOWN = 3 * 1000

MAIN_MENU_GEAR_SIZE_MULT = 1
MAIN_MENU_GEAR_ROTATE_SPEED = 12
MAIN_MENU_GEAR_SHADOW_OFFSET_MULT = 0.02

MAIN_MENU_TITLE_HEIGHT = 6
MAIN_MENU_TITLE_TOP_Y = 0
MAIN_MENU_TITLE_WORD_SPACING = 2
MAIN_MENU_TITLE_PLANET_HEIGHT_MULT = 0.85
MAIN_MENU_TITLE_HITBOX_MOVE_MULT = 0.1765

MAIN_MENU_SCENE_HEIGHT = 100
MAIN_MENU_FLY_LIMIT = -MAIN_MENU_SCENE_HEIGHT / 4

MAIN_MENU_BLACK_HOLE_HORIZON_MULT = 40 / 160
MAIN_MENU_QUIT_SIZE = 8
MAIN_MENU_QUIT_TITLE_OFFSET = (-3, 3.5)
MAIN_MENU_QUIT_TEXT_HEIGHT_MULT = 1.2

MAIN_MENU_ANIM_ZOOM_TIME = 1.5 * 1000
MAIN_MENU_ANIM_TARGET_ZOOM = 100
MAIN_MENU_ANIM_ROTATE_SPEED = 500
MAIN_MENU_ANIM_COOLDOWN = 2 * 1000

MAIN_MENU_GALAXY_TEXT_SHADOW_MULT = 1.5
MAIN_MENU_GALAXY_DUST_WIDTH_MULT = 1
MAIN_MENU_GALAXY_DUST_HEIGHT_MULT = 0.5
MAIN_MENU_GALAXY_DUST_ANGLE = -35.3
MAIN_MENU_GREEN_GALAXY_DUST_COLOR = "#9EE064"
MAIN_MENU_BLUE_GALAXY_DUST_COLOR = "#52B2FB"

MAIN_MENU_PLAY_SIZE = 15
MAIN_MENU_PLAY_TITLE_OFFSET = (0, 11)
MAIN_MENU_PLAY_TEXT_HEIGHT_MULT = 0.2

MAIN_MENU_BACK_SIZE = 15
MAIN_MENU_BACK_TEXT_HEIGHT_MULT = 0.18

MAIN_MENU_LOCALHOST_PLANET_SIZE = 16
MAIN_MENU_LOCALHOST_PLANET_OFFSET = (0, 0)
MAIN_MENU_LOCALHOST_TEXT_HEIGHT_MULT = 0.09
MAIN_MENU_LOCALHOST_PLANET_DUST_COLOR = "#f65423"

MAIN_MENU_PLANETS_FLOOR_Y = -2.5
MAIN_MENU_PLANET_SIZE = 6
MAIN_MENU_PLANET_Y_OFFSET = 0
MAIN_MENU_PLANET_X_OFFSET = 1
MAIN_MENU_PLANET_SPACING = 1.5
MAIN_MENU_PLANET_NAME_HEIGHT_MULT = 0.2

MAIN_MENU_NEW_GEAR_SIZE = 6
MAIN_MENU_NEW_TEXT_HEIGHT_MULT = 0.4
MAIN_MENU_NEW_OFFSET = 0

MAIN_MENU_NEW_PLANET_PANEL_WIDTH_MULT = 0.35
MAIN_MENU_PLANET_PANEL_WIDTH_MULT = 0.29

MAIN_MENU_NEW_PLANET_TEXT_HEIGHT_MULT = 0.05
MAIN_MENU_PLANET_TEXT_HEIGHT_MULT = 0.057

MAIN_MENU_NEW_PLANET_ENTRY_LINE_HEIGHT_MULT = 0.07
MAIN_MENU_PLANET_ENTRY_LINE_HEIGHT_MULT = 0.085

MAIN_MENU_PLANET_CORNER_SIZE_MULT = 0.02
MAIN_MENU_PLANET_SPACING_MULT = 0.02
MAIN_MENU_PLANET_ICON_ROW_COUNT = 7

MAIN_MENU_NEW_WORLD_NAME = "New World"
MAIN_MENU_WORLD_NAME_CHARACTER_LIMIT = 30
MAIN_MENU_ENTRY_LINE_TEXT_HEIGHT_MULT = 0.7

# camera
UNIT_DIV = 30
ZOOM_CLAMP = (0.4, 4)
CAMERA_LIMIT_DIV = 3

WORLD_START_ZOOM = 1
RESEARCH_ZOOM_CLAMP = (0.5, 2)

MAIN_MENU_START_ZOOM = 0.7
MAIN_MENU_CAMERA_POS = (0, -7)

# physics
CLIENT_WORLD_FPS = 244
CLIENT_MAIN_MENU_FPS = 120
SERVER_FPS = 144

GRAVITY = 9.81 * 5
ZERO = 1e-6
DIGIT_PRECISION = 5

# player
PLAYER_SIZE = 1
PLAYER_SPAWN_Y = -25
PLAYER_REACH_RADIUS = 10
PLAYER_BUILD_RADIUS = 18
PLAYER_INTERACT_RADIUS = 20

PLAYER_LIGHT_RADIUS = 14
PLAYER_LIGHT_INTENSITY = 200
PLAYER_LIGHT_COLOR = (255, 255, 255)

PLAYER_HITBOX = 0.75, 0.9
PLAYER_HITBOX_OFFSET = 0, 0.05

PLAYER_LERP_SPEED = 10
PLAYER_BREAK_SPEED = 1
PLAYER_SPEED = 10
PLAYER_JUMP_SPEED = 120
PLAYER_MAX_VEL = -16
PLAYER_TERMINAL_VEL = 40

MAIN_MENU_PLAYER_SPEED = 15
MAIN_MENU_PLAYER_JUMP_SPEED = 140

PLAYER_MAX_ENERGY = 100
PLAYER_ENERGY_DEPLEAT_SPEED = 65
PLAYER_ENERGY_REGEN_SPEED = 300

PLAYER_MAX_HEALTH = 100
PLAYER_HEALTH_REGEN_COOLDOWN = 2000
PLAYER_HEALTH_REGEN_AMOUNT = 2

MOLD_BREAK_DAMAGE_COOLDOWN = 500
MOLD_BREAK_DAMAGE = 10
SAFE_FALL_VEL = 25
FALL_DAMAGE = 10
FALL_DAMAGE_PER_TILE = 1

PLAYER_IDLE = "idle"
PLAYER_RUN = "run"

IDLE_FRAME_SPEED = 0.35
RUN_FRAME_SPEED = 0.1

PLAYER_FRAME_SPEED = {
    "idle": IDLE_FRAME_SPEED,
    "run": RUN_FRAME_SPEED,
}

PLAYER_HAND_OFFSET = {
    PLAYER_IDLE: (4.5 / 16, 4.5 / 16),
    PLAYER_RUN: (0.5 / 16, 4.5 / 16),
}
PLAYER_HAND_OFFSET_LEFT = {
    PLAYER_IDLE: (-4.5 / 16, 4.5 / 16),
    PLAYER_RUN: (-0.5 / 16, 4.5 / 16),
}
PLAYER_HAND_SIZE = (0.4, 0.4)

REITERATE_BREAK_TIME_MULT = 0.5

TIER_PLAYER = 0
TIER_ELEVATED_PLAYER = 1
TIER_MODERATOR = 2
TIER_ADMINISTRATOR = 3
TIER_COOWNER = 4
TIER_OWNER = 5

COMMAND_ARG_TO_TIER = {
    "player": TIER_PLAYER,
    "elevated": TIER_ELEVATED_PLAYER,
    "elevated-player": TIER_ELEVATED_PLAYER,
    "elevated_player": TIER_ELEVATED_PLAYER,
    "mod": TIER_MODERATOR,
    "moderator": TIER_MODERATOR,
    "admin": TIER_ADMINISTRATOR,
    "administrator": TIER_ADMINISTRATOR,
    "coowner": TIER_COOWNER,
    "co-owner": TIER_COOWNER,
    "co_owner": TIER_COOWNER,
    "owner": TIER_OWNER,
}

COMMAND_TBD = "tbd"
COMMAND_PUBLIC = "public"
COMMAND_NON_INTRUSIVE = "non_intrusive"
COMMAND_WORLD = "world"
COMMAND_COOPERATIVE = "cooperative"
COMMAND_INTRUSIVE = "intrusive"
COMMAND_GOVERNANCE = "governance"

COMMAND_NONE = "none"
COMMAND_ALL = "all"
COMMAND_LOWER = "lower"

COMMAND_PERMISSIONS = {
    TIER_PLAYER: {
        COMMAND_NON_INTRUSIVE: False,
        COMMAND_WORLD: False,
        COMMAND_COOPERATIVE: COMMAND_NONE,
        COMMAND_INTRUSIVE: COMMAND_NONE,
        COMMAND_GOVERNANCE: COMMAND_NONE,
    },
    TIER_ELEVATED_PLAYER: {
        COMMAND_NON_INTRUSIVE: True,
        COMMAND_WORLD: False,
        COMMAND_COOPERATIVE: COMMAND_NONE,
        COMMAND_INTRUSIVE: COMMAND_NONE,
        COMMAND_GOVERNANCE: COMMAND_NONE,
    },
    TIER_MODERATOR: {
        COMMAND_NON_INTRUSIVE: True,
        COMMAND_WORLD: False,
        COMMAND_COOPERATIVE: COMMAND_ALL,
        COMMAND_INTRUSIVE: COMMAND_LOWER,
        COMMAND_GOVERNANCE: COMMAND_LOWER,
    },
    TIER_ADMINISTRATOR: {
        COMMAND_NON_INTRUSIVE: True,
        COMMAND_WORLD: True,
        COMMAND_COOPERATIVE: COMMAND_ALL,
        COMMAND_INTRUSIVE: COMMAND_LOWER,
        COMMAND_GOVERNANCE: COMMAND_LOWER,
    },
    TIER_COOWNER: {
        COMMAND_NON_INTRUSIVE: True,
        COMMAND_WORLD: True,
        COMMAND_COOPERATIVE: COMMAND_ALL,
        COMMAND_INTRUSIVE: COMMAND_ALL,
        COMMAND_GOVERNANCE: COMMAND_LOWER,
    },
    TIER_OWNER: {
        COMMAND_NON_INTRUSIVE: True,
        COMMAND_WORLD: True,
        COMMAND_COOPERATIVE: COMMAND_ALL,
        COMMAND_INTRUSIVE: COMMAND_ALL,
        COMMAND_GOVERNANCE: COMMAND_LOWER,
    },
}

SELF_TAG = "self"
OTHER_TAG = "other"

# pet
PET_SIZE = 0.45
PET_FOLLOW_OFFSET = (1, -1)
PET_SPEED = 5
PET_RUSH_SPEED = 8
PET_ANIM_TIME_MULT = 1 / 150

LAMP_PET_RADIUS_MULT = 1.7
COLLECTOR_PET_RADIUS = 6
COLLECTOR_PET_REACH_SPEED = 6

# inventory
INVENTORY_COLS = 8
INVENTORY_ROWS = 5
INVENTORY_HOTBAR_SIZE = 8
INVENTORY_SLOT_COUNT = INVENTORY_COLS * INVENTORY_ROWS + 2
INVENTORY_HAND_I: int = INVENTORY_COLS * INVENTORY_ROWS
INVENTORY_PET_I: int = INVENTORY_HAND_I + 1

INVENTORY_ACTION_SWAP = "swap"
INVENTORY_ACTION_MOVE = "move"
INVENTORY_ACTION_DROP = "drop"
INVENTORY_ACTION_CONCENTRATE = "concentrate"

INVENTORY_FILTER_WHITELIST = "whitelist"
INVENTORY_FILTER_CATEGORY = "category"
INVENTORY_FILTER_READONLY = "readonly"
INVENTORY_FILTER_SENTINEL_SHORTCUT = "shortcut"

ITEM_CATEGORY_NAMES = {
    "tools": "Tools",
    "bot_upgrades": "Bot Upgrades",
    "equipment": "Equipment",
    "pets": "Pets",
    "smeltables": "Smeltables",
    "smelter_smeltables": "Smelter-only Smeltables",
    "research_chips": "Research Chips #2, #3, #4",
}

CRAFT_READY = "ready"
CRAFT_READY_SUBSTEP = "ready_substep"
CRAFT_NOT_READY = "not_ready"
CRAFT_UNAVAILABLE = "unavailable"

CRAFT_STATUS_MISSING_REQUIREMENTS = "missing_requirements"
CRAFT_STATUS_NOT_CRAFTABLE = "not_craftable"
CRAFT_STATUS_NO_HANDS = "no_hands"

DEFAULT_STACK_SIZE = 200
BUILDING_DEFAULT_STACK_SIZE = 50
PLATFORM_DEFAULT_STACK_SIZE = 120

INVENTORY_KIND_INPUT = "input"
INVENTORY_KIND_OUTPUT = "output"
INVENTORY_KIND_IN_OUT = "in_out"

DROP_SIZE = 0.35
DROP_IMAGE_SIZE = 0.4
DROP_ANIM_H = 0.05
DROP_ANIM_TIME_MULT = 1 / 150

CREATE_HANDS = "hands"

CRAFTER_INVENTORY_SIZE = 6
CRAFTER_NOZZLE_LERP_SPEED = 30

# chunk
SEED_BITS = 64
UINT64_MAX = (1 << SEED_BITS) - 1
SEED_MAX_CHARACTERS = 20

CHUNK_SIZE = 12
RENDER_DISTANCE = (10, 8)
AMBIENT_COLOR = (20, 20, 20, 255)

TILE_NOT_SOLID_COLOR_MULT = (80, 80, 80)

RAYCAST_EMPTY = "empty"
RAYCAST_DROP = "drop"
RAYCAST_TILE = "tile"
RAYCAST_BUILDING = "building"
RAYCAST_VEGETATION = "vegetation"
RAYCAST_PLAYER = "player"
RAYCAST_PET = "pet"
RAYCAST_UI_ITEM = "item"
RAYCAST_UI_SLOT_FILTER = "slot_filter"

RAYCASTFLAG_DEFAULT = "default"
RAYCASTFLAG_COLLIDER = "collider"
RAYCASTFLAG_VEGETATION = "vegetation"
RAYCASTFLAG_INFO = "info"
RAYCASTFLAG_ALL = "all"
RAYCASTFLAG_ALL_INFO = "all_info"

BUILDING_ID_LEN = 10
BUILDING_ID_ALPHABET = string.ascii_letters + string.digits + string.punctuation

WORLD_ID_LEN = 16
WORLD_ID_ALPHABET = list(
    set(string.ascii_lowercase + string.digits + string.punctuation) - set('<>:"/\\|?*')
)

BUILDING_MAX_SIZE = 3

BOT_SPEED_PS = 3.5
BOT_TRAJECTORY_MAX_SIZE = 30
TRAJECTORY_STEP_SIZE = 1
BOT_ANIM_H = 0.3
BOT_ANIM_TIME_MULT = 1 / 150

DEFAULT_BUILDING_BREAK_TIME_S = 3
DEFAULT_PLATFORM_BREAK_TIME_S = 0.5

BUILDING_STATUS_WRONG_ALTITUDE = "wa"
BUILDING_STATUS_MISSING_FLOOR = "mf"
BUILDING_STATUS_WRONG_FLOOR = "wf"
BUILDING_STATUS_WRONG_AND_MISSING_FLOOR = "wmf"
BUILDING_STATUS_COULD_BE_MISSING_FLOOR_OR_TILE = "cmft"
BUILDING_STATUS_MISSING_FLOOR_AND_TILE = "mft"
BUILDING_STATUS_OBSTRUCTED = "o"
BUILDING_STATUS_PLAYER_IN_THE_WAY = "pitw"
BUILDING_STATUS_TOO_FAR = "tf"
BUILDING_STATUS_MISSING_VEGETATION = "mv"
BUILDING_STATUS_AVAILABLE = "a"

TILE_PLACED = "p"
TILE_BACKGROUND_FLIP = "b"
TILE_PLACED_BACKGROUND_FLIP = "pb"

VEGETATION_MAX_SIZE = 4

ENDPOINT_MACHINE = "machine"
ENDPOINT_RESEARCH = "research"

COMPUTER_SQUARE_RADIUS = 4

# mold
POTENTIAL_ENERGY_BUILDING_SPREAD_RADIUS = 10
SANITIZER_SQUARE_RADIUS = 7
MOLD_SANITIZER_CONSUME_TIME = 60 * 1
MOLD_INFECTION_BASE_TIME = 60 * 10
MOLD_INFECTION_MINUMUM_TIME = 10
BUILDING_POTENTIAL_ENERGY_LEVEL = 100
MOLD_BREAKER_CONSUME_AMOUNT = 1  # 20

MOLDY = 1
MOLD_FREE = 0
MOLD_SPRAY_CONSUME_AMOUNT = 1

MOLD_I = 3
POTENTIAL_I = 0
POTENTIAL_COUNT_I = 1
MOLDY_I = 2
SANITIZERS_I = 3

MOLD_SPREAD_DIRECTIONS = [
    (-1, -1),
    (1, 1),
    (-1, 1),
    (1, -1),
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1),
]

# chat
KEY_REPEAT = (200, 50)
CURSOR_BLINK_COOLDOWN = 400

CHAT_MAX_LENGTH = 12000
CHAT_OVERFLOW_REMOVE_AMOUNT = 2000
CHAT_MESSAGE_MAX_LENGTH = 1000
CHAT_VISIBLE_MESSAGE_COUNT = 12
CHAT_VISIBLE_RECENT_MESSAGE_COUNT = 5

CHAT_MESSAGE_USER = "user"
CHAT_MESSAGE_ERROR = "error"
CHAT_MESSAGE_ANNOUNCEMENT = "announcement"
CHAT_MESSAGE_LOG = "log"

CHAT_RECENT_COOLDOWN = 6000
CHAT_RECENT_FADE_COOLDOWN = 1000
CHAT_RECENT_OPAQUE_COOLDOWN = CHAT_RECENT_COOLDOWN - CHAT_RECENT_FADE_COOLDOWN

CHAT_EASTER_EGG_TRIGGER = 'print("Hello, World!")'
CHAT_EASTER_EGG_RESPONSE = "Hello, World!"

CHAT_PRIVATE_PREFIX = "(private) "

# ui generic
DOUBLE_CLICK_TIME = 0.3

FONT_MIN_SIZE = 9 + 7

UI_RAYCAST_EMPTY = object()

CURSOR_IDLE_WORLD = pygame.SYSTEM_CURSOR_CROSSHAIR
CURSOR_IDLE_UI = pygame.SYSTEM_CURSOR_ARROW
CURSOR_HOVER = pygame.SYSTEM_CURSOR_HAND
UI_CURSOR_OFFSET = 10

DRAG_PLACE_START_COOLDOWN = 500
DAMAGE_OVERLAY_DISAPPEAR_COOLDOWN = 600
DAMAGE_OVERLAY_SHOW_IF_DAMAGE_ATLEAST = 5

UI_ENTRY_LINE_BLINK_COOLDOWN = 400

OUTLINE_DIRECTIONS = [
    (-1, -1),
    (1, 1),
    (-1, 1),
    (1, -1),
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1),
]

# ui colors
GREEN_GOOD = "#00DD93"
LIGHT_GREEN = "#B8DD73"
RED_BAD = "#EE0055"
YELLOW_WARNING = "#FFC800"
GRAY_LOG = "#888888"

TRAJECTORY_COLOR = GREEN_GOOD
TRAJECTORY_ERROR_COLOR = RED_BAD

CRAFTING_SLOT_COLORS = {
    CRAFT_READY: GREEN_GOOD,
    CRAFT_UNAVAILABLE: RED_BAD,
    CRAFT_NOT_READY: "#C345AA",
    CRAFT_READY_SUBSTEP: LIGHT_GREEN,
}

HOVERING_TILE_COLOR = "#FFC800"
HOVERING_TILE_FAR_COLOR = "#FF5404"
HOVERING_TILE_UNAVAILABLE_COLOR = RED_BAD

ENERGY_DEBUG_COLOR = "#00CCFF"
NO_ENERGY_DEBUG_COLOR = RED_BAD

PLAYER_NAME_UI_COLOR = "#00BB93"
OTHER_PLAYER_NAME_UI_COLOR = GRAY_LOG

UI_HEALTH_COL = "#FF1000"
UI_ENERGY_COL = "#9C24FF"
UI_BARS_OUTLINE_COL = (100, 100, 100, 255)

UI_INFO_DESCR_COL = (180, 180, 180)

UI_PAUSE_OVERLAY_COL = (22, 22, 22, 255)

UI_RESEARCH_PROGRESS_COL = "#9C24FF"
UI_RESEARCH_PROGRESS_BG_COL = "#300a4f"
COMPUTER_DEBUG_COLOR = UI_RESEARCH_PROGRESS_COL
UI_COMPUTER_DEBUG_INDICATOR_COLOR = "#ac05fa"

POTENTIAL_DEBUG_COLOR = YELLOW_WARNING
POTENTIAL_DEBUG_RED_MULT = 25
UI_POTENTIAL_DEBUG_COLOR = (255, 80, 00)
MOLD_SANITIZER_DEBUG_COLOR = "white"

CHAT_SELF_COLOR = "#00DD93"
CHAT_OTHER_PLAYER_COLOR = "#9D5CFF"
CHAT_SERVER_COLOR = GRAY_LOG
CHAT_PREFIX_DIVIDER_COLOR = GRAY_LOG
CHAT_COMMAND_ARGS_COLOR = LIGHT_GREEN
CHAT_COMMAND_COLOR = "#00CCFF"
CHAT_PRIVATE_COLOR = "#C345AA"

CHAT_EASTER_EGG_RESPONSE_COLOR = "white"
CHAT_EASTER_EGG_STRING_COLOR = "#CE9178"
CHAT_EASTER_EGG_FUNCTION_COLOR = "#DCDCAA"
CHAT_EASTER_EGG_PAREN_COLOR = "#D4D4D4"

CHAT_MESSAGE_COLORS = {
    CHAT_MESSAGE_USER: "white",
    CHAT_MESSAGE_ERROR: RED_BAD,
    CHAT_MESSAGE_LOG: GRAY_LOG,
    CHAT_MESSAGE_ANNOUNCEMENT: YELLOW_WARNING,
}

PLAYER_TIER_COLORS = {
    TIER_PLAYER: "white",
    TIER_ELEVATED_PLAYER: "#B8DD73",
    TIER_MODERATOR: "#00DD93",
    TIER_ADMINISTRATOR: "#00CCFF",
    TIER_COOWNER: "#9D5CFF",
    TIER_OWNER: "#FFC800",
}

# ui alpha
OPAQUE = 255

BUILDING_PREVIEW_ALPHA = 220
ENERGY_DEBUG_ALPHA = 20
COMPUTER_DEBUG_ALPHA = 40
PLAYER_NAME_UI_ALPHA = 150

UI_PANEL_BG_ALPHA = 150
UI_PANEL_BG_OPAQUE_ALPHA = 200
UI_PANEL_SUBTLE_OUTLINE_ALPHA = 80
UI_PANEL_OUTLINE_ALPHA = 130
UI_PANEL_OUTLINE_HOVER_ALPHA = 255

UI_SLOT_GHOST_ALPHA = 100
UI_SLOT_PROGRESS_ALPHA = 170
UI_INTERFACE_ICON_ALPHA = 40

GHOST_INDICATOR_ALPHA = 110
OPAQUE_INDICATOR_ALPHA = 220

UI_ICON_BTN_ALPHA = 185
UI_PAUSE_OVERLAY_ALPHA = 150

POTENTIAL_BASE_ALPHA = 10
POTENTIAL_ALPHA_MULT = 10
POTENTIAL_MAX_ALPHA = 120
MOLD_SANITIZER_DEBUG_ALPHA = 35

# ui size

PLAYER_NAME_UI_HEIGHT = 0.2
TRAJECTORY_ARROW_SIZE = 1

UI_BORDER_PERCENT = 0.28
UI_OUTLINE_W = 2

UI_DEBUG_INDICATORS_H_MULT = 0.035

UI_BARS_W_MULT = 0.14
UI_BARS_H_MULT = 0.08

UI_RAYCAST_INFO_W_MULT = 0.11
UI_RAYCAST_INFO_TITLE_H_MULT = 0.15
UI_RAYCAST_INFO_DESCR_MULT = 0.7
UI_RAYCAST_INFO_MSG_H_MULT = 0.12
UI_RAYCAST_INFO_SUBTITLE_H_MULT = 0.13
UI_RAYCAST_INFO_SMALL_NOTE_H_MULT = 0.10
UI_RAYCAST_INFO_CORNER_SIZE_MULT = 0.1

UI_INVENTORY_W_MULT = 0.6
UI_INVENTORY_H_MULT = 0.6
UI_INVENTORY_CORNER_SIZE_MULT = 0.025
UI_INVENTORY_TITLE_H_MULT = 0.06
UI_INVENTORY_PADDING_MULT = 0.03
UI_INVENTORY_TEXT_H_MULT = 0.05

UI_RESEARCH_TREE_W_MULT = 0.8
UI_RESEARCH_TREE_H_MULT = 0.8
UI_RESEARCH_TREE_CORNER_SIZE_MULT = 0.018
UI_RESEARCH_TREE_CARD_W_MULT = 1 / 5
UI_RESEARCH_TREE_HORIZ_SPACE_MULT = 1 / 4
UI_RESEARCH_TREE_VERT_SPACE_MULT = 1 / 25

UI_SLOT_CORNER_SIZE_MULT = 0.2
UI_SLOT_AMOUNT_H_MULT = 0.38
UI_SLOT_IMAGE_SIZE_MULT = 0.75
UI_SLOT_IMAGE_OFFSET_Y_MULT = 0.05

UI_CRAFTING_CATEOGORIES_H_MULT = 1.1
UI_CRAFTING_CATEGORIES_CORNER_SIZE_MULT = 0.2

UI_CRAFT_QUEUE_SLOT_SIZE_MULT = 0.028
UI_HOTBAR_SLOT_SIZE_MULT = 0.028

UI_EDIT_TRAJECTORY_TEXT_H = 0.015
UI_DRAG_ENABLED_TEXT_H = 0.012

UI_PAUSE_OVERLAY_LINE_HEIGHT = 2
UI_DAMAGE_OVERLAY_ZOOM = 0.92

UI_RESEARCH_CARD_H_MULT = 0.45
UI_RESEARCH_CORNER_SIZE_MULT = 0.05
UI_RESEARCH_NAME_H_MULT = 0.09
UI_RESEARCH_EMPTY_H_MULT = 0.07
UI_RESEARCH_SPACING_MULT = 0.02
UI_RESEARCH_PROGRESS_H_MULT = 0.08
UI_RESEARCH_CARDS_PER_ROW = 4
UI_RESEARCH_CARD_SMALL_W = 190

UI_CHAT_TEXT_H_MULT = 0.027
UI_CHAT_CORNER_SIZE_MULT = 0
UI_CHAT_MESSAGE_Y_SPACING_MULT = 0.01

# ui text
PLAYER_TIER_NAMES = {
    TIER_PLAYER: "Player",
    TIER_ELEVATED_PLAYER: "Elevated Player",
    TIER_MODERATOR: "Moderator",
    TIER_ADMINISTRATOR: "Administrator",
    TIER_COOWNER: "Co-Owner",
    TIER_OWNER: "Owner",
}

COMMAND_CATEGORY_NAMES = {
    COMMAND_TBD: "Depends on the mode",
    COMMAND_PUBLIC: "Public",
    COMMAND_NON_INTRUSIVE: "Non-intrusive cheat",
    COMMAND_WORLD: "World intrusive cheat",
    COMMAND_COOPERATIVE: "Cooperative cheat",
    COMMAND_INTRUSIVE: "Gameplay intrusive cheat",
    COMMAND_GOVERNANCE: "Governance",
}

BUILDING_STATUS_MESSAGES = {
    BUILDING_STATUS_WRONG_ALTITUDE: "Can only be placed in a specific altitude range (from Y <r1> to Y <r2>)",
    BUILDING_STATUS_OBSTRUCTED: "Area is obstructed.",
    BUILDING_STATUS_WRONG_FLOOR: "Cannot be placed on this floor/terrain.",
    BUILDING_STATUS_TOO_FAR: "Player is too far from the building location.",
    BUILDING_STATUS_MISSING_FLOOR: "Cannot be placed mid air.",
    BUILDING_STATUS_WRONG_AND_MISSING_FLOOR: "Requires a floor and of the correct kind.",
    BUILDING_STATUS_MISSING_FLOOR_AND_TILE: "Can only be placed without flooring when on top of background tiles.",
    BUILDING_STATUS_PLAYER_IN_THE_WAY: "Player is obstructing the building.",
    BUILDING_STATUS_MISSING_VEGETATION: "Can only be placed on top of a <vegetation>",
}

CRAFTING_INTERFACE_SECTIONS = [
    {
        "icon": "bricks",
        "rows": [
            [
                "nylium_platform",
                "core_platform",
                "deep_platform",
                "bricks_platform",
                "iron_platform",
                "copper_platform",
                "titanium_platform",
            ],  # platforms
            [
                "hopper",
                "storage",
                "nylium_harvester",
                "furnace",
                "smelter",
                "miner",
                "laser_miner",
            ],  # survival
            ["bot", "crafter", "builder"],  # automation
            [
                "energy_plant",
                "energy_transmitter",
            ],  # energy
            ["lamp", "fan", "mold_sanitizer", "mold_miner"],  # misc & mold
            [
                "computer",
                "laboratory",
                "satellite",
                "observatory",
                "satellite_antennas",
            ],  # research
        ],
    },
    {
        "icon": "gear",
        "rows": [
            ["core_brick", "deep_brick"],  # bricks
            ["copper", "copper_wires", "copper_pipe"],  # copper
            ["iron", "iron_gear", "iron_tank", "iron_plate"],  # iron
            ["titanium", "titanium_bolt", "titanium_plate"],  # titanium
            ["plastic", "glass", "ammonia"],  # other
        ],
    },
    {
        "icon": "microchip",
        "rows": [
            [
                "research_chip_1",
                "research_chip_2",
                "research_chip_3",
                "research_chip_4",
            ],  # research chips
            ["light_source", "laser", "solar_panels"],  # lighting
            ["cables", "microchip", "motherboard"],  # better gears
            [
                "antennas",
                "remote_controller",
            ],  # communication
            ["thruster", "lenses"],  # mechanics
        ],
    },
    {
        "icon": "upgrade",
        "rows": [
            ["pickaxe", "recycler", "mold_spray"],  # tools
            ["jetpack_1", "jetpack_2"],  # jetpack upgrade
            ["pet_collector", "pet_lamp"],  # pets
            ["bot_upgrade_speed", "bot_upgrade_mold"],  # bot upgrades
        ],
    },
]

RESEARCH_TREE_LAYOUT = [
    [
        ["automation_begins", "_same_h_"],
        ["connections", "_same_h_"],
    ],
    [
        ["nylium_farming", "_next_"],
        ["auto_transport", "_next_"],
    ],
    [["better_chip", "_next_"]],
    [
        ["ease_of_movement", "_same_h_"],
        ["mold_protection", "_same_h_"],
    ],
    [
        ["pet_lamp", "_next_"],
        ["mold_breaking", "_next_"],
    ],
    [["better_chip_2", "_next_"]],
    [["titanium_begins", "_next_"]],
    [
        ["fast_movement", "_same_h_"],
        ["titanium_mining", "_same_h_"],
        ["titanium_smelting", None],
        ["titanium_crafting", None],
    ],
    [["pet_collector", None], ["mold_harvesting", None]],
]
RESEARCH_TREE_BIGGEST_VERTICAL_AMOUNT = 0
for horizontal_layer in RESEARCH_TREE_LAYOUT:
    RESEARCH_TREE_BIGGEST_VERTICAL_AMOUNT = max(
        RESEARCH_TREE_BIGGEST_VERTICAL_AMOUNT, len(horizontal_layer)
    )

# rendering
TILE_PX = 16
STAR_TEX_MULT = 10
ICON_SVG_SIZE = 256

# debug
DEBUG_PLAYER_HITBOX_COL = "green"
DEBUG_TILE_HITBOX_COL = "blue"
DEBUG_VEGETATION_HITBOX_COLOR = "yellow"
DEBUG_CHUNK_BORDER_COLOR = "red"
DISPLAY_FPS_COOLDOWN = 2
MAX_CLIENT_CONNECTIONS_PER_BUILDING = 10

# mail
MAILARG_POS = "p"
MAILARG_VEL = "v"
MAILARG_ENERGY = "e"
MAILARG_RAYCAST = "r"
MAILARG_OTHER_PLAYERS = "op"
MAILARG_DROPS_DATA = "ds"
MAILARG_MOVING_DATA = "ms"
MAILARG_CRAFT_QUEUE = "cq"
MAILARG_PET = "pt"

MAILARG_FRAME_KIND = "fk"
MAILARG_FRAME_INDEX = "fi"
MAILARG_BUILDING_PREVIEW = "bp"
MAILARG_BREAK_DATA = "ba"
MAILARG_HAND_UID = "h"
MAILARG_MOUSE_WORLD = "mw"

MAILCONFIG_REQUIRED_FIELDS: dict[int, tuple[str, ...]] = {}
MAILCONFIG_FIELD_VALIDATORS: dict[int, dict[str, typing.Callable | None] | None] = {}
MAILCONFIG_ALLOWED_CLIENT_TO_SERVER: set[int] = set()
MAILCONFIG_RESERVED_FIELD_NAMES = (
    "type",
    "client_id",
    "data",
    "compare",
    "missing_fields",
    "mailarg",
)


def _mail_id(
    fields: dict[str, typing.Callable | None] | set[str] | None = None,
    cts: bool = False,
) -> int:
    no_validators = False
    if fields is None:
        no_validators = True
        fields = {}
    elif isinstance(fields, set):
        no_validators = True
        fields = dict.fromkeys(fields, None)

    required_fields = tuple(fields.keys())
    if any(field in MAILCONFIG_RESERVED_FIELD_NAMES for field in required_fields):
        raise ValueError(
            f"Required fields for mail {required_fields} contain reserved names"
        )

    _mail_id._id += 1
    _id = _mail_id._id

    MAILCONFIG_REQUIRED_FIELDS[_id] = required_fields
    if no_validators:
        MAILCONFIG_FIELD_VALIDATORS[_id] = None
    else:
        MAILCONFIG_FIELD_VALIDATORS[_id] = fields
    if cts:
        MAILCONFIG_ALLOWED_CLIENT_TO_SERVER.add(_id)

    return _id


_mail_id._id = 0


def validate_int(
    min_inclusive: int | None = None, max_inclusive: int | None = None, none=False
):
    def validator(value):
        if none and value is None:
            return True
        if type(value) is not int:
            return False
        if min_inclusive is not None and value < min_inclusive:
            return False
        if max_inclusive is not None and value > max_inclusive:
            return False
        return True

    return validator


def validate_bool(value):
    return type(value) is bool


def validate_str(exact_length: int | None = None, none: bool = False):
    def validator(value):
        if none and value is None:
            return True
        if type(value) is not str:
            return False
        if exact_length is not None and len(value) != exact_length:
            return False
        return True

    return validator


def validate_float(
    min_inclusive: float | None = None, max_inclusive: float | None = None
):
    def validator(value):
        if not isinstance(value, float):
            return False
        if min_inclusive is not None and value < min_inclusive:
            return False
        if max_inclusive is not None and value > max_inclusive:
            return False
        return True

    return validator


def validate_vec(
    min_inclusive: float | None = None, max_inclusive: float | None = None
):
    def validator(value):
        if type(value) is not list:
            return False
        for v in value:
            if not isinstance(v, float):
                return False
            if min_inclusive is not None and v < min_inclusive:
                return False
            if max_inclusive is not None and v > max_inclusive:
                return False
            return True

    return validator


def validate_options(*options):
    def validator(value):
        return value in options

    return validator


def validate_dict(fields: dict[str, typing.Callable | None]):
    def validator(value):
        if not isinstance(value, dict):
            return False
        for name, field_validator in fields.items():
            if name not in value:
                return False
            if not field_validator(value[name]):
                return False
        return True

    return validator


# mail:connection
MAIL_ABORT = _mail_id(cts=True)
MAIL_HEARTBEAT = _mail_id({"local_client_id": validate_int(-1, None)}, cts=True)
MAIL_CONNECT = _mail_id(cts=True)
MAIL_DISCONNECT = _mail_id(cts=True)
MAIL_CONNECT_INFO = _mail_id({"name": validate_str(), "personal_id": validate_str()}, cts=True)
MAIL_AUTH_RESPONSE = _mail_id({"digest": validate_str(AUTH_NONCE_STRLEN)}, cts=True)

MAIL_CONNECTION_ACCEPTED = _mail_id()
MAIL_CONNECTION_CONFIRMED = _mail_id({"other_players", "auth_nonce"})
MAIL_CONNECTION_REJECTED = _mail_id({"reason"})
MAIL_FORCE_DISCONNECT = _mail_id()
MAIL_OTHER_PLAYER_CONNECT = _mail_id({"player_id", "pos", "name"})
MAIL_OTHER_PLAYER_DISCONNECT = _mail_id({"player_id"})

# mail:state/input
MAIL_INPUT_DIR = _mail_id({"dir": validate_vec(-1, 1)}, cts=True)
MAIL_INPUT_EVENT = _mail_id(
    {"input_type": validate_int(0, None), "button": validate_int(0, 255)}, cts=True
)
MAIL_MOUSE_POS = _mail_id({"pos": validate_vec()}, cts=True)
MAIL_ANIMATION_UPDATE = _mail_id(
    {
        "frame_kind": validate_options(PLAYER_IDLE, PLAYER_RUN),
        "frame_index": validate_int(0, None),
    },
    cts=True,
)

MAIL_PLAYER_STATS = _mail_id({"health"})
MAIL_BREAK_START = _mail_id({"time", "mult"})
MAIL_PLAYER_PHYSICS = _mail_id(
    {
        MAILARG_POS,
        MAILARG_VEL,
        MAILARG_PET,
        MAILARG_ENERGY,
        MAILARG_RAYCAST,
        MAILARG_DROPS_DATA,
        MAILARG_MOVING_DATA,
        MAILARG_CRAFT_QUEUE,
        MAILARG_OTHER_PLAYERS,
    }
)

# mail:world
MAIL_CHUNK_LOAD = _mail_id({"chunks", "refresh"})
MAIL_CHUNK_UNLOAD = _mail_id({"chunk_keys"})

# mail:inventory
MAIL_INVENTORY_ACTION = _mail_id(
    {
        "action": validate_options(
            INVENTORY_ACTION_DROP,
            INVENTORY_ACTION_MOVE,
            INVENTORY_ACTION_SWAP,
            INVENTORY_ACTION_CONCENTRATE,
        ),
        "source": validate_dict(
            {"cont": validate_str(), "slot": validate_int(0, None, none=True)}
        ),
        "dest": validate_dict(
            {"cont": validate_str(), "slot": validate_int(0, None, none=True)}
        ),
        "amount": validate_int(none=True),
    },
    cts=True,
)
MAIL_CRAFT_REQUEST = _mail_id({"item_uid": validate_int(0, None)}, cts=True)
MAIL_HOTBAR_ACTION = _mail_id(
    {
        "i": validate_int(0, INVENTORY_HOTBAR_SIZE - 1),
        "item_uid": validate_int(0, None, none=True),
    },
    cts=True,
)

MAIL_INVENTORY = _mail_id({"inventory", "hotbar"})

# mail:building
MAIL_BUILDING_AVAILABLE = _mail_id(
    {"building_uid": validate_int(0, None), "pos": validate_vec()}, cts=True
)
MAIL_PLACE_BUILDING = _mail_id(
    {"building_uid": validate_int(0, None), "pos": validate_vec()}, cts=True
)
MAIL_DROP_IN_BUILDING = _mail_id(
    {"item_uid": validate_int(0, None), "amount": validate_int(0, None)}, cts=True
)
MAIL_BUILDING_INTERACT = _mail_id(
    {"building_id": validate_str(BUILDING_ID_LEN), "unsubscribe": validate_bool},
    cts=True,
)
MAIL_BOT_TRAJECTORY = _mail_id(
    {
        "bot_id": validate_str(BUILDING_ID_LEN),
        "target_id": validate_str(BUILDING_ID_LEN, none=True),
        "kind": validate_options(INVENTORY_KIND_INPUT, INVENTORY_KIND_OUTPUT),
    },
    cts=True,
)
MAIL_BUILDING_CONFIG = _mail_id(
    {"building_id": validate_str(BUILDING_ID_LEN)}, cts=True
)
MAIL_COPY_CONFIG = _mail_id({"reset": validate_bool}, cts=True)
MAIL_PASTE_CONFIG = _mail_id(cts=True)

MAIL_BUILDING_AVAILABLE_RESPONSE = _mail_id({"available"})
MAIL_REFRESH_BUILDING_INTERACT = _mail_id({"broken", "base_data", "building_data"})
MAIL_UPDATE_CONFIG_CLIPBOARD = _mail_id({"clipboard"})

# mail:research
MAIL_SUBSCRIBE_RESEARCH = _mail_id({"unsubscribe": validate_bool}, cts=True)

MAIL_UPDATE_RESEARCH = _mail_id(
    {"unlocked_items_uids", "researched_nodes_uids", "research_progress"}
)
MAIL_UPDATE_RESEARCH_PROGRESS = _mail_id({"node_uid", "progress"})

# mail:chat
MAIL_SEND_MESSAGE = _mail_id({"message": validate_str()}, cts=True)

MAIL_NEW_MESSAGE = _mail_id({"message"})
MAIL_MUTED_STATUS = _mail_id({"muted", "mute_time", "unmute_after_s"})

# mail:server state
MAIL_TOGGLE_PAUSE = _mail_id(cts=True)

MAIL_PAUSE_STATUS = _mail_id({"paused"})

# python
JSON_SEPS = (",", ":")
NEW_RENDER = True
