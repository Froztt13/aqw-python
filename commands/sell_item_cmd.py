from typing import Union
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class SellItemCmd(BaseCommand):
    def __init__(self, item_name: str, qty: Union[int, str] = 1):
        self.item_name = item_name
        self.qty = qty

    async def execute(self, bot: Bot, cmd: Command):
        name = bot.resolve_vars(self.item_name)
        qty_str = bot.resolve_vars(str(self.qty))
        try:
            qty_val = int(qty_str)
        except ValueError:
            qty_val = 1
        await cmd.sell_item(name, qty_val)

    def to_string(self):
        return f"Sell : {self.item_name} x{self.qty}"
