import pygame

from src import shared
from src import constants
from src.server import god
from src.object_data import ItemOD, CommandOD
from src.server.player import Player
from src.server.terrain import DistributionSettings, NoiseSettings


class CommandsDispatcher:
    def __init__(self): ...

    def command_give(
        self,
        sender: Player,
        signature: CommandOD,
        tag_arg: str,
        item_arg: str,
        *optional: str,
    ):
        target: Player | None = self.get_target(sender, tag_arg)
        if target is None:
            return False
        if not self.validate_target_action(signature, sender, target):
            return False
        item: ItemOD | None = self.get_item(item_arg)
        if item is None:
            return None
        count = 1
        if optional:
            count = self.get_number(optional[0], "Optional amount", True)
            if count is None:
                return False
        if count <= 0:
            return self.fail("Optional amount argument must be greater than 0.")
        not_added = target.inventory.add(item, count)
        god.server.server_chat_message(
            f"Added {count - not_added} of '{item.display_name}' to {target.name}'s inventory."
        )
        return True

    def command_remove(
        self,
        sender: Player,
        signature: CommandOD,
        tag_arg: str,
        item_arg: str,
        *optional: str,
    ):
        target: Player | None = self.get_target(sender, tag_arg)
        if target is None:
            return False
        if not self.validate_target_action(signature, sender, target):
            return False
        item: ItemOD | None = self.get_item(item_arg)
        if item is None:
            return None
        count = 1
        if optional:
            count = self.get_number(optional[0], "Optional amount", True)
            if count is None:
                return False
        if count <= 0:
            return self.fail("Optional amount argument must be greater than 0.")
        not_removed = target.inventory.remove(item, count)
        god.server.server_chat_message(
            f"Removed {count - not_removed} of '{item.display_name}' from {target.name}'s inventory."
        )
        return True

    def command_teleport(
        self,
        sender: Player,
        signature: CommandOD,
        tag_arg: str,
        x_arg: str,
        *optional: str,
    ):
        target: Player | None = self.get_target(sender, tag_arg)
        if target is None:
            return False
        if not self.validate_target_action(signature, sender, target):
            return False
        if x_arg.startswith("@"):
            if optional:
                return self.fail(
                    "The Y coordinate must not be specified if a player destination is specified"
                )
            dest_player = self.get_target(sender, x_arg, "Second")
            new = pygame.Vector2(dest_player.pos)
        else:
            x = self.get_number(x_arg, "X")
            if x is None:
                return False
            if not optional:
                return self.fail(
                    "The Y coordinate must be specified if the X coordinate is specified."
                )
            y = self.get_number(optional[0], "Y")
            if y is None:
                return False
            new = pygame.Vector2(x, -y)
        target.pos = new
        target.pos_when_terminal_vel = new
        if target.pet is not None:
            target.pet.pos = new
            target.pet.hitbox.center = new
        god.server.server_chat_message(f"Teleported {target.name} to X: {x} Y: {y}.")
        return True

    def command_seed(self, sender: Player, signature: CommandOD, *optional: str):
        if not self.validate_target_action(signature, sender, None):
            return False
        if optional:
            feature = optional[0].strip()
            if feature in ("master_seed", "master"):
                return self.fail(
                    f"Feature '{feature}' does not exist. Use '/seed' without arguments to query the master seed."
                )
            display_feature = feature
            if feature == "surface":
                feature = "surface_noise"
            fail_message = f"Feature '{display_feature}' does not exist."
            if not feature.isidentifier() or feature[0].isdecimal():
                return self.fail(
                    f"Feature '{display_feature}' is not a valid identifier."
                )
            settings = getattr(god.world.terrain, feature, None)
            if settings is None:
                return self.fail(fail_message)
            noise_settings = None
            if isinstance(settings, NoiseSettings):
                noise_settings = settings
            elif isinstance(settings, DistributionSettings):
                noise_settings = settings.noise
            if noise_settings is None:
                return self.fail(fail_message)
            info = f"\nSeed offsets configuration for '{display_feature}':\n"
            for i, (ox, oy) in enumerate(noise_settings.octave_offsets):
                info += f"- Octave {i + 1}: [X: {ox} Y: {oy}]\n"
            god.server.server_chat_message(info)
        else:
            god.server.server_chat_message(f"Master seed: {god.world.master_seed}")
        return True

    def command_kick(self, sender: Player, signature: CommandOD, tag_arg: str):
        target: Player | None = self.get_target(sender, tag_arg)
        if target is None:
            return False
        if not self.validate_target_action(signature, sender, target):
            return False
        target.client.kick()
        god.server.server_chat_message(
            f"Kicked out {target.name}.", constants.CHAT_MESSAGE_ANNOUNCEMENT
        )
        return True

    def commands_set_tier(
        self,
        sender: Player,
        signature: CommandOD,
        tag_arg: str,
        tier_arg: str | None,
        promotion: bool,
    ):
        target: Player | None = self.get_target(sender, tag_arg)
        if target is None:
            return False
        if not self.validate_target_action(signature, sender, target):
            return False
        if tier_arg is not None:
            tier: int | None = constants.COMMAND_ARG_TO_TIER.get(tier_arg.lower(), None)
            if tier is None:
                return self.fail(f"Tier '{tier_arg}' does not exist.")
        else:
            tier = target.tier + (1 if promotion else -1)
            if tier < constants.TIER_PLAYER:
                return self.fail(f"{target.name} is already at the lowest tier.")
        if tier == constants.TIER_OWNER:
            return self.fail(
                "The only owner of the server is immutable and no one can be assigned that tier."
            )
        if promotion:
            verb = "promoted"
            if tier < target.tier:
                return self.fail(
                    f"Cannot promote {target.name} to a tier lower than the current one, use /demote instead."
                )
        else:
            verb = "demoted"
            if tier > target.tier:
                return self.fail(
                    f"Cannot demote {target.name} to a tier higher than the current one, use /promote instead."
                )
        if tier >= sender.tier:
            return self.fail("Cannot assign a tier equal or higher than your own.")
        if tier == target.tier:
            return self.fail(f"{target.name} already holds that tier.")
        previous = target.tier
        target.tier = tier
        god.server.server_chat_message(
            f"{target.name} was {verb} from {constants.PLAYER_TIER_NAMES[previous]} to {constants.PLAYER_TIER_NAMES[tier]}.",
            kind=constants.CHAT_MESSAGE_ANNOUNCEMENT,
        )
        return True

    def command_promote(
        self, sender: Player, signature: CommandOD, tag_arg: str, *optional: str
    ):
        return self.commands_set_tier(
            sender, signature, tag_arg, optional[0] if optional else None, True
        )

    def command_demote(
        self, sender: Player, signature: CommandOD, tag_arg: str, *optional: str
    ):
        return self.commands_set_tier(
            sender, signature, tag_arg, optional[0] if optional else None, False
        )

    def command_tier(self, sender: Player, signature: CommandOD, tag_arg: str):
        target: Player | None = self.get_target(sender, tag_arg)
        if target is None:
            return False
        if not self.validate_target_action(signature, sender, target):
            return False
        name = "Your" if sender is target else f"{target.name}'s"
        god.server.server_chat_message(
            f"{name} tier is {constants.PLAYER_TIER_NAMES[target.tier]}."
        )
        return True

    def command_permissions(
        self, sender: Player, signature: CommandOD, command_arg: str, *optional: str
    ):
        command = CommandOD.get_or(command_arg, None)
        if command is None:
            return self.fail(f"Command '{command_arg}' does not exist.")
        if command.category == constants.COMMAND_TBD:
            if sender.tier == constants.TIER_OWNER:
                god.server.server_chat_message("You have the necessary permissions.")
                return True
            return self.fail(
                "Permissions can't be verified as they depend on the specific usage of the command."
            )
        target = None
        if optional:
            target = self.get_target(sender, optional[0], "Second")
            if target is None:
                return False
        if self.validate_target_action(command, sender, target):
            god.server.server_chat_message("You have the necessary permissions.")
            return True
        return False

    def command_mute(
        self, sender: Player, signature: CommandOD, tag_arg: str, *optional: str
    ):
        target: Player | None = self.get_target(sender, tag_arg)
        if target is None:
            return False
        if not self.validate_target_action(signature, sender, target):
            return False
        client = target.client
        if optional:
            seconds = self.get_number(optional[0], "Second", integer=True)
            if seconds <= 0:
                return self.fail("Mute timeout must be greater than 0.")
            client.mute(seconds)
            god.server.server_chat_message(
                f"{target.name} was muted for {seconds} seconds, starting now."
            )
        else:
            if client.muted:
                return self.fail(f"{target.name} was already muted indefinitely.")
            client.mute(None)
            god.server.server_chat_message(f"{target.name} was muted indefinitely.")
        return True

    def command_unmute(self, sender: Player, signature: CommandOD, tag_arg: str):
        target: Player | None = self.get_target(sender, tag_arg)
        if target is None:
            return False
        if not self.validate_target_action(signature, sender, target):
            return False
        client = target.client
        if not client.muted:
            return self.fail(f"{target.name} was not muted.")
        client.unmute()
        god.server.server_chat_message(f"{target.name} was unmuted.")
        return True

    def command_disconnect(self, sender: Player, signature: CommandOD):
        if not self.validate_target_action(signature, sender, None):
            return False
        sender.client.kick()
        return True

    def command_hello(self, sender: Player, _signature: CommandOD, *optional):
        if len(optional) > 0:
            target = self.get_target(sender, optional[0])
            if target is None:
                return False
            god.server.server_chat_message(f"Hello, {target.name}.")
        else:
            god.server.server_chat_message("Hello!")
        return True

    def command_kill(
        self,
        sender: Player,
        signature: CommandOD,
        tag_arg: str,
    ):
        target: Player | None = self.get_target(sender, tag_arg)
        if target is None:
            return False
        if not self.validate_target_action(
            signature,
            sender,
            target,
        ):
            return False
        target.set_health(0)
        god.server.server_chat_message(f"{sender.name} killed {target.name}.")
        return True

    def command_health(
        self,
        sender: Player,
        signature: CommandOD,
        mode_arg: str,
        tag_arg: str,
        *optional: str,
    ):
        target: Player | None = self.get_target(sender, tag_arg, "Second")
        if target is None:
            return False
        if mode_arg not in ("add", "remove", "get", "set"):
            return self.fail(
                f"Health mode must be either 'add', 'remove', 'get', or 'set'; not '{mode_arg}'."
            )
        if mode_arg != "get":
            if not optional:
                return self.fail(f"An amount must be specified with mode '{mode_arg}'")
            amount = self.get_number(optional[0], "Amount")
            if amount <= 0:
                return self.fail("Amount argument must be greater than 0.")
        else:
            amount = 0

        health_func = None
        value = 0
        category = constants.COMMAND_TBD
        if mode_arg == "get":
            health_func = None
            category = constants.COMMAND_NON_INTRUSIVE
        elif mode_arg == "set":
            health_func = target.set_health
            value = amount
            if value >= target.health:
                category = constants.COMMAND_COOPERATIVE
            else:
                category = constants.COMMAND_INTRUSIVE
        elif mode_arg == "add":
            health_func = target.modify_health
            value = -amount
            category = constants.COMMAND_COOPERATIVE
        elif mode_arg == "remove":
            health_func = target.modify_health
            value = amount
            category = constants.COMMAND_INTRUSIVE

        if not self.validate_target_action(
            signature,
            sender,
            target,
            category,
        ):
            return False

        if health_func is None:
            god.server.server_chat_message(
                f"{target.name}'s health is {target.health}/{constants.PLAYER_MAX_HEALTH}"
            )
        else:
            health_func(value)
            god.server.server_chat_message(
                f"{target.name}'s health was set to {target.health}/{constants.PLAYER_MAX_HEALTH}."
            )
        return True

    def command_help(self, sender: Player, _signature: CommandOD, *optional: str):
        if optional:
            command_name = optional[0]
            info = ""
            if command_name == "@":
                info += f"\nPlayer tag = @ + <player name>\n@self -> @{sender.name}"
                if len(god.world.players) == 2:
                    other = None
                    for player in god.world.players.values():
                        if player.name != sender.name:
                            other = player
                            break
                    if other is not None:
                        info += f"\n@other -> @{other.name}\n"
                else:
                    if len(god.world.players) == 1:
                        reason = "there's only 1 player"
                    else:
                        reason = "there's more than 2 players"
                    info += f"\n@other is not available ({reason})\n"
            else:
                command = CommandOD.get_or(command_name, None)
                if command is None:
                    return self.fail(f"Command '{command_name}' does not exist.")
                if command.alias_for is not None:
                    command = command.alias_for
                    info += f"\nAlias for /{command.display_name}"
                info += (
                    f"\n{command.description}"
                    f"\nCategory: {constants.COMMAND_CATEGORY_NAMES[command.category]}\n"
                )
                if len(command.required_args) + len(command.optional_args) > 0:
                    info += "Arguments:\n"
                    for arg_descr in command.required_args:
                        info += f"- {arg_descr}\n"
                    for arg_descr in command.optional_args:
                        info += f"- (optional) {arg_descr}\n"
                else:
                    info += "No arguments required\n"
            god.server.server_chat_message(info)
        else:
            help_msg = "\nAvailable commands:\n"
            for command in CommandOD.get_iter():
                help_msg += f"- {command.display_name}"
                if command.alias_for is not None:
                    help_msg += f" (alias for /{command.alias_for.display_name})"
                help_msg += "\n"
            god.server.server_chat_message(help_msg)
        return True

    def command_tell(
        self,
        sender: Player,
        _signature: CommandOD,
        tag_arg: str,
        first_word: str,
        *optional: str,
    ):
        target: Player | None = self.get_target(sender, tag_arg)
        if target is None:
            return False
        message = " ".join((first_word, " ".join(optional)))
        god.server.add_chat_message(
            sender.client,
            f"{constants.CHAT_PRIVATE_PREFIX}{message}",
            constants.CHAT_MESSAGE_USER,
            include_only_ids={sender.client.id, target.client.id},
            private=True,
        )
        return True

    def get_item(self, item_arg):
        if item_arg.startswith('"') and item_arg.endswith('"'):
            item_name = item_arg.removeprefix('"').removesuffix('"').replace("_", " ")
            try:
                item = ItemOD.get_by_prop("display_name", item_name)
            except KeyError:
                self.fail(f"Item with display name '{item_name}' does not exist.")
                return None
        else:
            item = ItemOD.get_or(item_arg, None)
            if item is None:
                self.fail(f"Item '{item_arg}' does not exist.")
                return None
        return item

    def get_number(
        self,
        arg: str,
        arg_name: str,
        integer: bool = False,
    ):
        try:
            if integer:
                num = int(arg)
                if num != float(arg):
                    raise ValueError
            else:
                num = float(arg)
            return num
        except ValueError:
            self.fail(
                f"{arg_name} argument is not a valid {'integer' if integer else 'number'}."
            )
            return None

    def get_target(self, sender: Player, tag_arg: str, arg_name="First"):
        if not tag_arg.startswith("@"):
            self.fail(
                f"{arg_name} argument must be '@self', '@other' or an existing player tag (starting with '@')."
            )
            return None
        tag_name = tag_arg[1:]
        if tag_name == constants.SELF_TAG:
            return sender
        elif tag_name == constants.OTHER_TAG:
            if len(god.world.players) == 1:
                self.fail("@other cannot be used if there's only 1 player.")
                return None
            if len(god.world.players) > 2:
                self.fail(
                    "@other is ambiguous and cannot be used if there's more than 2 players."
                )
                return None
            sender_name = sender.name
            for player in god.world.players.values():
                if player.name != sender_name:
                    return player
            self.fail("@other was not able to be resolved to a player.")
        else:
            for player in god.world.players.values():
                if player.name == tag_name:
                    return player
            self.fail(f"Player '{tag_name}' does not exist.")
        return None

    def validate_target_action(
        self,
        signature: CommandOD,
        sender: Player,
        target: Player | None,
        context_category=constants.COMMAND_TBD,
    ):
        category = signature.category
        if category == constants.COMMAND_TBD:
            category = context_category
        if category == constants.COMMAND_TBD:
            return self.fail(
                "Internal error: command category is TBD but no context category is provided"
            )
        if category == constants.COMMAND_PUBLIC:
            return True
        # insert here if you want a minimum tier for a command
        permissions = constants.COMMAND_PERMISSIONS[sender.tier]
        if category == constants.COMMAND_WORLD:
            if not permissions[constants.COMMAND_WORLD]:
                return self.fail("Not enough permission for world commands.")
            return True
        if category == constants.COMMAND_NON_INTRUSIVE:
            if not permissions[constants.COMMAND_NON_INTRUSIVE]:
                return self.fail("Not enough permission for non-intrusive commands.")
            return True
        if target is None:
            return self.fail("Expected a target.")
        if target is sender:
            if category in (constants.COMMAND_COOPERATIVE, constants.COMMAND_INTRUSIVE):
                if not permissions[constants.COMMAND_NON_INTRUSIVE]:
                    return self.fail(
                        "Not enough permissions to use this command on yourself."
                    )
                return True
            return self.fail("Cannot perform this command on yourself.")
        scope = permissions[category]
        if scope == constants.COMMAND_NONE:
            return self.fail(
                "Not enough permissions to target other players with this command."
            )
        if scope == constants.COMMAND_ALL:
            return True
        if scope == constants.COMMAND_LOWER:
            if sender.tier <= target.tier:
                return self.fail(
                    "Target tier must be lower than your tier to perform this command."
                )
            return True
        return self.fail("Internal error: scope not recognized")

    def dispatch(self, sender: Player, message: shared.ChatMessage):
        raw_parts = message.message.split(" ")
        parts = []
        for part in raw_parts:
            if not part:
                continue
            parts.append(part)
        invocation = parts[0]
        args = parts[1:]
        command_name = invocation[1:]
        if not command_name:
            return self.fail("Command name was omitted after '/'.")
        signature = CommandOD.get_or(command_name, None)
        if signature is None:
            return self.fail(f"Command '{command_name}' does not exist.")
        if signature.alias_for is not None:
            signature = signature.alias_for
            command_name = signature.name_id
        argcount = len(signature.required_args)
        if signature.unlimited_args:
            total_argcount = max(argcount, len(args))
        else:
            total_argcount = argcount + len(signature.optional_args)
        if len(args) < argcount:
            return self.fail(
                f"Not enough arguments for command '{command_name}' (expected at least {argcount}, found {len(args)})."
            )
        elif len(args) > total_argcount:
            return self.fail(
                f"Too many arguments for command '{command_name}' (expected at most {total_argcount}, found {len(args)})."
            )
        dispatcher = getattr(self, f"command_{command_name}", None)
        if dispatcher is None:
            return self.fail(f"Command '{command_name}' has no registered dispatcher.")
        return dispatcher(sender, signature, *args)

    def fail(self, reason: str):
        god.server.server_chat_message(reason, constants.CHAT_MESSAGE_ERROR)
        return False
