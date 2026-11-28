from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

target_item = "Prismatic Ether"
target_qty = 1

label_farming = f"Farming for {target_item}"
private_room_number = 99999

white_list_items = [
    "Prismatic Ether",
    "Celestial Ether",
    "Chaotic Ether",
    "Mortal Ether",
    "Vital Ether",
    "Infernal Ether"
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
    cmd.RegisterQuestCmd(8910),  # Aethereal Flow
    cmd.SleepCmd(1000),
    cmd.LabelCmd(label_farming),
    
    cmd.IsInInvCmd(itemName=target_item, itemQty=target_qty, operator=">="),
    cmd.StopBotCmd(msg=f"{target_item} acquired!"),
    
    # 1. Celestial Ether (1x at celestialarenad r10 Left)
    *hunt_item_cmds(
        item_name="Celestial Ether",
        item_qty=1,
        map_name="celestialarenad",
        room_number=private_room_number,
        cell="r10",
        pad="Left",
        monster_name="*"
    ),
    
    # 2. Chaotic Ether (1x at eternalchaos r5 Left)
    *hunt_item_cmds(
        item_name="Chaotic Ether",
        item_qty=1,
        map_name="eternalchaos",
        room_number=private_room_number,
        cell="r5",
        pad="Left",
        monster_name="*"
    ),
    
    # 3. Mortal Ether (1x at shadowattack Boss Left)
    *hunt_item_cmds(
        item_name="Mortal Ether",
        item_qty=1,
        map_name="shadowattack",
        room_number=private_room_number,
        cell="Boss",
        pad="Left",
        monster_name="*"
    ),
    
    # 4. Vital Ether (1x at gaiazor r8 Left)
    *hunt_item_cmds(
        item_name="Vital Ether",
        item_qty=1,
        map_name="gaiazor",
        room_number=private_room_number,
        cell="r8",
        pad="Left",
        monster_name="*"
    ),
    
    # 5. Infernal Ether (1x at fiendshard r9 Left)
    *hunt_item_cmds(
        item_name="Infernal Ether",
        item_qty=1,
        map_name="fiendshard",
        room_number=private_room_number,
        cell="r9",
        pad="Left",
        monster_name="Nulgath's Fiend Shard"
    ),
    
    cmd.ToLabelCmd(label_farming)
])

if __name__ == "__main__":
    asyncio.run(b.start_bot())
