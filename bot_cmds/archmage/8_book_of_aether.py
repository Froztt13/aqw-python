from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

target_item = "Book of Aether"
target_qty = 1

label_farming = f"Farming for {target_item}"
private_room_number = 99999

white_list_items = [
    "Archmage's Staff",
    "Book of Aether",
    "Scroll of Eclipse",
    "Unbound Tome",
    "Void Essentia",
    "A Fragment of the Beginning",
    "Vital Exanima",
    "Everlight Flame",
    "Mystic Quills",
    "Fading Ink"
]

def craft_eclipse_scroll_cmds(target_qty=50):
    return [
        cmd.LabelCmd("LOOP_CRAFT_ECLIPSE"),
        cmd.IsInInvCmd("Scroll of Eclipse", target_qty, operator=">="),
        cmd.ToLabelCmd("DONE_CRAFT_ECLIPSE"),
        
        cmd.IsInInvCmd("Fading Ink", 1, operator=">="),
        cmd.ToLabelCmd("START_CRAFT_ECLIPSE"),
        
        # Need Mystic Quills (2x) to buy Fading Ink
        cmd.IsInInvCmd("Mystic Quills", 2, operator=">="),
        cmd.ToLabelCmd("BUY_INK_ECLIPSE"),
        *hunt_item_cmds("Mystic Quills", 2, "bloodtitan", cell="Enter", pad="Spawn", monster_name="*"),
        
        cmd.LabelCmd("BUY_INK_ECLIPSE"),
        cmd.IsNotInMapCmd("spellcraft"),
        cmd.JoinMapCmd("spellcraft"),
        cmd.JumpCmd("Enter", "Spawn"),
        cmd.BuyItemCmd(shop_id=549, item_name="Fading Ink", qty=5),
        cmd.SleepCmd(1000),
        
        cmd.LabelCmd("START_CRAFT_ECLIPSE"),
        cmd.IsNotInMapCmd("spellcraft"),
        cmd.JoinMapCmd("spellcraft"),
        cmd.JumpCmd("Enter", "Spawn"),
        cmd.PacketCmd("%xt%zm%crafting%1%spellOnStart%10%1555%Spell%"),
        cmd.SleepCmd(1000),
        cmd.PacketCmd("%xt%zm%crafting%1%spellComplete%10%2312%Eclipse%"),
        cmd.SleepCmd(1000),
        cmd.ToLabelCmd("LOOP_CRAFT_ECLIPSE"),
        cmd.LabelCmd("DONE_CRAFT_ECLIPSE")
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
    cmd.RegisterQuestCmd(8916),  # Book of Aether: Supernova
    cmd.SleepCmd(1000),
    cmd.LabelCmd(label_farming),
    
    cmd.IsInInvCmd(itemName=target_item, itemQty=target_qty, operator=">="),
    cmd.StopBotCmd(msg=f"{target_item} acquired!"),
    
    # 1. Scroll of Eclipse (50x)
    *craft_eclipse_scroll_cmds(50),
    
    # 2. A Fragment of the Beginning (1x at streamwar r5 Left)
    *hunt_item_cmds(
        item_name="A Fragment of the Beginning",
        item_qty=1,
        map_name="streamwar",
        room_number=private_room_number,
        cell="r5",
        pad="Left",
        monster_name="*"
    ),
    
    # 3. Vital Exanima (1x at dage Boss Right)
    *hunt_item_cmds(
        item_name="Vital Exanima",
        item_qty=1,
        map_name="dage",
        room_number=private_room_number,
        cell="Boss",
        pad="Right",
        monster_name="*"
    ),
    
    # 4. Everlight Flame (1x at fireavatar r9 Left)
    *hunt_item_cmds(
        item_name="Everlight Flame",
        item_qty=1,
        map_name="fireavatar",
        room_number=private_room_number,
        cell="r9",
        pad="Left",
        monster_name="Avatar Tyndarius"
    ),
    
    # 5. Turn in 8916
    cmd.TurnInQuestCmd(8916),
    cmd.SleepCmd(1000),
    
    cmd.ToLabelCmd(label_farming)
])

if __name__ == "__main__":
    asyncio.run(b.start_bot())
