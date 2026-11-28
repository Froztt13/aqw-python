from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class BuyItemCmd(BaseCommand):
    def __init__(
        self,
        item_name: str = "",
        shop_id: int = 0,
        qty: int = 1,
        by_id: bool = False,
        item_id: int = 0,
        shop_item_id: int = 0,
    ):
        self.item_name = item_name
        self.shop_id = shop_id
        self.qty = qty
        self.by_id = by_id
        self.item_id = item_id
        self.shop_item_id = shop_item_id

    async def execute(self, bot: Bot, cmd: Command):
        name = bot.resolve_vars(self.item_name)
        await cmd.buy_item(
            shop_id=self.shop_id,
            item_name=name,
            qty=self.qty,
            by_id=self.by_id,
            item_id=self.item_id,
            shop_item_id=self.shop_item_id,
        )

    def to_string(self):
        if self.by_id:
            return f"Buy [{self.qty}x] : {self.item_id}:{self.shop_item_id}"
        return f"Buy : {self.item_name}"
