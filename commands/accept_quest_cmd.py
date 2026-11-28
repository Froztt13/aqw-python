import asyncio
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class AcceptQuestCmd(BaseCommand):
    def __init__(self, quest_id: int, ghost_accept: bool = False):
        self.quest_id = quest_id
        self.ghost_accept = ghost_accept

    async def execute(self, bot: Bot, cmd: Command):
        if self.ghost_accept:
            bot.accept_quest(self.quest_id)
            await asyncio.sleep(0.6)
            return

        # Skip if already tracked and non-repeatable completed, or retry twice like CmdAcceptQuest
        if self.quest_id in getattr(bot, "one_time_questid", []):
            return

        for _ in range(2):
            if not cmd.quest_not_in_progress(self.quest_id):
                break
            bot.accept_quest(self.quest_id)
            await asyncio.sleep(0.6)

    def to_string(self):
        prefix = "Ghost Accept" if self.ghost_accept else "Accept quest"
        return f"{prefix} : {self.quest_id}"
