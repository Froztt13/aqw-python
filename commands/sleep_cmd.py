import asyncio
from typing import Union
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class SleepCmd(BaseCommand):
    skip_delay = True

    def __init__(self, milliseconds: Union[int, str]):
        self.milliseconds = milliseconds

    async def execute(self, bot: Bot, cmd: Command):
        ms_str = bot.resolve_vars(str(self.milliseconds))
        try:
            ms = int(ms_str)
        except ValueError:
            ms = 1000
        await asyncio.sleep(max(0, ms) / 1000)

    def to_string(self):
        return f"Sleep {self.milliseconds}ms"
