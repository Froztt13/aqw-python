import asyncio
from datetime import datetime
from colorama import Fore
from core.bot import Bot
from core.command import Command
from templates.hunt import hunt_item

TARGET_ITEM = "Alden's Liberation Armor"
TARGET_QTY = 1

WHITELIST = [
    "Alden's Liberation Armor",
    "Champion Lynaria Armor",
    "Valen's Knightly Armor",
    "Enthralling Gem Shard",
    "Bocklin Ornament",
    "Thronekeeper's Rune",
    "Victorious' Golden Scale",
    "Monster Blood",
    "King Alteon's Armor Fragment",
    "Gold Voucher 100k"
]

# Quest IDs (Non-Member / Member)
QUEST_ENTHRALLING_NON_MEM = 10240
QUEST_ENTHRALLING_MEM = 10242

QUEST_BOCKLIN_NON_MEM = 10253
QUEST_BOCKLIN_MEM = 10255

QUEST_THRONEKEEPER_NON_MEM = 10266
QUEST_THRONEKEEPER_MEM = 10267

# Shop IDs
SHOP_CHAMPION_LYNARIA = 2576   # bocklingrove
SHOP_VALEN_KNIGHTLY = 2577     # bocklincastle
SHOP_ALDEN_LIBERATION = 2578   # bocklinsanctum
SHOP_GOLD_VOUCHER = 2617       # thelimacity

PRIVATE_ROOM = 99999
SKILL_ROTATION = [1, 2, 3, 4]  # Void Highlord / standard combat skills


def log_info(msg: str):
    print(Fore.CYAN + f"[{datetime.now().strftime('%H:%M:%S')}][AldenArmor] " + Fore.WHITE + msg + Fore.RESET)


def log_success(msg: str):
    print(Fore.GREEN + f"[{datetime.now().strftime('%H:%M:%S')}][AldenArmor] " + Fore.LIGHTGREEN_EX + msg + Fore.RESET)


def log_warning(msg: str):
    print(Fore.YELLOW + f"[{datetime.now().strftime('%H:%M:%S')}][AldenArmor] " + Fore.YELLOW + msg + Fore.RESET)


async def buy_gold_voucher_100k(cmd: Command, target_qty: int):
    """Membeli Gold Voucher 100k di thelimacity (Shop 2617) sampai target_qty tercapai."""
    current_qty = cmd.get_quant_item("Gold Voucher 100k")
    if current_qty >= target_qty:
        return

    log_info(f"Membeli Gold Voucher 100k: saat ini {current_qty}/{target_qty}...")
    if cmd.is_not_in_map("thelimacity"):
        await cmd.join_map("thelimacity", PRIVATE_ROOM)
        await cmd.sleep(1000)

    await cmd.ensure_load_shop(SHOP_GOLD_VOUCHER)
    while cmd.is_still_connected() and cmd.is_in_inventory("Gold Voucher 100k", target_qty, "<"):
        await cmd.buy_item(SHOP_GOLD_VOUCHER, "Gold Voucher 100k", 1)
        await cmd.sleep(800)

    log_success(f"Gold Voucher 100k selesai ({cmd.get_quant_item('Gold Voucher 100k')}/{target_qty})")


