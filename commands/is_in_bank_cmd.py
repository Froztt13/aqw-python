from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class IsInBankCmd(BaseCommand):
    skip_delay = True

    def __init__(self, itemName: str, itemQty: int = 1, operator: str = ">="):
        self.itemName = itemName
        self.itemQty = itemQty
        self.operator = operator
        self.inBank = [False, 0]

    async def execute(self, bot: Bot, cmd: Command):
        name = bot.resolve_vars(self.itemName)
        qty_raw = bot.resolve_vars(str(self.itemQty))
        self.inBank = bot.player.isInBank(name, qty_raw, self.operator)
        if not self.inBank[0]:
            bot.index += 1

    def to_string(self):
        return f"Is in bank : {self.itemName} {self.inBank[1]} {self.operator} {self.itemQty} "
