import asyncio
from colorama import Fore
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class StopBotCmd(BaseCommand):
    def __init__(self, msg: str = "", keep_lagkiller: bool = False, bank_on_stop: bool = False):
        self.msg = msg
        self.keep_lagkiller = keep_lagkiller
        self.bank_on_stop = bank_on_stop

    async def execute(self, bot: Bot, cmd: Command):
        if self.bank_on_stop or getattr(bot, "bank_on_stop", False):
            items_wl = {x.lower() for x in getattr(bot, "items_list", [])}
            for item in list(bot.player.INVENTORY):
                if (
                    not item.is_equipped
                    and item.is_acs
                    and item.s_es != "ar"
                    and item.item_name.lower() != "treasure potion"
                    and (not items_wl or item.item_name.lower() in items_wl)
                ):
                    await cmd.inv_to_bank(item.s_name or item.item_name)
                    await asyncio.sleep(0.07)
        if self.msg:
            print(Fore.RED + self.msg + Fore.RESET)
        bot.stop_bot(user_triggered=True)

    def to_string(self):
        return "Stop bot"
