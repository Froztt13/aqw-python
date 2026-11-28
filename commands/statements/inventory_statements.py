from core.bot import Bot
from core.command import Command
from ._base import StatementBase


class NotInInvCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "1"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return not bot.player.isInInventory(self.v1(bot), self.v2(bot), ">=", isTemp=False)[0]

    def to_string(self):
        return f"Item is not in inventory: {self.value1}, {self.value2}"


class NotInBankCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "1"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return not bot.player.isInBank(self.v1(bot), self.v2(bot), ">=")[0]

    def to_string(self):
        return f"Item is not in bank: {self.value1}, {self.value2}"


class InBankOrInventCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "1"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        name = self.v1(bot)
        qty = self.v2(bot)
        return (
            bot.player.isInBank(name, qty, ">=")[0]
            or bot.player.isInInventory(name, qty, ">=", isTemp=False)[0]
        )

    def to_string(self):
        return f"Is in bank or invent: {self.value1}, {self.value2}"


class NotInBankAndInventCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "1"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        name = self.v1(bot)
        qty = self.v2(bot)
        in_bank = bot.player.isInBank(name, qty, ">=")[0]
        in_inv = bot.player.isInInventory(name, qty, ">=", isTemp=False)[0]
        return not in_bank and not in_inv

    def to_string(self):
        return f"Is not in bank and invent: {self.value1}, {self.value2}"


class InTempCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "1"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bot.player.isInInventory(self.v1(bot), self.v2(bot), ">=", isTemp=True)[0]

    def to_string(self):
        return f"Is in temp inventory: {self.value1}, {self.value2}"


class NotInTempCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "1"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return not bot.player.isInInventory(self.v1(bot), self.v2(bot), ">=", isTemp=True)[0]

    def to_string(self):
        return f"Item is not in temp inventory: {self.value1}, {self.value2}"


class InHouseCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "1"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bot.player.isInHouse(self.v1(bot), self.v2(bot), ">=")[0]

    def to_string(self):
        return f"Is in house: {self.value1}, {self.value2}"


class NotInHouseCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "1"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return not bot.player.isInHouse(self.v1(bot), self.v2(bot), ">=")[0]

    def to_string(self):
        return f"Item is not in house: {self.value1}, {self.value2}"


class IsMaxStackCmd(StatementBase):
    def __init__(self, value1: str = ""):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bot.player.isMaxInInventory(self.v1(bot))

    def to_string(self):
        return f"Is maxed out: {self.value1}"


class IsNotMaxStackCmd(StatementBase):
    def __init__(self, value1: str = ""):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return not bot.player.isMaxInInventory(self.v1(bot))

    def to_string(self):
        return f"Is not maxed out: {self.value1}"


class ItemPickupableCmd(StatementBase):
    def __init__(self, value1: str = ""):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return cmd.is_item_dropped(self.v1(bot))

    def to_string(self):
        return f"Item has dropped: {self.value1}"


class ItemNotPickupableCmd(StatementBase):
    def __init__(self, value1: str = ""):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return not cmd.is_item_dropped(self.v1(bot))

    def to_string(self):
        return f"Item has not dropped: {self.value1}"


class ListInInvCmd(StatementBase):
    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        items = getattr(bot, "items_list", [])
        return all(bot.player.isInInventory(x, 1, ">=", isTemp=False)[0] for x in items)

    def to_string(self):
        return "All in List is in inventory"