async def farm_enthralling_gem_shard(cmd: Command, target_qty: int):
    """
    Farming Enthralling Gem Shard hingga target_qty:
    - Quest 10240 (Non-Member) / 10242 (Member)
    - Undead's Flag (9x) di bocklingrove r8 Left
    - Wraith's Scream (6x) di bocklingrove r9 Left
    - Necromancer's Coin (1x) di bocklingrove r10 Left (Elder Necromancer)
    """
    if cmd.is_in_inventory("Enthralling Gem Shard", target_qty, ">="):
        return

    is_mem = cmd.get_player().is_member
    quest_id = QUEST_ENTHRALLING_MEM if is_mem else QUEST_ENTHRALLING_NON_MEM
    log_info(f"Farming Enthralling Gem Shard ({cmd.get_quant_item('Enthralling Gem Shard')}/{target_qty}) [Quest {quest_id}]...")

    while cmd.is_still_connected() and cmd.is_in_inventory("Enthralling Gem Shard", target_qty, "<"):
        await cmd.ensure_accept_quest(quest_id)

        # 1. Undead's Flag x9
        await hunt_item(
            cmd=cmd,
            item_name="Undead's Flag",
            item_qty=9,
            map_name="bocklingrove",
            room_number=PRIVATE_ROOM,
            cell="r8",
            pad="Left",
            monster_name="*",
            is_temp=True,
            farming_logger=True,
            skill_list=SKILL_ROTATION
        )

        # 2. Wraith's Scream x6
        await hunt_item(
            cmd=cmd,
            item_name="Wraith's Scream",
            item_qty=6,
            map_name="bocklingrove",
            room_number=PRIVATE_ROOM,
            cell="r9",
            pad="Left",
            monster_name="*",
            is_temp=True,
            farming_logger=True,
            skill_list=SKILL_ROTATION
        )

        # 3. Necromancer's Coin x1
        await hunt_item(
            cmd=cmd,
            item_name="Necromancer's Coin",
            item_qty=1,
            map_name="bocklingrove",
            room_number=PRIVATE_ROOM,
            cell="r10",
            pad="Left",
            monster_name="Elder Necromancer",
            is_temp=True,
            farming_logger=True,
            skill_list=SKILL_ROTATION
        )

        if cmd.can_turnin_quest(quest_id):
            await cmd.ensure_turn_in_quest(quest_id)
            await cmd.sleep(500)

    log_success(f"Enthralling Gem Shard tercapai ({cmd.get_quant_item('Enthralling Gem Shard')}/{target_qty})")


async def farm_bocklin_ornament(cmd: Command, target_qty: int):
    """
    Farming Bocklin Ornament hingga target_qty:
    - Quest 10253 (Non-Member) / 10255 (Member)
    - Twisted Arms (50x) di bocklincastle r8 Top
    - Wreath of Aster (25x) di bocklincastle r9 Bottom
    - Golden Anjou (1x) di bocklincastle r10 Left
    """
    if cmd.is_in_inventory("Bocklin Ornament", target_qty, ">="):
        return

    is_mem = cmd.get_player().is_member
    quest_id = QUEST_BOCKLIN_MEM if is_mem else QUEST_BOCKLIN_NON_MEM
    log_info(f"Farming Bocklin Ornament ({cmd.get_quant_item('Bocklin Ornament')}/{target_qty}) [Quest {quest_id}]...")

    while cmd.is_still_connected() and cmd.is_in_inventory("Bocklin Ornament", target_qty, "<"):
        await cmd.ensure_accept_quest(quest_id)

        # 1. Twisted Arms x50
        await hunt_item(
            cmd=cmd,
            item_name="Twisted Arms",
            item_qty=50,
            map_name="bocklincastle",
            room_number=PRIVATE_ROOM,
            cell="r8",
            pad="Top",
            monster_name="*",
            is_temp=True,
            farming_logger=True,
            skill_list=SKILL_ROTATION
        )

        # 2. Wreath of Aster x25
        await hunt_item(
            cmd=cmd,
            item_name="Wreath of Aster",
            item_qty=25,
            map_name="bocklincastle",
            room_number=PRIVATE_ROOM,
            cell="r9",
            pad="Bottom",
            monster_name="*",
            is_temp=True,
            farming_logger=True,
            skill_list=SKILL_ROTATION
        )

        # 3. Golden Anjou x1
        await hunt_item(
            cmd=cmd,
            item_name="Golden Anjou",
            item_qty=1,
            map_name="bocklincastle",
            room_number=PRIVATE_ROOM,
            cell="r10",
            pad="Left",
            monster_name="*",
            is_temp=True,
            farming_logger=True,
            skill_list=SKILL_ROTATION
        )

        if cmd.can_turnin_quest(quest_id):
            await cmd.ensure_turn_in_quest(quest_id)
            await cmd.sleep(500)

    log_success(f"Bocklin Ornament tercapai ({cmd.get_quant_item('Bocklin Ornament')}/{target_qty})")


