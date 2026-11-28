from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

target_item = "Book of Ice"
target_qty = 1

label_farming = f"Farming for {target_item}"
private_room_number = 99999

white_list_items = [
    "Archmage's Cowl",
    "Archmage's Cowl and Locks",
    "Book of Ice",
    "Scroll of Frostbite",
    "Ice Diamond",
    "Unbound Tome",
    "Rimeblossom",
    "Temporal Floe",
    "Starlit Frost",
    "Mystic Quills",
    "Elemental Ink",
    "Frozen Coal"
]

def craft_frostbite_scroll_cmds(target_qty=50):
    return [
        cmd.LabelCmd("LOOP_CRAFT_FROSTBITE"),
        cmd.IsInInvCmd("Scroll of Frostbite", target_qty, operator=">="),
        cmd.ToLabelCmd("DONE_CRAFT_FROSTBITE"),
        
        cmd.IsInInvCmd("Elemental Ink", 1, operator=">="),
        cmd.ToLabelCmd("START_CRAFT_FROSTBITE"),
        
        # Need Mystic Quills (2x) to buy Elemental Ink
        cmd.IsInInvCmd("Mystic Quills", 2, operator=">="),
        cmd.ToLabelCmd("BUY_INK_FROSTBITE"),
        *hunt_item_cmds("Mystic Quills", 2, "bloodtitan", cell="Enter", pad="Spawn", monster_name="*"),
        
        cmd.LabelCmd("BUY_INK_FROSTBITE"),
        cmd.IsNotInMapCmd("spellcraft"),
        cmd.JoinMapCmd("spellcraft"),
        cmd.JumpCmd("Enter", "Spawn"),
        cmd.BuyItemCmd(shop_id=549, item_name="Elemental Ink", qty=5),
        cmd.SleepCmd(1000),
        
        cmd.LabelCmd("START_CRAFT_FROSTBITE"),
        cmd.IsNotInMapCmd("spellcraft"),
        cmd.JoinMapCmd("spellcraft"),
        cmd.JumpCmd("Enter", "Spawn"),
        cmd.PacketCmd("%xt%zm%crafting%1%spellOnStart%10%1555%Spell%"),
        cmd.SleepCmd(1000),
        cmd.PacketCmd("%xt%zm%crafting%1%spellComplete%10%2318%Frostbite%"),
        cmd.SleepCmd(1000),
        cmd.ToLabelCmd("LOOP_CRAFT_FROSTBITE"),
        cmd.LabelCmd("DONE_CRAFT_FROSTBITE")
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
    cmd.RegisterQuestCmd(8915),  # Book of Ice: Glacial Impact
    cmd.SleepCmd(1000),
    cmd.LabelCmd(label_farming),
    
    cmd.IsInInvCmd(itemName=target_item, itemQty=target_qty, operator=">="),
    cmd.StopBotCmd(msg=f"{target_item} acquired!"),
    
    # 1. Scroll of Frostbite (50x)
    *craft_frostbite_scroll_cmds(50),
    
    # 2. Ice Diamond (100x via Quest 7279 at kingcoal)
    cmd.LabelCmd("LOOP_ICE_DIAMOND"),
    cmd.IsInInvCmd("Ice Diamond", 100, operator=">="),
    cmd.ToLabelCmd("DONE_ICE_DIAMOND"),
    cmd.AcceptQuestCmd(7279),
    *hunt_item_cmds(
        item_name="Frozen Coal",
        item_qty=10,
        map_name="kingcoal",
        room_number=private_room_number,
        cell="r1",
        pad="Right",
        monster_name="*"
    ),
    cmd.TurnInQuestCmd(7279),
    cmd.SleepCmd(1000),
    cmd.ToLabelCmd("LOOP_ICE_DIAMOND"),
    cmd.LabelCmd("DONE_ICE_DIAMOND"),
    
    # 3. Rimeblossom (100x at icepike r14 Right)
    *hunt_item_cmds(
        item_name="Rimeblossom",
        item_qty=100,
        map_name="icepike",
        room_number=private_room_number,
        cell="r14",
        pad="Right",
        monster_name="*"
    ),
    
    # 4. Starlit Frost (100x at icepike r15 Left)
    *hunt_item_cmds(
        item_name="Starlit Frost",
        item_qty=100,
        map_name="icepike",
        room_number=private_room_number,
        cell="r15",
        pad="Left",
        monster_name="*"
    ),
    
    # 5. Temporal Floe (100x at icedungeon r23 Left)
    *hunt_item_cmds(
        item_name="Temporal Floe",
        item_qty=100,
        map_name="icedungeon",
        room_number=private_room_number,
        cell="r23",
        pad="Left",
        monster_name="*"
    ),
    
    # 6. Turn in 8915
    cmd.TurnInQuestCmd(8915),
    cmd.SleepCmd(1000),
    
    cmd.ToLabelCmd(label_farming)
])

if __name__ == "__main__":
    asyncio.run(b.start_bot())
