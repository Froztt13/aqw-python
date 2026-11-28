from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class UseSkillCmd(BaseCommand):
    skip_delay = True

    def __init__(
        self,
        index: int = 0,
        target_monsters: str = "*",
        hunt: bool = False,
        wait: bool = False,
        force: bool = False,
    ):
        self.index = index
        self.target_monsters = target_monsters
        self.hunt = hunt
        self.wait = wait
        self.force = force

    def createSkill(self, index: int, target_monsters: str = "*"):
        self.index = index
        if target_monsters != "*":
            self.target_monsters = target_monsters
        return UseSkillCmd(index, self.target_monsters)

    async def execute(self, bot: Bot, cmd: Command):
        if getattr(bot, "skip_attack", False):
            await cmd.cancel_target()
            return
        target = bot.resolve_vars(self.target_monsters)
        slot = int(self.index)
        if self.wait:
            await cmd.wait_use_skill(slot, target)
        else:
            await cmd.use_skill(slot, target, self.hunt)

    def to_string(self):
        return None
