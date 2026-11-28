from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class KillCmd(BaseCommand):
    def __init__(
        self,
        monsterName: str = "*",
        kill_priority: str = "",
        anti_counter: bool = False,
    ):
        self.monsterName = monsterName
        self.kill_priority = kill_priority
        self.anti_counter = anti_counter

    async def execute(self, bot: Bot, cmd: Command):
        await cmd.kill_monster(
            monster=self.monsterName,
            kill_priority=self.kill_priority,
            anti_counter=self.anti_counter,
        )

    def to_string(self):
        return f"Kill : {self.monsterName}"
