from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

# Target item
target_item = "Mystic Scribing Kit"
target_qty = 1

label_farming = f"Farming for {target_item}"
private_room_number = 99999

white_list_items = [
    "Semiramis Feather",
    "Mystic Quills",
    "Mystic Shards",
    "Mystic Ink",
    "Mystic Scribing Kit",
    "Terrane Defeated"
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
    cmd.RegisterQuestCmd(8909),  # Tapping Into the Arcane
    cmd.SleepCmd(1000),
    cmd.LabelCmd(label_farming),
    
    cmd.IsInInvCmd(itemName=target_item, itemQty=target_qty, operator=">="),
    cmd.StopBotCmd(msg=f"{target_item} acquired!"),
    
    # 1. Semiramis Feather (Quest 6286 at guardiantree)
    cmd.IsInInvCmd("Semiramis Feather", 1, operator=">="),
    cmd.ToLabelCmd("AFTER_SEMIRAMIS"),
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
    cmd.LabelCmd("AFTER_SEMIRAMIS"),
    
    # 2. Mystic Quills (49x at bloodtitan)
    *hunt_item_cmds(
        item_name="Mystic Quills",
        item_qty=49,
        map_name="bloodtitan",
        room_number=private_room_number,
        cell="Enter",
        pad="Spawn",
        monster_name="*"
    ),
    
    # 3. Mystic Shards (49x at bloodtitan)
    *hunt_item_cmds(
        item_name="Mystic Shards",
        item_qty=49,
        map_name="bloodtitan",
        room_number=private_room_number,
        cell="Enter",
        pad="Spawn",
        monster_name="*"
    ),
    
    # 4. Mystic Ink (1x at deepchaos)
    *hunt_item_cmds(
        item_name="Mystic Ink",
        item_qty=1,
        map_name="deepchaos",
        room_number=private_room_number,
        cell="Frame4",
        pad="Left",
        monster_name="*"
    ),
    
    cmd.ToLabelCmd(label_farming)
])

if __name__ == "__main__":
    asyncio.run(b.start_bot())
