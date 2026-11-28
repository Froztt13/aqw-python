from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

target_item = "Book of Arcana"
target_qty = 1

label_farming = f"Farming for {target_item}"
private_room_number = 99999

white_list_items = [
    "Book of Arcana",
    "Archmage's Robes",
    "Unbound Tome",
    "Scroll of Ethereal Curse",
    "The Mortal Coil",
    "The Divine Will",
    "Insatiable Hunger",
    "Undying Resolve",
    "Calamitous Ruin",
    "Mystic Shards",
    "Archmage Ink"
]

def craft_ethereal_curse_scroll_cmds(target_qty=50):
    return [
        cmd.LabelCmd("LOOP_CRAFT_CURSE"),
        cmd.IsInInvCmd("Scroll of Ethereal Curse", target_qty, operator=">="),
        cmd.ToLabelCmd("DONE_CRAFT_CURSE"),
        
        cmd.IsInInvCmd("Archmage Ink", 1, operator=">="),
        cmd.ToLabelCmd("START_CRAFT_CURSE"),
        
        # Need Mystic Shards (2x) to buy Archmage Ink
        cmd.IsInInvCmd("Mystic Shards", 2, operator=">="),
        cmd.ToLabelCmd("BUY_INK_CURSE"),
        *hunt_item_cmds("Mystic Shards", 2, "bloodtitan", cell="Enter", pad="Spawn", monster_name="*"),
        
        cmd.LabelCmd("BUY_INK_CURSE"),
        cmd.IsNotInMapCmd("spellcraft"),
        cmd.JoinMapCmd("spellcraft"),
        cmd.JumpCmd("Enter", "Spawn"),
        cmd.BuyItemCmd(shop_id=549, item_name="Archmage Ink", qty=5),
        cmd.SleepCmd(1000),
        
        cmd.LabelCmd("START_CRAFT_CURSE"),
        cmd.IsNotInMapCmd("spellcraft"),
        cmd.JoinMapCmd("spellcraft"),
        cmd.JumpCmd("Enter", "Spawn"),
        cmd.PacketCmd("%xt%zm%crafting%1%spellOnStart%10%1555%Spell%"),
        cmd.SleepCmd(1000),
        cmd.PacketCmd("%xt%zm%crafting%1%spellComplete%10%2348%Etheral Curse%"),
        cmd.SleepCmd(1000),
        cmd.ToLabelCmd("LOOP_CRAFT_CURSE"),
        cmd.LabelCmd("DONE_CRAFT_CURSE")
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
    cmd.RegisterQuestCmd(8917),  # Book of Arcana: Arcane Sigil
    cmd.SleepCmd(1000),
    cmd.LabelCmd(label_farming),
    
    cmd.IsInInvCmd(itemName=target_item, itemQty=target_qty, operator=">="),
    cmd.StopBotCmd(msg=f"{target_item} acquired!"),
    
    # 1. Scroll of Ethereal Curse (50x)
    *craft_ethereal_curse_scroll_cmds(50),
    
    # 2. Turn in 8917
    cmd.TurnInQuestCmd(8917),
    cmd.SleepCmd(1000),
    
    cmd.ToLabelCmd(label_farming)
])

if __name__ == "__main__":
    asyncio.run(b.start_bot())