async def farm_thronekeeper_rune(cmd: Command, target_qty: int):
    """
    Farming Thronekeeper's Rune hingga target_qty:
    - Quest 10266 (Non-Member) / 10267 (Member)
    - Black Armorial Fleur (1x) di bocklinsanctum r10 Left
    """
    if cmd.is_in_inventory("Thronekeeper's Rune", target_qty, ">="):
        return

    is_mem = cmd.get_player().is_member
    quest_id = QUEST_THRONEKEEPER_MEM if is_mem else QUEST_THRONEKEEPER_NON_MEM
    log_info(f"Farming Thronekeeper's Rune ({cmd.get_quant_item('Thronekeeper\'s Rune')}/{target_qty}) [Quest {quest_id}]...")

    while cmd.is_still_connected() and cmd.is_in_inventory("Thronekeeper's Rune", target_qty, "<"):
        await cmd.ensure_accept_quest(quest_id)

        # Black Armorial Fleur x1
        await hunt_item(
            cmd=cmd,
            item_name="Black Armorial Fleur",
            item_qty=1,
            map_name="bocklinsanctum",
            room_number=PRIVATE_ROOM,
            cell="r10",
            pad="Left",
            monster_name="*",
            is_temp=True,
            farming_logger=True,
            skill_list=SKILL_ROTATION
        )

        if cmd.can_turnin_quest(quest_id):
            await cmd.ensure_turn_in_quest(quest_id)
            await cmd.sleep(500)

    log_success(f"Thronekeeper's Rune tercapai ({cmd.get_quant_item('Thronekeeper\'s Rune')}/{target_qty})")


async def farm_king_alteon_armor_fragment(cmd: Command, target_qty: int):
    """Farming King Alteon's Armor Fragment hingga target_qty di alteonfight r2 Left."""
    if cmd.is_in_inventory("King Alteon's Armor Fragment", target_qty, ">="):
        return

    log_info(f"Farming King Alteon's Armor Fragment ({cmd.get_quant_item('King Alteon\'s Armor Fragment')}/{target_qty})...")
    await hunt_item(
        cmd=cmd,
        item_name="King Alteon's Armor Fragment",
        item_qty=target_qty,
        map_name="alteonfight",
        room_number=PRIVATE_ROOM,
        cell="r2",
        pad="Left",
        monster_name="*",
        is_temp=False,
        farming_logger=True,
        skill_list=SKILL_ROTATION
    )
    log_success("King Alteon's Armor Fragment selesai!")


async def ensure_champion_lynaria_armor(cmd: Command):
    """Membeli Champion Lynaria Armor di bocklingrove (Shop 2576)."""
    if cmd.is_in_inventory("Champion Lynaria Armor", 1, ">="):
        log_info("Champion Lynaria Armor sudah dimiliki.")
        return

    log_info("Mempersiapkan bahan untuk Champion Lynaria Armor...")
    # 1. Enthralling Gem Shard x80
    await farm_enthralling_gem_shard(cmd, 80)

    # 2. Victorious' Golden Scale x1
    if cmd.is_in_inventory("Victorious' Golden Scale", 1, "<"):
        log_info("Farming Victorious' Golden Scale di darkplane r8 Left...")
        await hunt_item(
            cmd=cmd,
            item_name="Victorious' Golden Scale",
            item_qty=1,
            map_name="darkplane",
            room_number=PRIVATE_ROOM,
            cell="r8",
            pad="Left",
            monster_name="*",
            is_temp=False,
            farming_logger=True,
            skill_list=SKILL_ROTATION
        )

    # 3. Gold Voucher 100k x8
    await buy_gold_voucher_100k(cmd, 8)

    # 4. Beli armor di bocklingrove
    log_info("Membeli Champion Lynaria Armor di bocklingrove (Shop 2576)...")
    if cmd.is_not_in_map("bocklingrove"):
        await cmd.join_map("bocklingrove", PRIVATE_ROOM)
        await cmd.sleep(1000)

    await cmd.ensure_load_shop(SHOP_CHAMPION_LYNARIA)
    await cmd.buy_item(SHOP_CHAMPION_LYNARIA, "Champion Lynaria Armor", 1)
    await cmd.sleep(1000)

    if cmd.is_in_inventory("Champion Lynaria Armor", 1, ">="):
        log_success("Champion Lynaria Armor berhasil dibeli!")


