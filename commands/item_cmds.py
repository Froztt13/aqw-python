import json
import os
from colorama import Fore
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class BankSwapCmd(BaseCommand):
    def __init__(self, bank_item_name: str, inventory_item_name: str):
        self.bank_item_name = bank_item_name
        self.inventory_item_name = inventory_item_name

    async def execute(self, bot: Bot, cmd: Command):
        bank_name = bot.resolve_vars(self.bank_item_name)
        inv_name = bot.resolve_vars(self.inventory_item_name)
        await cmd.bank_swap(bank_name, inv_name)

    def to_string(self):
        return f"Bank swap {{{self.bank_item_name}, {self.inventory_item_name}}}"


class BankTransferCmd(BaseCommand):
    def __init__(self, item_name: str, transfer_from_bank: bool = True):
        self.item_name = item_name
        self.transfer_from_bank = transfer_from_bank

    async def execute(self, bot: Bot, cmd: Command):
        name = bot.resolve_vars(self.item_name)
        await bot.ensure_leave_from_combat(sleep_ms=2000)
        if self.transfer_from_bank:
            await cmd.bank_to_inv(name)
        else:
            await cmd.inv_to_bank(name)

    def to_string(self):
        prefix = "Bank -> Inv" if self.transfer_from_bank else "Inv -> Bank"
        return f"{prefix}: {self.item_name}"


class BuyBackCmd(BaseCommand):
    def __init__(self, item_name: str, page_number_cap: int = 1):
        self.item_name = item_name
        self.page_number_cap = page_number_cap

    async def execute(self, bot: Bot, cmd: Command):
        name = bot.resolve_vars(self.item_name)
        if bot.player.isInInventory(name, 1, ">=")[0]:
            return
        print(
            Fore.YELLOW
            + f"[CmdBuyBack] '{name}' buyback via account.aq.com web portal is not automated in headless mode (requires web session/captcha)."
            + Fore.RESET
        )

    def to_string(self):
        return f"Buy back: {self.item_name}"


class BuyFastCmd(BaseCommand):
    def __init__(self, item_name: str, qty: int = 1):
        self.item_name = item_name
        self.qty = qty

    async def execute(self, bot: Bot, cmd: Command):
        name = bot.resolve_vars(self.item_name)
        await bot.ensure_leave_from_combat(sleep_ms=2000)
        await cmd.buy_fast(name, self.qty)

    def to_string(self):
        return f"Buy item fast [{self.qty}x] : {self.item_name}"


class EquipSetCmd(BaseCommand):
    def __init__(self, item_name: str):
        self.item_name = item_name

    async def execute(self, bot: Bot, cmd: Command):
        path = bot.resolve_vars(self.item_name)
        if not os.path.exists(path):
            print(Fore.YELLOW + f"[CmdEquipSet] Set file not found: {path}" + Fore.RESET)
            return
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        items = data.get("Set", {})
        if isinstance(items, dict) and "$values" in items:
            items = items["$values"]
        if isinstance(items, dict):
            items = list(items.values())
        for obj in items or []:
            name = obj.get("Name") or obj.get("sName") if isinstance(obj, dict) else str(obj)
            if name:
                await cmd.equip_item(name)

    def to_string(self):
        return f"Equip Set: {self.item_name}"


class GetDropCmd(BaseCommand):
    def __init__(self, item_name: str):
        self.item_name = item_name

    async def execute(self, bot: Bot, cmd: Command):
        name = bot.resolve_vars(self.item_name)
        await cmd.get_drop_by_name(name)

    def to_string(self):
        return f"Get drop: {self.item_name}"


class LoadShopCmd(BaseCommand):
    def __init__(self, shop_id: int):
        self.shop_id = shop_id

    async def execute(self, bot: Bot, cmd: Command):
        await cmd.ensure_load_shop(self.shop_id)

    def to_string(self):
        return f"Load Shop: {self.shop_id}"


class LoadTravelCmd(BaseCommand):
    def __init__(self, shop_id: int):
        self.shop_id = shop_id

    async def execute(self, bot: Bot, cmd: Command):
        await cmd.load_shop(self.shop_id)

    def to_string(self):
        return f"Load Travel Shop: {self.shop_id}"


class WhitelistCmd(BaseCommand):
    skip_delay = True

    def __init__(self, state: str = "Add", item_name: str = ""):
        self.state = str(state)
        self.item_name = item_name

    async def execute(self, bot: Bot, cmd: Command):
        name = bot.resolve_vars(self.item_name)
        st = self.state.strip().lower()
        if st in ("0", "on"):
            bot.enable_pickup = True
        elif st in ("1", "off"):
            bot.enable_pickup = False
        elif st in ("2", "toggle"):
            bot.enable_pickup = not bot.enable_pickup
        elif st in ("3", "add"):
            if name and name not in bot.items_drop_whitelist:
                bot.items_drop_whitelist.append(name)
        elif st in ("4", "remove"):
            bot.items_drop_whitelist = [x for x in bot.items_drop_whitelist if x.lower() != name.lower()]

    def to_string(self):
        return f"Whitelist {self.state}: {self.item_name}"
