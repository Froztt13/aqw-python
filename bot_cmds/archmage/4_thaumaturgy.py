from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

target_item = "Unbound Tome"
target_qty = 30  # Archmage requires multiple Unbound Tomes (up to 30)

label_farming = f"Farming for {target_item}"
private_room_number = 99999

white_list_items = [
    "Unbound Tome",
    "Mystic Scribing Kit",
    "Mystic Quills",
    "Mystic Shards",
    "Semiramis Feather",
    "Mystic Ink",
    "Prismatic Ether",
    "Celestial Ether",
    "Chaotic Ether",
    "Mortal Ether",
    "Vital Ether",
    "Infernal Ether",
    "Arcane Locus",
    "Sky Locus",
    "Sea Locus",
    "Earth Locus",
    "Fire Locus",
    "Prime Locus Attunement",
    "Dragon Runestone",
    "Exalted Paladin Seal",
    "Forsaken Doom Seal"
]

b = Bot(
    roomNumber=None, 
    itemsDropWhiteList=white_list_items, 
    cmdDelay=1000,
    showLog=True, 
    showDebug=False,
    showChat=True
)

b.set_login_info("u", "p", "twilly")

b.add_cmds([
    *un_bank_items(white_list_items),
    cmd.RegisterQuestCmd(8912),  # Thaumaturgy (Rewards Unbound Tome)
    cmd.SleepCmd(1000),
    cmd.LabelCmd(label_farming),
    
    cmd.IsInInvCmd(itemName=target_item, itemQty=target_qty, operator=">="),
    cmd.StopBotCmd(msg=f"{target_item} [{target_qty}x] acquired!"),
    
    # 1. Buy Exalted Paladin Seal (Shop 1308 in darkthronehub)
    cmd.IsInInvCmd("Exalted Paladin Seal", 1, operator=">="),
    cmd.ToLabelCmd("CHECK_DOOM_SEAL"),
    cmd.IsNotInMapCmd("darkthronehub"),
    cmd.JoinMapCmd("darkthronehub", private_room_number),
    cmd.JumpCmd("Enter", "Spawn"),
    cmd.BuyItemCmd(shop_id=1308, item_name="Exalted Paladin Seal", qty=1),
    cmd.SleepCmd(1000),
    cmd.LabelCmd("CHECK_DOOM_SEAL"),
    
    # 2. Buy Forsaken Doom Seal (Shop 89 in shadowfall)
    cmd.IsInInvCmd("Forsaken Doom Seal", 1, operator=">="),
    cmd.ToLabelCmd("CHECK_DRAGON_RUNE"),
    cmd.IsNotInMapCmd("shadowfall"),
    cmd.JoinMapCmd("shadowfall", private_room_number),
    cmd.JumpCmd("Inside", "Right"),
    cmd.BuyItemCmd(shop_id=89, item_name="Forsaken Doom Seal", qty=1),
    cmd.SleepCmd(1000),
    cmd.LabelCmd("CHECK_DRAGON_RUNE"),
    
    # 3. Buy Dragon Runestone (30x from shop 395 in alchemyacademy)
    cmd.IsInInvCmd("Dragon Runestone", 30, operator=">="),
    cmd.ToLabelCmd("CHECK_SCRIBING_KIT"),
    cmd.IsNotInMapCmd("alchemyacademy"),
    cmd.JoinMapCmd("alchemyacademy", private_room_number),
    cmd.JumpCmd("Enter", "Spawn"),
    cmd.BuyItemCmd(shop_id=395, item_name="Dragon Runestone", qty=30),
    cmd.SleepCmd(1000),
    cmd.LabelCmd("CHECK_SCRIBING_KIT"),
    
    # 4. Mystic Scribing Kit (Quest 8909)
    cmd.IsInInvCmd("Mystic Scribing Kit", 1, operator=">="),
    cmd.ToLabelCmd("CHECK_PRISMATIC_ETHER"),
    cmd.RegisterQuestCmd(8909),
    cmd.IsInInvCmd("Semiramis Feather", 1, operator=">="),
    cmd.ToLabelCmd("AFTER_SEMIRAMIS_THAU"),
    cmd.AcceptQuestCmd(6286),
    *hunt_item_cmds(
        item_name="Terrane Defeated",
        item_qty=1,
        map_name="guardiantree",
        room_number=private_room_number,
        cell="r12",
        pad="Left",
        monster_name="*"
    ),
    cmd.TurnInQuestCmd(6286),
    cmd.SleepCmd(1000),
    cmd.LabelCmd("AFTER_SEMIRAMIS_THAU"),
    *hunt_item_cmds(
        item_name="Mystic Quills",
        item_qty=49,
        map_name="bloodtitan",
        room_number=private_room_number,
        cell="Enter",
        pad="Spawn",
        monster_name="*"
    ),
    *hunt_item_cmds(
        item_name="Mystic Shards",
        item_qty=49,
        map_name="bloodtitan",
        room_number=private_room_number,
        cell="Enter",
        pad="Spawn",
        monster_name="*"
    ),
    *hunt_item_cmds(
        item_name="Mystic Ink",
        item_qty=1,
        map_name="deepchaos",
        room_number=private_room_number,
        cell="Frame4",
        pad="Left",
        monster_name="*"
    ),
    cmd.TurnInQuestCmd(8909),
    cmd.SleepCmd(1000),
    cmd.LabelCmd("CHECK_PRISMATIC_ETHER"),
    
    # 5. Prismatic Ether (Quest 8910)
    cmd.IsInInvCmd("Prismatic Ether", 1, operator=">="),
    cmd.ToLabelCmd("CHECK_ARCANE_LOCUS"),
    cmd.RegisterQuestCmd(8910),
    *hunt_item_cmds(
        item_name="Celestial Ether",
        item_qty=1,
        map_name="celestialarenad",
        room_number=private_room_number,
        cell="r10",
        pad="Left",
        monster_name="*"
    ),
    *hunt_item_cmds(
        item_name="Chaotic Ether",
        item_qty=1,
        map_name="eternalchaos",
        room_number=private_room_number,
        cell="r5",
        pad="Left",
        monster_name="*"
    ),
    *hunt_item_cmds(
        item_name="Mortal Ether",
        item_qty=1,
        map_name="shadowattack",
        room_number=private_room_number,
        cell="Boss",
        pad="Left",
        monster_name="*"
    ),
    *hunt_item_cmds(
        item_name="Vital Ether",
        item_qty=1,
        map_name="gaiazor",
        room_number=private_room_number,
        cell="r8",
        pad="Left",
        monster_name="*"
    ),
    *hunt_item_cmds(
        item_name="Infernal Ether",
        item_qty=1,
        map_name="fiendshard",
        room_number=private_room_number,
        cell="r9",
        pad="Left",
        monster_name="Nulgath's Fiend Shard"
    ),
    cmd.TurnInQuestCmd(8910),
    cmd.SleepCmd(1000),
    cmd.LabelCmd("CHECK_ARCANE_LOCUS"),
    
    # 6. Arcane Locus (Quest 8911)
    cmd.IsInInvCmd("Arcane Locus", 1, operator=">="),
    cmd.ToLabelCmd("TURNIN_THAUMATURGY"),
    cmd.RegisterQuestCmd(8911),
    *hunt_item_cmds(
        item_name="Sky Locus",
        item_qty=1,
        map_name="skytower",
        room_number=private_room_number,
        cell="r13",
        pad="Bottom",
        monster_name="*"
    ),
    *hunt_item_cmds(
        item_name="Sea Locus",
        item_qty=1,
        map_name="natatorium",
        room_number=private_room_number,
        cell="r2",
        pad="Down",
        monster_name="*"
    ),
    *hunt_item_cmds(
        item_name="Earth Locus",
        item_qty=1,
        map_name="ectocave",
        room_number=private_room_number,
        cell="Boss",
        pad="Left",
        monster_name="*"
    ),
    *hunt_item_cmds(
        item_name="Fire Locus",
        item_qty=1,
        map_name="drakonnan",
        room_number=private_room_number,
        cell="r10a",
        pad="Bottom",
        monster_name="*"
    ),
    *hunt_item_cmds(
        item_name="Prime Locus Attunement",
        item_qty=30,
        map_name="elemental",
        room_number=private_room_number,
        cell="r5",
        pad="Left",
        monster_name="*"
    ),
    cmd.TurnInQuestCmd(8911),
    cmd.SleepCmd(1000),
    cmd.LabelCmd("TURNIN_THAUMATURGY"),
    
    # Turn in Thaumaturgy
    cmd.TurnInQuestCmd(8912),
    cmd.SleepCmd(1000),
    
    cmd.ToLabelCmd(label_farming)
])

if __name__ == "__main__":
    asyncio.run(b.start_bot())
