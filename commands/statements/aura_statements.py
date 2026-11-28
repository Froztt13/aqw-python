import asyncio
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand
from ._base import StatementBase


class PlayerAuraEqualsCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        val = bot.player.get_aura_val(True, self.v1(bot))
        return val == self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"Player aura equals: {self.value1}, {self.value2}"


class PlayerAuraGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        val = bot.player.get_aura_val(True, self.v1(bot))
        return val > self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"Player aura greater than: {self.value1}, {self.value2}"


class PlayerAuraLessThanCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        val = bot.player.get_aura_val(True, self.v1(bot))
        return val < self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"Player aura less than: {self.value1}, {self.value2}"


class TargetAuraEqualsCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        val = bot.player.get_aura_val(False, self.v1(bot))
        return val == self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"Target aura equals: {self.value1}, {self.value2}"


class TargetAuraGreaterThanCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        val = bot.player.get_aura_val(False, self.v1(bot))
        return val > self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"Target aura greater than: {self.value1}, {self.value2}"


class TargetAuraLessThanCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "0"):
        super().__init__(value1, value2)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        val = bot.player.get_aura_val(False, self.v1(bot))
        return val < self.to_int(self.v2(bot), 0)

    def to_string(self):
        return f"Target aura less than: {self.value1}, {self.value2}"


class TargetAuraDurationCmd(StatementBase):
    def __init__(self, value1: str = "", value2: str = "0", target_id: int = 0):
        super().__init__(value1, value2)
        self.target_id = int(target_id)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        aura_name = self.v1(bot)
        target_ms = self.to_int(self.v2(bot), 0)
        mon = None
        for m in bot.monsters:
            if str(m.mon_map_id) == str(self.target_id):
                mon = m
                break
        if mon is None:
            return False
        aura = mon.getAura(aura_name)
        if aura is None:
            return False
        rem = aura.remaining_ms()
        return 0 < rem <= target_ms

    def to_string(self):
        if self.target_id == 0:
            return "Monster (ID) Aura duration is less than ... ms"
        return f"Aura '{self.value1}' on [id.{self.target_id}]: < {self.value2}ms"


class SpecialAnimsCmd(BaseCommand):
    skip_delay = True

    def __init__(self, value1: str = "", value2: str = ""):
        self.value1 = value1 or ""
        self.value2 = value2 or ""

    async def execute(self, bot: Bot, cmd: Command):
        raw = bot.resolve_vars(self.value1).lower()
        terms = [t.strip() for t in raw.split(",") if t.strip()]
        last_msg = str(getattr(bot, "last_animation_msg", "") or "").lower()
        matched = bool(last_msg) and any(t in last_msg for t in terms)

        skill_idx = bot.resolve_vars(self.value2).strip() if self.value2 else ""
        if skill_idx:
            if matched:
                await cmd.wait_use_skill(int(skill_idx), "*")
                bot.last_animation_msg = ""
        else:
            if not matched:
                bot.index += 1
            else:
                bot.last_animation_msg = ""

    def to_string(self):
        suffix = f" | Skill: {self.value2}" if self.value2 else ""
        return f"Special Anims: {self.value1}{suffix}"


class DelayedAnimsCmd(BaseCommand):
    skip_delay = True

    def __init__(
        self,
        value1: str = "",
        value2: str = "",
        delay_preskill: int = 0,
        target: str = "*",
    ):
        self.value1 = value1 or ""
        self.value2 = value2 or ""
        self.delay_preskill = int(delay_preskill)
        self.target = target or "*"
        self._pending: asyncio.Task | None = None

    async def execute(self, bot: Bot, cmd: Command):
        raw = bot.resolve_vars(self.value1).lower()
        terms = [t.strip() for t in raw.split(",") if t.strip()]
        last_msg = str(getattr(bot, "last_animation_msg", "") or "").lower()
        last_auras = getattr(bot, "last_aura_msgs", [])

        matched = bool(last_msg) and any(t in last_msg for t in terms)
        aura_match = any(any(a in t for a in last_auras) for t in terms)
        skill_idx = bot.resolve_vars(self.value2).strip() if self.value2 else ""

        if skill_idx and (matched or aura_match):
            if self._pending and not self._pending.done():
                return

            async def _delayed():
                try:
                    await asyncio.sleep(max(0, self.delay_preskill) / 1000)
                    bot.is_gbot_paused = True
                    await cmd.wait_use_skill(int(skill_idx), self.target)
                finally:
                    bot.is_gbot_paused = False
                    self._pending = None

            self._pending = asyncio.create_task(_delayed())
            if aura_match:
                bot.last_aura_msgs.clear()
            if matched:
                bot.last_animation_msg = ""

    def to_string(self):
        suffix = f" | Skill: {self.value2}" if self.value2 else ""
        return f"Delay {self.delay_preskill}ms when msg: {self.value1}{suffix}"
