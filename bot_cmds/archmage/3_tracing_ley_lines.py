from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

target_item = "Arcane Locus"
target_qty = 1

label_farming = f"Farming for {target_item}"
private_room_number = 99999

white_list_items = [
    "Arcane Locus",
    "Sky Locus",
    "Sea Locus",
    "Earth Locus",
    "Fire Locus",
    "Prime Locus Attunement"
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
    cmd.RegisterQuestCmd(8911),  # Tracing Ley Lines
    cmd.SleepCmd(1000),
    cmd.LabelCmd(label_farming),
    
    cmd.IsInInvCmd(itemName=target_item, itemQty=target_qty, operator=">="),
    cmd.StopBotCmd(msg=f"{target_item} acquired!"),
    
    # 1. Sky Locus (1x at skytower r13 Bottom)
    *hunt_item_cmds(
        item_name="Sky Locus",
        item_qty=1,
        map_name="skytower",
        room_number=private_room_number,
        cell="r13",
        pad="Bottom",
        monster_name="*"
    ),
    
    # 2. Sea Locus (1x at natatorium r2 Down)
    *hunt_item_cmds(
        item_name="Sea Locus",
        item_qty=1,
        map_name="natatorium",
        room_number=private_room_number,
        cell="r2",
        pad="Down",
        monster_name="*"
    ),
    
    # 3. Earth Locus (1x at ectocave Boss Left)
    *hunt_item_cmds(
        item_name="Earth Locus",
        item_qty=1,
        map_name="ectocave",
        room_number=private_room_number,
        cell="Boss",
        pad="Left",
        monster_name="*"
    ),
    
    # 4. Fire Locus (1x at drakonnan r10a Bottom)
    *hunt_item_cmds(
        item_name="Fire Locus",
        item_qty=1,
        map_name="drakonnan",
        room_number=private_room_number,
        cell="r10a",
        pad="Bottom",
        monster_name="*"
    ),
    
    # 5. Prime Locus Attunement (30x at elemental r5 Left)
    *hunt_item_cmds(
        item_name="Prime Locus Attunement",
        item_qty=30,
        map_name="elemental",
        room_number=private_room_number,
        cell="r5",
        pad="Left",
        monster_name="*"
    ),
    
    cmd.ToLabelCmd(label_farming)
])

if __name__ == "__main__":
    asyncio.run(b.start_bot())
