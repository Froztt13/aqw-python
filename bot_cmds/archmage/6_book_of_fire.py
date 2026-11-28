from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

target_item = "Book of Fire"
target_qty = 1

label_farming = f"Farming for {target_item}"
private_room_number = 99999

white_list_items = [
    "Arcane Floating Sigil",
    "Sheathed Archmage's Staff",
    "Book of Fire",
    "Scroll of Fire Storm",
    "Unbound Tome",
    "ShadowFire Wisps",
    "Spark of Life",
    "Emblazoned Basalt",
    "Dense Dragon Crystal",
    "Mystic Shards",
    "Archmage Ink"
]

def craft_firestorm_scroll_cmds(target_qty=50):
    return [
        cmd.LabelCmd("LOOP_CRAFT_FIRESTORM"),
        cmd.IsInInvCmd("Scroll of Fire Storm", target_qty, operator=">="),
        cmd.ToLabelCmd("DONE_CRAFT_FIRESTORM"),
        
        cmd.IsInInvCmd("Archmage Ink", 1, operator=">="),
        cmd.ToLabelCmd("START_CRAFT_FIRESTORM"),
        
        # Need Mystic Shards (2x) to buy Archmage Ink
        cmd.IsInInvCmd("Mystic Shards", 2, operator=">="),
        cmd.ToLabelCmd("BUY_INK_FIRESTORM"),
        *hunt_item_cmds("Mystic Shards", 2, "bloodtitan", cell="Enter", pad="Spawn", monster_name="*"),
        
        cmd.LabelCmd("BUY_INK_FIRESTORM"),
        cmd.IsNotInMapCmd("spellcraft"),
        cmd.JoinMapCmd("spellcraft"),
        cmd.JumpCmd("Enter", "Spawn"),
        cmd.BuyItemCmd(shop_id=549, item_name="Archmage Ink", qty=5),
        cmd.SleepCmd(1000),
        
        cmd.LabelCmd("START_CRAFT_FIRESTORM"),
        cmd.IsNotInMapCmd("spellcraft"),
        cmd.JoinMapCmd("spellcraft"),
        cmd.JumpCmd("Enter", "Spawn"),
        cmd.PacketCmd("%xt%zm%crafting%1%spellOnStart%10%1555%Spell%"),
        cmd.SleepCmd(1000),
        cmd.PacketCmd("%xt%zm%crafting%1%spellComplete%10%2343%Fire Storm%"),
        cmd.SleepCmd(1000),
        cmd.ToLabelCmd("LOOP_CRAFT_FIRESTORM"),
        cmd.LabelCmd("DONE_CRAFT_FIRESTORM")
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
    cmd.RegisterQuestCmd(8914),  # Book of Fire: Immolation
    cmd.SleepCmd(1000),
    cmd.LabelCmd(label_farming),
    
    cmd.IsInInvCmd(itemName=target_item, itemQty=target_qty, operator=">="),
    cmd.StopBotCmd(msg=f"{target_item} acquired!"),
    
    # 1. Scroll of Fire Storm (50x)
    *craft_firestorm_scroll_cmds(50),
    
    # 2. ShadowFire Wisps (200x at fireavatar r2 Left)
    *hunt_item_cmds(
        item_name="ShadowFire Wisps",
        item_qty=200,
        map_name="fireavatar",
        room_number=private_room_number,
        cell="r2",
        pad="Left",
        monster_name="*"
    ),
    
    # 3. Spark of Life (200x at fotia r5 Left)
    *hunt_item_cmds(
        item_name="Spark of Life",
        item_qty=200,
        map_name="fotia",
        room_number=private_room_number,
        cell="r5",
        pad="Left",
        monster_name="*"
    ),
    
    # 4. Emblazoned Basalt (200x at mafic r12 Left)
    *hunt_item_cmds(
        item_name="Emblazoned Basalt",
        item_qty=200,
        map_name="mafic",
        room_number=private_room_number,
        cell="r12",
        pad="Left",
        monster_name="*"
    ),
    
    # 5. Dense Dragon Crystal (200x at underlair r6 Left)
    *hunt_item_cmds(
        item_name="Dense Dragon Crystal",
        item_qty=200,
        map_name="underlair",
        room_number=private_room_number,
        cell="r6",
        pad="Left",
        monster_name="*"
    ),
    
    # 6. Turn in 8914
    cmd.TurnInQuestCmd(8914),
    cmd.SleepCmd(1000),
    
    cmd.ToLabelCmd(label_farming)
])

if __name__ == "__main__":
    asyncio.run(b.start_bot())
