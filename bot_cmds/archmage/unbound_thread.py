from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

target_item = "Unbound Thread"
target_qty = 100

label_farming = f"Farming for {target_item}"
private_room_number = 99999

white_list_items = [
    "Unbound Thread",
    "Armor Scrap",
    "Captured Mana",
    "Eternal Dragon Scale"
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
    cmd.RegisterQuestCmd(8869),  # Unbound Thread Quest
    cmd.SleepCmd(1000),
    cmd.LabelCmd(label_farming),
    
    cmd.IsInInvCmd(itemName=target_item, itemQty=target_qty, operator=">="),
    cmd.StopBotCmd(msg=f"{target_item} [{target_qty}x] acquired!"),
    
    # 1. Armor Scrap (8x at deadlines r5 Left)
    *hunt_item_cmds(
        item_name="Armor Scrap",
        item_qty=8,
        map_name="deadlines",
        room_number=private_room_number,
        cell="r5",
        pad="Left",
        monster_name="*"
    ),
    
    # 2. Captured Mana (8x at deadlines r7 Left)
    *hunt_item_cmds(
        item_name="Captured Mana",
        item_qty=8,
        map_name="deadlines",
        room_number=private_room_number,
        cell="r7",
        pad="Left",
        monster_name="*"
    ),
    
    # 3. Eternal Dragon Scale (1x at deadlines r10 Left)
    *hunt_item_cmds(
        item_name="Eternal Dragon Scale",
        item_qty=1,
        map_name="deadlines",
        room_number=private_room_number,
        cell="r10",
        pad="Left",
        monster_name="*"
    ),
    
    cmd.ToLabelCmd(label_farming)
])

if __name__ == "__main__":
    asyncio.run(b.start_bot())
