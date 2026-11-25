import pygame

from src import shared
from src import constants
from src.server import god
from src.object_data import ItemOD, CommandOD
from src.server.player import Player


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
        actor: Player | None = self.get_actor(sender, tag_arg, signature)
        if actor is None:
            return False
        if item_arg.startswith('"') and item_arg.endswith('"'):
            item_name = item_arg.removeprefix('"').removesuffix('"').replace("_", " ")
            try:
                item = ItemOD.get_by_prop("display_name", item_name)
            except KeyError:
                return self.fail(
                    f"Item with display name '{item_name}' does not exist."
                )
        else:
            item = ItemOD.get_or(item_arg, None)
            if item is None:
                return self.fail(f"Item '{item_arg}' does not exist.")
        count = 1
        if len(optional) > 0:
            count = self.get_number(optional[0], "Optional amount", True)
            if count is None:
                return False
        if count <= 0:
            return self.fail("Optional amount argument must be greater than 0.")
        not_added = actor.inventory.add(item, count)
        god.server.server_chat_message(
            f"Added {count - not_added} of '{item.display_name}' to {actor.name}'s inventory."
        )
        return True

    def command_teleport(
        self, sender: Player, signature: CommandOD, tag_arg: str, x_arg: str, y_arg: str
    ):
        actor: Player | None = self.get_actor(sender, tag_arg, signature)
        if actor is None:
            return False
        x = self.get_number(x_arg, "X")
        if x is None:
            return False
        y = self.get_number(y_arg, "Y")
        if y is None:
            return False
        new = pygame.Vector2(x, -y)
        actor.pos = new
        actor.pos_when_terminal_vel = new
        if actor.pet is not None:
            actor.pet.pos = new
            actor.pet.hitbox.center = new
        god.server.server_chat_message(f"Teleported {actor.name} to X: {x} Y: {y}.")
        return True

    def command_seed(self, _sender: Player, _signature: CommandOD):
        info = "\nWorld seeds:\n"
        for name, seed in god.world.seeds.items():
            if isinstance(seed, int):
                seed_info = seed
            else:
                seed_info = f"[X: {seed[0]} Y: {seed[1]}]"
            info += f"  {name}: {seed_info}\n"
        info = info.removesuffix("\n")
        god.server.server_chat_message(info)

    def command_kick(self, sender: Player, signature: CommandOD, tag_arg: str):
        actor: Player | None = self.get_actor(sender, tag_arg, signature)
        if actor is None:
            return False
        god.server.connection.put_mail(constants.MAIL_DISCONNECT, actor.client.id, {})
        god.server.server_chat_message(
            f"Kicked out {actor.name}.", constants.CHAT_MESSAGE_ANNOUNCEMENT
        )
        return True

    def command_hello(self, sender: Player, signature: CommandOD, *optional):
        if len(optional) > 0:
            actor = self.get_actor(sender, optional[0], signature)
            if actor is None:
                return False
            god.server.server_chat_message(f"Hello, {actor.name}.")
        else:
            god.server.server_chat_message("Hello!")
        return True

    def command_health(
        self,
        sender: Player,
        signature: CommandOD,
        mode_arg: str,
        tag_arg: str,
        amount_arg: str,
    ):
        actor: Player | None = self.get_actor(sender, tag_arg, signature, "Second")
        if actor is None:
            return False
        if mode_arg not in ("add", "remove"):
            return self.fail(
                f"Health mode must be either of 'add' or 'remove', not '{mode_arg}'."
            )
        amount = self.get_number(amount_arg, "Amount")
        if amount <= 0:
            return self.fail("Amount argument must be greater than 0.")
        modifier = 1
        if mode_arg == "add":
            modifier = -1
        elif mode_arg == "remove":
            modifier = 1
        actor.modify_health(amount * modifier)
        god.server.server_chat_message(
            f"{actor.name}'s health was set to {actor.health}."
        )
        return True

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

    def get_actor(
        self, sender: Player, tag_arg: str, signature: CommandOD, arg_name="First"
    ):
        if not tag_arg.startswith("@"):
            self.fail(
                f"{arg_name} argument must be '@self' or an existing player tag (starting with '@')."
            )
            return None
        tag_name = tag_arg[1:]
        if tag_name == constants.SELF_TAG:
            return sender
        else:
            for player in god.world.players.values():
                if player.name == tag_name:
                    if signature.admin and player is not sender:
                        if sender.admin_status == constants.SELF_ADMIN:
                            self.fail(
                                f"{sender.name} (self administrator) can't execute administrator commands targeting other players."
                            )
                            return None
                        elif (
                            sender.admin_status == constants.SELF_AND_BELOW_ADMIN
                            and player.admin_status != constants.NOT_ADMIN
                        ):
                            self.fail(
                                f"{sender.name} (self & non-admins administrator) can't execute administrator commands targeting other administrators."
                            )
                            return None
                        elif (
                            sender.admin_status == constants.FULL_ADMIN
                            and player.admin_status == constants.MAIN_ADMIN
                        ):
                            self.fail(
                                f"{sender.name} (full administrator) can't execute administrator commands targeting main administrators."
                            )
                            return None
                    return player
            self.fail(f"Player '{tag_name}' does not exist.")
        return None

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
        total_argcount = argcount + len(signature.optional_args)
        if signature.admin and sender.admin_status == constants.NOT_ADMIN:
            return self.fail(
                f"Command '{command_name}' requires administrator priviledges."
            )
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
