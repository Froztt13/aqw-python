from core.bot import Bot
from core.command import Command
from model.inventory import ItemType
from ._base import StatementBase


class IntEqualIntCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = ""):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        k1 = self.v1(bot)
        k2 = self.v2(bot)
        return bot.temp_ints.get(k1, 0) == bot.temp_ints.get(k2, 0)

    def to_string(self):
        return f"{self.value1} == {self.value2} (Int)"


class IntNotEqualIntCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = ""):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        k1 = self.v1(bot)
        k2 = self.v2(bot)
        return bot.temp_ints.get(k1, 0) != bot.temp_ints.get(k2, 0)

    def to_string(self):
        return f"{self.value1} != {self.value2} (Int)"


class IntGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        k1 = self.v1(bot)
        return bot.temp_ints.get(k1, 0) >= self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"{self.value1} >= {self.value2}"


class IntLessThanCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        k1 = self.v1(bot)
        return bot.temp_ints.get(k1, 0) <= self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"{self.value1} <= {self.value2}"


class IntIsCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        k1 = self.v1(bot)
        return bot.temp_ints.get(k1, 0) == self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"{self.value1} == {self.value2} (Value)"


class IntIsNotCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        k1 = self.v1(bot)
        return bot.temp_ints.get(k1, 0) != self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"{self.value1} != {self.value2}"


class SetVarCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "", skip_scan: bool = False):
        super().__init__(value1, value2)
        self.skip_scan = skip_scan

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        val2 = self.value2
        if self.value1 == "{weapon}":
            eq = bot.player.get_equipped_item(ItemType.WEAPON)
            val2 = (eq.s_name or eq.item_name) if eq else "Error"
        elif self.value1 == "{class}":
            eq = bot.player.get_equipped_item(ItemType.CLASS)
            val2 = (eq.s_name or eq.item_name) if eq else ""
        elif self.value1 == "{nr10}":
            match = next(
                (i for i in bot.player.INVENTORY if i.s_es == "ar" and i.qty < 300_000),
                None,
            )
            val2 = (match.s_name or match.item_name) if match else "Error"
        elif self.value1 == "{helm}":
            eq = bot.player.get_equipped_item(ItemType.HELM)
            val2 = (eq.s_name or eq.item_name) if eq else "Error"
        elif self.value1 == "{cape}":
            eq = bot.player.get_equipped_item(ItemType.CAPE)
            val2 = (eq.s_name or eq.item_name) if eq else "Error"

        real_string = val2
        if ".qty" in real_string.lower():
            item_name = real_string.replace(".qty", "").replace(".QTY", "").strip()
            inv_item = bot.player.get_item_inventory(item_name) or bot.player.get_item_temp_inventory(item_name)
            real_string = str(inv_item.qty if inv_item else 0)
        elif "[" in real_string and not self.skip_scan:
            real_string = bot.resolve_vars(real_string)

        bot.temp_vars[self.value1] = real_string
        return True

    def to_string(self):
        return f"Variable {self.value1}: {self.value2}"


class UpdateVarCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = ""):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        if self.value1 in bot.temp_vars:
            bot.temp_vars[self.value1] = self.value2
            return True
        return False

    def to_string(self):
        return f"Update Variable {self.value1}: {self.value2}"


class VarEqualVarCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = ""):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return self.v1(bot) == self.v2(bot)

    def to_string(self):
        return f"{self.value1} == {self.value2} [Var]"


class VarNotEqualVarCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = ""):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return self.v1(bot) != self.v2(bot)

    def to_string(self):
        return f"{self.value1} != {self.value2} [Var]"
