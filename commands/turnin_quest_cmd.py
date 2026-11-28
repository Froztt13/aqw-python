import asyncio
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class TurnInQuestCmd(BaseCommand):
    def __init__(
        self,
        quest_id: int,
        item_id: int = -1,
        turn_in_count: int = 1,
        complete_try: int = 1,
        re_accept: bool = False,
        in_blank: bool = False,
    ):
        self.quest_id = quest_id
        self.item_id = item_id
        self.turn_in_count = turn_in_count
        self.complete_try = complete_try
        self.re_accept = re_accept
        self.in_blank = in_blank

    async def execute(self, bot: Bot, cmd: Command):
        if getattr(bot, "exit_combat_before_quest", True):
            await bot.ensure_leave_from_combat(sleep_ms=1000)

        if self.in_blank:
            bot.jump_cell("Enter", "Spawn")
            await asyncio.sleep(0.5)

        if self.complete_try <= -1:
            # Max turn-ins while quest can complete (cap at 50 to avoid runaway loops)
            attempts = 0
            while bot.can_turn_in_quest(self.quest_id) and attempts < 50 and cmd.is_still_connected():
                bot.turn_in_quest(self.quest_id, self.item_id, self.turn_in_count)
                await asyncio.sleep(0.6)
                attempts += 1
            if attempts == 0:
                bot.turn_in_quest(self.quest_id, self.item_id, self.turn_in_count)
        else:
            tries = max(1, int(self.complete_try))
            for _ in range(tries):
                bot.turn_in_quest(self.quest_id, self.item_id, self.turn_in_count)
                if tries > 1:
                    await asyncio.sleep(0.6)

        if self.re_accept:
            await asyncio.sleep(0.8)
            bot.accept_quest(self.quest_id)

    def to_string(self):
        return f"Turn in quest : {self.quest_id}^{self.item_id}"
