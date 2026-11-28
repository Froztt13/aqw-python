from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

target_item = "Book of Magus"
target_qty = 1

label_farming = f"Farming for {target_item}"
private_room_number = 99999

white_list_items = [
    "Book of Magus",
    "Brilliant Aura",
    "Scroll of Mystify",
    "Prismatic Seams",
    "Unbound Tome",
    "Celestial Magia",
    "Mortal Essence",
    "Orthogonal Energy",
    "Mystic Shards",
    "Mystic Ink"
]

def craft_mystify_scroll_cmds(target_qty=50):
    return [
        cmd.LabelCmd("LOOP_CRAFT_MYSTIFY"),
        cmd.IsInInvCmd("Scroll of Mystify", target_qty, operator=">="),
        cmd.ToLabelCmd("DONE_CRAFT_MYSTIFY"),
        
        cmd.IsInInvCmd("Mystic Ink", 1, operator=">="),
        cmd.ToLabelCmd("START_CRAFT_MYSTIFY"),
        
        # Need Mystic Shards (2x) to buy Mystic Ink
        cmd.IsInInvCmd("Mystic Shards", 2, operator=">="),
        cmd.ToLabelCmd("BUY_INK_MYSTIFY"),
        *hunt_item_cmds("Mystic Shards", 2, "bloodtitan", cell="Enter", pad="Spawn", monster_name="*"),
        
        cmd.LabelCmd("BUY_INK_MYSTIFY"),
        cmd.IsNotInMapCmd("spellcraft"),
        cmd.JoinMapCmd("spellcraft"),
        cmd.JumpCmd("Enter", "Spawn"),
        cmd.BuyItemCmd(shop_id=549, item_name="Mystic Ink", qty=5),
        cmd.SleepCmd(1000),
        
        cmd.LabelCmd("START_CRAFT_MYSTIFY"),
        cmd.IsNotInMapCmd("spellcraft"),
        cmd.JoinMapCmd("spellcraft"),
        cmd.JumpCmd("Enter", "Spawn"),
        cmd.PacketCmd("%xt%zm%crafting%1%spellOnStart%10%1555%Spell%"),
        cmd.SleepCmd(1000),
        cmd.PacketCmd("%xt%zm%crafting%1%spellComplete%10%2324%Mystify%"),
        cmd.SleepCmd(1000),
        cmd.ToLabelCmd("LOOP_CRAFT_MYSTIFY"),
        cmd.LabelCmd("DONE_CRAFT_MYSTIFY")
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
    cmd.RegisterQuestCmd(8913),  # Book of Magus: Incantation
    cmd.RegisterQuestCmd(8814),  # Celestial Magia quest (Timeinn)
    cmd.SleepCmd(1000),
    cmd.LabelCmd(label_farming),
    
    cmd.IsInInvCmd(itemName=target_item, itemQty=target_qty, operator=">="),
    cmd.StopBotCmd(msg=f"{target_item} acquired!"),
    
    # 1. Scroll of Mystify (50x)
    *craft_mystify_scroll_cmds(50),
    
    # 2. Prismatic Seams (250x at streamwar r3a Left)
    *hunt_item_cmds(
        item_name="Prismatic Seams",
        item_qty=250,
        map_name="streamwar",
        room_number=private_room_number,
        cell="r3a",
        pad="Left",
        monster_name="*"
    ),
    
    # 3. Celestial Magia (50x at timeinn r6 Left)
    *hunt_item_cmds(
        item_name="Celestial Magia",
        item_qty=50,
        map_name="timeinn",
        room_number=private_room_number,
        cell="r6",
        pad="Left",
        monster_name="*"
    ),
    
    # 4. Mortal Essence (100x at shadowattack Boss Left)
    *hunt_item_cmds(
        item_name="Mortal Essence",
        item_qty=100,
        map_name="shadowattack",
        room_number=private_room_number,
        cell="Boss",
        pad="Left",
        monster_name="*"
    ),
    
    # 5. Orthogonal Energy (150x at shadowsong r11 Left)
    *hunt_item_cmds(
        item_name="Orthogonal Energy",
        item_qty=150,
        map_name="shadowsong",
        room_number=private_room_number,
        cell="r11",
        pad="Left",
        monster_name="*"
    ),
    
    # 6. Turn in 8913
    cmd.TurnInQuestCmd(8913),
    cmd.SleepCmd(1000),
    
    cmd.ToLabelCmd(label_farming)
])

if __name__ == "__main__":
    asyncio.run(b.start_bot())
