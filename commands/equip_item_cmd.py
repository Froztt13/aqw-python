from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand
from model.inventory import ScrollType
from core.utils import normalize


class EquipItemCmd(BaseCommand):
    def __init__(self, item_name: str, safe: bool = True):
        self.item_name = item_name
        self.safe = safe

    async def execute(self, bot: Bot, cmd: Command):
        raw = bot.resolve_vars(self.item_name).strip()
        if not raw:
            return

        # 1. Try direct item match in inventory or bank
        target_norm = normalize(raw)
        inv_item = bot.player.get_item_inventory(raw)
        if inv_item:
            if inv_item.s_type == "Item":
                await cmd.equip_scroll(inv_item.s_name or raw, ScrollType.SCROLL)
                return
            await cmd.equip_item(raw)
            return

        if bot.player.get_item_bank(raw):
            await cmd.equip_item(raw)
            return

        # 2. Try Forge / enhancement name or raw EnhID (Grimoire CmdEquip supports this)
        from model import enhancement as enh
        if raw.isdigit() or enh.find(raw):
            if await cmd.equip_enhancement(raw):
                return

        # 3. Fallback normal equip
        await cmd.equip_item(raw)

    def to_string(self):
        return f"Equip item : {self.item_name}"
