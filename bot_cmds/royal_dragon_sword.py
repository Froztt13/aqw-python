from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

# Target item
target_item = "Royal Dragon Sword"
target_qty = 1

label_farming = f"Farming for {target_item}"
private_room_number = 99999

# Whitelist drops dari Royal_Dragon_Sword.gbot
white_list_items = [
    "Royal Dragon Sword",
    "Endured Against the Defiler",
    "Endured Against the Monster King",
    "Endured Against a Fallen Friend",
    "Endured Against Chaos",
    "Endured Against the Great Dragon"
]

# Inisialisasi bot
b = Bot(
    roomNumber=None, 
    itemsDropWhiteList=white_list_items, 
    cmdDelay=1000,
    showLog=True, 
    showDebug=False,
    showChat=True
)

# Ganti username, password, dan server sesuai akun Anda
b.set_login_info("u", "p", "twilly")

# Susunan command (dikonversi dari Royal_Dragon_Sword.gbot)
b.add_cmds([
    *un_bank_items(white_list_items),
    cmd.RegisterQuestCmd(10442),  # The Path of the King (Quest ID 10442)
    cmd.SleepCmd(1000),
    cmd.LabelCmd(label_farming),
    
    # Cek apakah Royal Dragon Sword sudah didapatkan
    cmd.IsInInvCmd(itemName=target_item, itemQty=target_qty, operator=">="),
    cmd.StopBotCmd(msg=f"Selamat! {target_item} sudah didapatkan."),
    
    # 1. Endured Against the Monster King (90x) di ebondungeon r7 Left
    *hunt_item_cmds(
        item_name="Endured Against the Monster King",
        item_qty=90,
        map_name="ebondungeon",
        room_number=private_room_number,
        cell="r7",
        pad="Left",
        monster_name="*"
    ),
    
    # 2. Endured Against a Fallen Friend (100x) di sepulchurebattle Enter Spawn
    *hunt_item_cmds(
        item_name="Endured Against a Fallen Friend",
        item_qty=100,
        map_name="sepulchurebattle",
        room_number=private_room_number,
        cell="Enter",
        pad="Spawn",
        monster_name="*"
    ),
    
    # 3. Endured Against Chaos (113x) di chaosboss r2 Spawn
    *hunt_item_cmds(
        item_name="Endured Against Chaos",
        item_qty=113,
        map_name="chaosboss",
        room_number=private_room_number,
        cell="r2",
        pad="Spawn",
        monster_name="*"
    ),
    
    # 4. Endured Against the Great Dragon (70x) di naoisegrave r10 Left
    *hunt_item_cmds(
        item_name="Endured Against the Great Dragon",
        item_qty=70,
        map_name="naoisegrave",
        room_number=private_room_number,
        cell="r10",
        pad="Left",
        monster_name="*"
    ),
    
    # 5. Endured Against the Defiler (100x) di infernalarena r16 Top
    *hunt_item_cmds(
        item_name="Endured Against the Defiler",
        item_qty=100,
        map_name="infernalarena",
        room_number=private_room_number,
        cell="r16",
        pad="Top",
        monster_name="*"
    ),
    
    # Loop kembali ke label farming sampai Royal Dragon Sword selesai diturn-in & drop didapat
    cmd.ToLabelCmd(label_farming)
])

# Jalankan bot
if __name__ == "__main__":
    asyncio.run(b.start_bot())
