from core.bot import Bot
from core.command import Command
from ._base import StatementBase


class CellIsCmd(StatementBase):
    def __init__(self, value1: str = ""):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return self.v1(bot).lower() == str(bot.player.CELL or "").lower()

    def to_string(self):
        return f"Cell is: {self.value1}"


class CellIsNotCmd(StatementBase):
    def __init__(self, value1: str = ""):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return self.v1(bot).lower() != str(bot.player.CELL or "").lower()

    def to_string(self):
        return f"Cell is not: {self.value1}"


class MonsterHealthGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "*", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        hp = cmd.get_monster_hp(self.v1(bot))
        return hp >= self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"{self.value1 or 'Monster'}'s HP greater than: {self.value2}"


class MonsterHealthLessThanCmd(StatementBase):
    def __init__(self, value1: str = "*", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        hp = cmd.get_monster_hp(self.v1(bot))
        return hp <= self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"{self.value1 or 'Monster'}'s HP less than: {self.value2}"


class MonsterInRoomCmd(StatementBase):
    def __init__(self, value1: str = "*"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return cmd.is_monster_available(self.v1(bot))

    def to_string(self):
        return f"Monster is in room: {self.value1}"


class MonsterNotInRoomCmd(StatementBase):
    def __init__(self, value1: str = "*"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return not cmd.is_monster_available(self.v1(bot))

    def to_string(self):
        return f"Monster is not in room: {self.value1}"


class MonstersGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return cmd.get_visible_monsters_count() > self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Monster count is greater than: {self.value1}"


class MonstersLessThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return cmd.get_visible_monsters_count() < self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Monster count is less than: {self.value1}"


class TargetHealthBetweenCmd(StatementBase):
    def __init__(self, value1: str = "0,100", value2: str = "false"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        if not bot.player.has_target():
            return self.v2(bot).lower() != "false"
        raw = self.v1(bot)
        if "," not in raw:
            return False
        parts = raw.split(",", 1)
        lo = self.to_int(parts[0], 0)
        hi = self.to_int(parts[1], 0)
        hp = bot.player.get_target_hp()
        return lo < hp < hi

    def to_string(self):
        return f"Target health between: {self.value1}"


class TargetHealthGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "0", value2: str = "false"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        if not bot.player.has_target():
            return self.v2(bot).lower() != "false"
        return bot.player.get_target_hp() >= self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Target health greater than: {self.value1}"


class TargetHealthLessThanCmd(StatementBase):
    def __init__(self, value1: str = "0", value2: str = "false"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        if not bot.player.has_target():
            return self.v2(bot).lower() != "false"
        return bot.player.get_target_hp() <= self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Target health less than: {self.value1}"
