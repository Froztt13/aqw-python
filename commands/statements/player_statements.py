from core.bot import Bot
from core.command import Command
from ._base import StatementBase


class FactionRankGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "1"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        rank = bot.player.getFactionRank(self.v1(bot))
        target = self.to_int(self.v2(bot), 0)
        return rank >= target

    def to_string(self):
        return f"{self.value1} Rank is greater than: {self.value2}"


class FactionRankLessThanCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "1"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        rank = bot.player.getFactionRank(self.v1(bot))
        target = self.to_int(self.v2(bot), 0)
        return rank < target

    def to_string(self):
        return f"{self.value1} Rank is less than: {self.value2}"


class GoldGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bot.player.GOLD > self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Gold is greater than: {self.value1}"


class GoldLessThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bot.player.GOLD < self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Gold is less than: {self.value1}"


class HasTargetCmd(StatementBase):
    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bot.player.has_target()

    def to_string(self):
        return "Is has target"


class NotHasTargetCmd(StatementBase):
    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return not bot.player.has_target()

    def to_string(self):
        return "Is not has target"


class HealthGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        raw = self.v1(bot)
        hp = bot.player.CURRENT_HP
        if "%" in raw:
            target_pct = self.to_int(raw.rstrip("%"), 0)
            current_pct = (hp * 100) // max(1, bot.player.MAX_HP)
            return current_pct > target_pct
        return hp > self.to_int(raw, 0)

    def to_string(self):
        return f"Health is greater than: {self.value1}"


class HealthLessThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        raw = self.v1(bot)
        hp = bot.player.CURRENT_HP
        if "%" in raw:
            target_pct = self.to_int(raw.rstrip("%"), 0)
            current_pct = (hp * 100) // max(1, bot.player.MAX_HP)
            return current_pct <= target_pct
        return hp <= self.to_int(raw, 0)

    def to_string(self):
        return f"Health is less than: {self.value1}"


class InCombatCmd(StatementBase):
    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bool(bot.player.IS_IN_COMBAT)

    def to_string(self):
        return "Is in combat"


class NotInCombatCmd(StatementBase):
    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return not bool(bot.player.IS_IN_COMBAT)

    def to_string(self):
        return "Is not in combat"


class LevelGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "1"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bot.player.LEVEL >= self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Level is greater than: {self.value1}"


class LevelIsCmd(StatementBase):
    def __init__(self, value1: str = "1"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bot.player.LEVEL == self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Level is: {self.value1}"


class LevelLessThanCmd(StatementBase):
    def __init__(self, value1: str = "1"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bot.player.LEVEL < self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Level is less than: {self.value1}"


class ManaGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bot.player.MANA > self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Mana is greater than: {self.value1}"


class ManaLessThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return bot.player.MANA < self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Mana is less than: {self.value1}"


class NameEqualsCmd(StatementBase):
    def __init__(self, value1: str = ""):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        user = bot.player.USER or bot.username
        return self.v1(bot).lower() == user.lower()

    def to_string(self):
        return f"Player name equals: {self.value1}"


class PlayerHpGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "50"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        player = cmd.get_player_in_map(self.v1(bot))
        if not player or player.int_hp_max <= 0:
            return False
        pct = (player.int_hp / player.int_hp_max) * 100
        return pct > self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"{self.value1}'s HP greater than: {self.value2}%"


class PlayerHpLessThanCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "50"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        player = cmd.get_player_in_map(self.v1(bot))
        if not player or player.int_hp_max <= 0:
            return False
        pct = (player.int_hp / player.int_hp_max) * 100
        return pct < self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"{self.value1}'s HP less than: {self.value2}%"


class PlayerInMyCellGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return cmd.get_players_in_cell_count() > self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Player count greater than [cell]: {self.value1}"


class PlayerInMyCellLessThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return cmd.get_players_in_cell_count() < self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Player count is less than [cell]: {self.value1}"


class PlayerInRoomCmd(StatementBase):
    def __init__(self, value1: str = ""):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        target = self.v1(bot).lower()
        return any(p.str_username.lower() == target for p in bot.player_in_area)

    def to_string(self):
        return f"Player is in room: {self.value1}"


class PlayerNotInRoomCmd(StatementBase):
    def __init__(self, value1: str = ""):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        target = self.v1(bot).lower()
        return not any(p.str_username.lower() == target for p in bot.player_in_area)

    def to_string(self):
        return f"Player is not in room: {self.value1}"


class PlayerIsInCellCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = ""):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return cmd.is_player_in_cell(self.v1(bot), self.v2(bot))

    def to_string(self):
        return f"Player is in cell: {self.value1}"


class PlayerIsNotInCellCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = ""):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return not cmd.is_player_in_cell(self.v1(bot), self.v2(bot))

    def to_string(self):
        return f"Player is not in cell: {self.value1}"


class PlayerIsInMyCellCmd(StatementBase):
    def __init__(self, value1: str = ""):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return cmd.is_player_in_cell(self.v1(bot), bot.player.CELL)

    def to_string(self):
        return f"Player is in my cell: {self.value1}"


class PlayerIsNotInMyCellCmd(StatementBase):
    def __init__(self, value1: str = ""):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return not cmd.is_player_in_cell(self.v1(bot), bot.player.CELL)

    def to_string(self):
        return f"Player is not in my cell: {self.value1}"


class PlayersGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return len(bot.player_in_area) > self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Player count is greater than: {self.value1}"


class PlayersLessThanCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        return len(bot.player_in_area) < self.to_int(self.v1(bot), 0)

    def to_string(self):
        return f"Player count is less than: {self.value1}"
