from colorama import Fore
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class IsInInvCmd(BaseCommand):
    skip_delay = True

    def __init__(self, itemName: str, itemQty: int = 1, operator: str = ">=", isTemp: bool = False):
        self.itemName = itemName
        self.itemQty = itemQty
        self.operator = operator
        self.isTemp = isTemp
        self.inInv = [False, 0]

    async def execute(self, bot: Bot, cmd: Command):
        name = bot.resolve_vars(self.itemName)
        qty_raw = bot.resolve_vars(str(self.itemQty))
        self.inInv = bot.player.isInInventory(name, qty_raw, self.operator, self.isTemp)
        if not self.inInv[0]:
            bot.index += 1

    def to_string(self):
        return f"Is in inv : {'[Temp]' * self.isTemp} {self.itemName} " + Fore.YELLOW + f"{self.inInv[1]} {self.operator} {self.itemQty}" + Fore.RESET
