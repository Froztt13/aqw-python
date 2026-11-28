from core.bot import Bot
from templates.hunt import hunt_item_cmds
from templates.general import un_bank_items
import commands as cmd
import asyncio

# Target item
target_item = "Alden's Liberation Armor"
target_qty = 1

label_main = "MAIN_CHECK"
private_room_number = 99999

# Whitelist drops dari Alden's_Liberation_Armor.gbot
white_list_items = [
    "Alden's Liberation Armor",
    "Champion Lynaria Armor",
    "Valen's Knightly Armor",
    "Enthralling Gem Shard",
    "Bocklin Ornament",
    "Thronekeeper's Rune",
    "Victorious' Golden Scale",
    "Monster Blood",
    "King Alteon's Armor Fragment",
    "Gold Voucher 100k"
]

# Inisialisasi bot
b = Bot(
    roomNumber=private_room_number,
    itemsDropWhiteList=white_list_items,
    cmdDelay=500,
    showLog=True,
    showDebug=False,
    showChat=True
)

# Ganti username, password, dan server sesuai akun Anda
b.set_login_info("u", "p", "twilly")

# Susunan command (dikonversi 1:1 dari Alden's_Liberation_Armor.gbot)
b.add_cmds([
    *un_bank_items(white_list_items),
    cmd.SleepCmd(1000),

    cmd.LabelCmd(label_main),

    # 1. Cek Champion Lynaria Armor
    cmd.IsInInvCmd(itemName="Champion Lynaria Armor", itemQty=1, operator="<"),
    cmd.ToLabelCmd("CHAMPION LYNARIA ARMOR"),

    # 2. Cek Valen's Knightly Armor
    cmd.IsInInvCmd(itemName="Valen's Knightly Armor", itemQty=1, operator="<"),
    cmd.ToLabelCmd("VALEN'S KNIGHTLY ARMOR"),

    # 3. Cek Enthralling Gem Shard (80x)
    cmd.IsInInvCmd(itemName="Enthralling Gem Shard", itemQty=80, operator="<"),
    cmd.ToLabelCmd("ENTHRALLING GEM SHARD"),

    # 4. Cek Bocklin Ornament (60x)
    cmd.IsInInvCmd(itemName="Bocklin Ornament", itemQty=60, operator="<"),
    cmd.ToLabelCmd("BOCKLIN ORNAMENT"),

    # 5. Cek Thronekeeper's Rune (100x)
    cmd.IsInInvCmd(itemName="Thronekeeper's Rune", itemQty=100, operator="<"),
    cmd.ToLabelCmd("THRONEKEEPER'S RUNE"),

    # 6. Cek King Alteon's Armor Fragment (20x)
    cmd.IsInInvCmd(itemName="King Alteon's Armor Fragment", itemQty=20, operator="<"),
    cmd.ToLabelCmd("KING ALTEON'S ARMOR FRAGMENT"),

    # 7. Cek Gold Voucher 100k (20x)
    cmd.IsInInvCmd(itemName="Gold Voucher 100k", itemQty=20, operator="<"),
    cmd.ToLabelCmd("GOLD VOUCHER 100K"),

    # Jika semua bahan sudah lengkap, beli Alden's Liberation Armor
    cmd.JoinMapCmd("bocklinsanctum", private_room_number),
    cmd.JumpCmd("Enter", "Spawn"),
    cmd.BuyItemCmd(item_name="Alden's Liberation Armor", shop_id=2578, qty=1),
    cmd.SleepCmd(2000),
    cmd.StopBotCmd(msg=f"Selamat! {target_item} berhasil didapatkan!"),

    # =========================================================================
    # LABEL: ENTHRALLING GEM SHARD
    # =========================================================================
    cmd.LabelCmd("ENTHRALLING GEM SHARD"),
    # Non-Member: Quest 10240 / Member: Quest 10242
    cmd.IsNotMemberCmd(),
    cmd.RegisterQuestCmd(10240),
    cmd.IsMemberCmd(),
    cmd.RegisterQuestCmd(10242),

    # Hunt Undead's Flag (9x)
    *hunt_item_cmds(
        item_name="Undead's Flag",
        item_qty=9,
        map_name="bocklingrove",
        room_number=private_room_number,
        cell="r8",
        pad="Left",
        monster_name="*"
    ),
    # Hunt Wraith's Scream (6x)
    *hunt_item_cmds(
        item_name="Wraith's Scream",
        item_qty=6,
        map_name="bocklingrove",
        room_number=private_room_number,
        cell="r9",
        pad="Left",
        monster_name="*"
    ),
    # Hunt Necromancer's Coin (1x)
    *hunt_item_cmds(
        item_name="Necromancer's Coin",
        item_qty=1,
        map_name="bocklingrove",
        room_number=private_room_number,
        cell="r10",
        pad="Left",
        monster_name="Elder Necromancer"
    ),
    cmd.ToLabelCmd(label_main),

    # =========================================================================
    # LABEL: BOCKLIN ORNAMENT
    # =========================================================================
    cmd.LabelCmd("BOCKLIN ORNAMENT"),
    # Non-Member: Quest 10253 / Member: Quest 10255
    cmd.IsNotMemberCmd(),
    cmd.RegisterQuestCmd(10253),
    cmd.IsMemberCmd(),
    cmd.RegisterQuestCmd(10255),

    # Hunt Twisted Arms (50x)
    *hunt_item_cmds(
        item_name="Twisted Arms",
        item_qty=50,
        map_name="bocklincastle",
        room_number=private_room_number,
        cell="r8",
        pad="Top",
        monster_name="*"
    ),
    # Hunt Wreath of Aster (25x)
    *hunt_item_cmds(
        item_name="Wreath of Aster",
        item_qty=25,
        map_name="bocklincastle",
        room_number=private_room_number,
        cell="r9",
        pad="Bottom",
        monster_name="*"
    ),
    # Hunt Golden Anjou (1x)
    *hunt_item_cmds(
        item_name="Golden Anjou",
        item_qty=1,
        map_name="bocklincastle",
        room_number=private_room_number,
        cell="r10",
        pad="Left",
        monster_name="*"
    ),
    cmd.ToLabelCmd(label_main),

    # =========================================================================
    # LABEL: THRONEKEEPER'S RUNE
    # =========================================================================
    cmd.LabelCmd("THRONEKEEPER'S RUNE"),
    # Non-Member: Quest 10266 / Member: Quest 10267
    cmd.IsNotMemberCmd(),
    cmd.RegisterQuestCmd(10266),
    cmd.IsMemberCmd(),
    cmd.RegisterQuestCmd(10267),

    # Hunt Black Armorial Fleur (1x)
    *hunt_item_cmds(
        item_name="Black Armorial Fleur",
        item_qty=1,
        map_name="bocklinsanctum",
        room_number=private_room_number,
        cell="r10",
        pad="Left",
        monster_name="*"
    ),
    cmd.ToLabelCmd(label_main),

    # =========================================================================
    # LABEL: GOLD VOUCHER 100K
    # =========================================================================
    cmd.LabelCmd("GOLD VOUCHER 100K"),
    cmd.JoinMapCmd("thelimacity", private_room_number),
    cmd.JumpCmd("Enter", "Spawn"),
    cmd.BuyItemCmd(item_name="Gold Voucher 100k", shop_id=2617, qty=1),
    cmd.SleepCmd(500),
    cmd.ToLabelCmd(label_main),

    # =========================================================================
    # LABEL: CHAMPION LYNARIA ARMOR
    # =========================================================================
    cmd.LabelCmd("CHAMPION LYNARIA ARMOR"),
    cmd.IsInInvCmd(itemName="Enthralling Gem Shard", itemQty=80, operator="<"),
    cmd.ToLabelCmd("ENTHRALLING GEM SHARD"),

    *hunt_item_cmds(
        item_name="Victorious' Golden Scale",
        item_qty=1,
        map_name="darkplane",
        room_number=private_room_number,
        cell="r8",
        pad="Left",
        monster_name="*"
    ),

    cmd.IsInInvCmd(itemName="Gold Voucher 100k", itemQty=8, operator="<"),
    cmd.ToLabelCmd("GOLD VOUCHER 100K"),

    cmd.JoinMapCmd("bocklingrove", private_room_number),
    cmd.JumpCmd("Enter", "Spawn"),
    cmd.BuyItemCmd(item_name="Champion Lynaria Armor", shop_id=2576, qty=1),
    cmd.SleepCmd(1000),
    cmd.ToLabelCmd(label_main),

    # =========================================================================
    # LABEL: VALEN'S KNIGHTLY ARMOR
    # =========================================================================
    cmd.LabelCmd("VALEN'S KNIGHTLY ARMOR"),
    cmd.IsInInvCmd(itemName="Bocklin Ornament", itemQty=60, operator="<"),
    cmd.ToLabelCmd("BOCKLIN ORNAMENT"),

    *hunt_item_cmds(
        item_name="Monster Blood",
        item_qty=1,
        map_name="ebondungeon",
        room_number=private_room_number,
        cell="r7",
        pad="Left",
        monster_name="*"
    ),

    cmd.IsInInvCmd(itemName="Gold Voucher 100k", itemQty=8, operator="<"),
    cmd.ToLabelCmd("GOLD VOUCHER 100K"),

    cmd.JoinMapCmd("bocklincastle", private_room_number),
    cmd.JumpCmd("Enter", "Spawn"),
    cmd.BuyItemCmd(item_name="Valen's Knightly Armor", shop_id=2577, qty=1),
    cmd.SleepCmd(1000),
    cmd.ToLabelCmd(label_main),

    # =========================================================================
    # LABEL: KING ALTEON'S ARMOR FRAGMENT
    # =========================================================================
    cmd.LabelCmd("KING ALTEON'S ARMOR FRAGMENT"),
    *hunt_item_cmds(
        item_name="King Alteon's Armor Fragment",
        item_qty=20,
        map_name="alteonfight",
        room_number=private_room_number,
        cell="r2",
        pad="Left",
        monster_name="*"
    ),
    cmd.ToLabelCmd(label_main),
])

# Jalankan bot
if __name__ == "__main__":
    asyncio.run(b.start_bot())