async def ensure_valen_knightly_armor(cmd: Command):
    """Membeli Valen's Knightly Armor di bocklincastle (Shop 2577)."""
    if cmd.is_in_inventory("Valen's Knightly Armor", 1, ">="):
        log_info("Valen's Knightly Armor sudah dimiliki.")
        return

    log_info("Mempersiapkan bahan untuk Valen's Knightly Armor...")
    # 1. Bocklin Ornament x60
    await farm_bocklin_ornament(cmd, 60)

    # 2. Monster Blood x1
    if cmd.is_in_inventory("Monster Blood", 1, "<"):
        log_info("Farming Monster Blood di ebondungeon r7 Left...")
        await hunt_item(
            cmd=cmd,
            item_name="Monster Blood",
            item_qty=1,
            map_name="ebondungeon",
            room_number=PRIVATE_ROOM,
            cell="r7",
            pad="Left",
            monster_name="*",
            is_temp=False,
            farming_logger=True,
            skill_list=SKILL_ROTATION
        )

    # 3. Gold Voucher 100k x8
    await buy_gold_voucher_100k(cmd, 8)

    # 4. Beli armor di bocklincastle
    log_info("Membeli Valen's Knightly Armor di bocklincastle (Shop 2577)...")
    if cmd.is_not_in_map("bocklincastle"):
        await cmd.join_map("bocklincastle", PRIVATE_ROOM)
        await cmd.sleep(1000)

    await cmd.ensure_load_shop(SHOP_VALEN_KNIGHTLY)
    await cmd.buy_item(SHOP_VALEN_KNIGHTLY, "Valen's Knightly Armor", 1)
    await cmd.sleep(1000)

    if cmd.is_in_inventory("Valen's Knightly Armor", 1, ">="):
        log_success("Valen's Knightly Armor berhasil dibeli!")


async def main(cmd: Command):
    log_info(f"Memulai bot untuk {TARGET_ITEM}...")
    await cmd.bank_to_inv(WHITELIST)

    while cmd.is_still_connected():
        # Cek apakah target armor sudah didapat
        if cmd.is_in_inventory(TARGET_ITEM, TARGET_QTY, ">="):
            log_success(f"Selamat! {TARGET_ITEM} sudah berhasil didapatkan!")
            return

        # 1. Champion Lynaria Armor (1x)
        await ensure_champion_lynaria_armor(cmd)

        # 2. Valen's Knightly Armor (1x)
        await ensure_valen_knightly_armor(cmd)

        # 3. Enthralling Gem Shard (80x)
        await farm_enthralling_gem_shard(cmd, 80)

        # 4. Bocklin Ornament (60x)
        await farm_bocklin_ornament(cmd, 60)

        # 5. Thronekeeper's Rune (100x)
        await farm_thronekeeper_rune(cmd, 100)

        # 6. King Alteon's Armor Fragment (20x)
        await farm_king_alteon_armor_fragment(cmd, 20)

        # 7. Gold Voucher 100k (20x)
        await buy_gold_voucher_100k(cmd, 20)

        # 8. Beli Alden's Liberation Armor di bocklinsanctum (Shop 2578)
        log_info(f"Membeli {TARGET_ITEM} di bocklinsanctum (Shop 2578)...")
        if cmd.is_not_in_map("bocklinsanctum"):
            await cmd.join_map("bocklinsanctum", PRIVATE_ROOM)
            await cmd.sleep(1000)

        await cmd.ensure_load_shop(SHOP_ALDEN_LIBERATION)
        await cmd.buy_item(SHOP_ALDEN_LIBERATION, TARGET_ITEM, 1)
        await cmd.sleep(1000)

        if cmd.is_in_inventory(TARGET_ITEM, TARGET_QTY, ">="):
            log_success(f"Selamat! {TARGET_ITEM} berhasil dibeli!")
            return


if __name__ == "__main__":
    b = Bot(
        itemsDropWhiteList=WHITELIST,
        cmdDelay=500,
        showLog=True,
        showDebug=False,
        showChat=True,
        autoRelogin=True,
        isScriptable=True
    )
    b.set_login_info("u", "p", "twilly")
    asyncio.run(b.start_bot(main))
