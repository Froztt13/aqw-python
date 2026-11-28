from abc import abstractmethod
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class StatementBase(BaseCommand):
    """Base class for Grimoire conditional statement commands.

    If `evaluate(bot, cmd)` returns False, the next command in `bot.cmds` is skipped
    (`bot.index += 1`).
    """

    skip_delay = True

    def __init__(self, value1: str = "", value2: str = ""):
        self.value1 = "" if value1 is None else str(value1)
        self.value2 = "" if value2 is None else str(value2)

    def v1(self, bot: Bot) -> str:
        return bot.resolve_vars(self.value1)

    def v2(self, bot: Bot) -> str:
        return bot.resolve_vars(self.value2)

    @staticmethod
    def to_int(raw: str, default: int = 0) -> int:
        try:
            return int(str(raw).strip())
        except (TypeError, ValueError):
            return default

    @abstractmethod
    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        raise NotImplementedError

    async def execute(self, bot: Bot, cmd: Command):
        if not self.evaluate(bot, cmd):
            bot.index += 1
