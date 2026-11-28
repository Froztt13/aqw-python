from core.command import Command
from templates.hunt import hunt_item

ARCHMAGE_WHITELIST = [
    "Mystic Scribing Kit",
    "Semiramis Feather",
    "Mystic Quills",
    "Mystic Shards",
    "Mystic Ink",
    "Prismatic Ether",
    "Celestial Ether",
    "Chaotic Ether",
    "Mortal Ether",
    "Vital Ether",
    "Infernal Ether",
    "Arcane Locus",
    "Sky Locus",
    "Sea Locus",
    "Earth Locus",
    "Fire Locus",
    "Prime Locus Attunement",
    "Unbound Tome",
    "Dragon Runestone",
    "Exalted Paladin Seal",
    "Forsaken Doom Seal",
    "Book of Magus",
    "Scroll of Mystify",
    "Prismatic Seams",
    "Celestial Magia",
    "Mortal Essence",
    "Orthogonal Energy",
    "Book of Fire",
    "Scroll of Fire Storm",
    "ShadowFire Wisps",
    "Spark of Life",
    "Emblazoned Basalt",
    "Dense Dragon Crystal",
    "Book of Ice",
    "Scroll of Frostbite",
    "Ice Diamond",
    "Rimeblossom",
    "Temporal Floe",
    "Starlit Frost",
    "Book of Aether",
    "Scroll of Eclipse",
    "A Fragment of the Beginning",
    "Vital Exanima",
    "Everlight Flame",
    "Book of Arcana",
    "Scroll of Ethereal Curse",
    "Unbound Thread",
    "Elemental Ink",
    "Archmage Ink",
    "Fading Ink"
]

async def craft_scroll(
    cmd: Command,
    scroll_name: str,
    ink_name: str,
    reagent_name: str,
    spell_id: int,
    spell_title: str,
    target_qty: int = 50
):
    """Crafts spellcraft scrolls by farming reagents, purchasing ink, and sending crafting packets."""
    cmd.farming_logger(scroll_name, target_qty)
    await cmd.bank_to_inv([scroll_name, ink_name, reagent_name])
    cmd.add_drop([scroll_name, ink_name, reagent_name])

    while cmd.get_quant_item(scroll_name) < target_qty and cmd.is_still_connected():
        if cmd.get_quant_item(ink_name) < 1:
            if cmd.get_quant_item(reagent_name) < 2:
                await hunt_item(cmd, reagent_name, 2, "bloodtitan", cell="Enter", pad="Spawn")
            await cmd.join_map("spellcraft", 99999)
            await cmd.jump_cell("Enter", "Spawn")
            await cmd.buy_item(549, ink_name, 5)

        await cmd.join_map("spellcraft", 99999)
        await cmd.jump_cell("Enter", "Spawn")
        await cmd.send_packet("%xt%zm%crafting%1%spellOnStart%10%1555%Spell%")
        await cmd.sleep(1000)
        await cmd.send_packet(f"%xt%zm%crafting%1%spellComplete%10%{spell_id}%{spell_title}%")
        await cmd.sleep(1000)

async def tapping_into_the_arcane(cmd: Command, qty: int = 1):
    """Quest 8909 - Rewards Mystic Scribing Kit"""
    target = "Mystic Scribing Kit"
    cmd.farming_logger(target, qty)
    await cmd.bank_to_inv(ARCHMAGE_WHITELIST)
    cmd.add_drop(ARCHMAGE_WHITELIST)

    while cmd.get_quant_item(target) < qty and cmd.is_still_connected():
        await cmd.ensure_accept_quest(8909)

        if cmd.get_quant_item("Semiramis Feather") < 1:
            await cmd.ensure_accept_quest(6286)
            await hunt_item(cmd, "Terrane Defeated", 1, "guardiantree", cell="r12", pad="Left", is_temp=True)
            await cmd.ensure_turn_in_quest(6286)

        if cmd.get_quant_item("Mystic Quills") < 49:
            await hunt_item(cmd, "Mystic Quills", 49, "bloodtitan", cell="Enter", pad="Spawn")

        if cmd.get_quant_item("Mystic Shards") < 49:
            await hunt_item(cmd, "Mystic Shards", 49, "bloodtitan", cell="Enter", pad="Spawn")

        if cmd.get_quant_item("Mystic Ink") < 1:
            await hunt_item(cmd, "Mystic Ink", 1, "deepchaos", cell="Frame4", pad="Left")

        await cmd.ensure_turn_in_quest(8909)

async def aethereal_flow(cmd: Command, qty: int = 1):
    """Quest 8910 - Rewards Prismatic Ether"""
    target = "Prismatic Ether"
    cmd.farming_logger(target, qty)
    await cmd.bank_to_inv(ARCHMAGE_WHITELIST)
    cmd.add_drop(ARCHMAGE_WHITELIST)

    while cmd.get_quant_item(target) < qty and cmd.is_still_connected():
        await cmd.ensure_accept_quest(8910)
        await hunt_item(cmd, "Celestial Ether", 1, "celestialarenad", cell="r10", pad="Left")
        await hunt_item(cmd, "Chaotic Ether", 1, "eternalchaos", cell="r5", pad="Left")
        await hunt_item(cmd, "Mortal Ether", 1, "shadowattack", cell="Boss", pad="Left")
        await hunt_item(cmd, "Vital Ether", 1, "gaiazor", cell="r8", pad="Left")
        await hunt_item(cmd, "Infernal Ether", 1, "fiendshard", cell="r9", pad="Left", monster_name="Nulgath's Fiend Shard")
        await cmd.ensure_turn_in_quest(8910)

async def tracing_ley_lines(cmd: Command, qty: int = 1):
    """Quest 8911 - Rewards Arcane Locus"""
    target = "Arcane Locus"
    cmd.farming_logger(target, qty)
    await cmd.bank_to_inv(ARCHMAGE_WHITELIST)
    cmd.add_drop(ARCHMAGE_WHITELIST)

    while cmd.get_quant_item(target) < qty and cmd.is_still_connected():
        await cmd.ensure_accept_quest(8911)
        await hunt_item(cmd, "Sky Locus", 1, "skytower", cell="r13", pad="Bottom")
        await hunt_item(cmd, "Sea Locus", 1, "natatorium", cell="r2", pad="Down")
        await hunt_item(cmd, "Earth Locus", 1, "ectocave", cell="Boss", pad="Left")
        await hunt_item(cmd, "Fire Locus", 1, "drakonnan", cell="r10a", pad="Bottom")
        await hunt_item(cmd, "Prime Locus Attunement", 30, "elemental", cell="r5", pad="Left")
        await cmd.ensure_turn_in_quest(8911)

async def thaumaturgy(cmd: Command, qty: int = 1):
    """Quest 8912 - Rewards Unbound Tome"""
    target = "Unbound Tome"
    cmd.farming_logger(target, qty)
    await cmd.bank_to_inv(ARCHMAGE_WHITELIST)
    cmd.add_drop(ARCHMAGE_WHITELIST)

    while cmd.get_quant_item(target) < qty and cmd.is_still_connected():
        if cmd.get_quant_item("Exalted Paladin Seal") < 1:
            await cmd.join_map("darkthronehub", 99999)
            await cmd.buy_item(1308, "Exalted Paladin Seal", 1)

        if cmd.get_quant_item("Forsaken Doom Seal") < 1:
            await cmd.join_map("shadowfall", 99999)
            await cmd.jump_cell("Inside", "Right")
            await cmd.buy_item(89, "Forsaken Doom Seal", 1)

        if cmd.get_quant_item("Dragon Runestone") < 30:
            await cmd.join_map("alchemyacademy", 99999)
            await cmd.buy_item(395, "Dragon Runestone", 30)

        if cmd.get_quant_item("Mystic Scribing Kit") < 1:
            await tapping_into_the_arcane(cmd, 1)

        if cmd.get_quant_item("Prismatic Ether") < 1:
            await aethereal_flow(cmd, 1)

        if cmd.get_quant_item("Arcane Locus") < 1:
            await tracing_ley_lines(cmd, 1)

        await cmd.ensure_accept_quest(8912)
        await cmd.ensure_turn_in_quest(8912)

async def book_of_magus(cmd: Command, qty: int = 1):
    """Quest 8913 - Rewards Book of Magus"""
    target = "Book of Magus"
    cmd.farming_logger(target, qty)
    await cmd.bank_to_inv(ARCHMAGE_WHITELIST)
    cmd.add_drop(ARCHMAGE_WHITELIST)

    while cmd.get_quant_item(target) < qty and cmd.is_still_connected():
        await cmd.ensure_accept_quest(8913)
        await craft_scroll(cmd, "Scroll of Mystify", "Mystic Ink", "Mystic Shards", 2324, "Mystify", 50)
        await hunt_item(cmd, "Prismatic Seams", 250, "streamwar", cell="r3a", pad="Left")
        if cmd.get_quant_item("Unbound Tome") < 1:
            await thaumaturgy(cmd, 1)
        await cmd.ensure_accept_quest(8814)
        await hunt_item(cmd, "Celestial Magia", 50, "timeinn", cell="r6", pad="Left")
        await hunt_item(cmd, "Mortal Essence", 100, "shadowattack", cell="Boss", pad="Left")
        await hunt_item(cmd, "Orthogonal Energy", 150, "shadowsong", cell="r11", pad="Left")
        await cmd.ensure_turn_in_quest(8913)

async def book_of_fire(cmd: Command, qty: int = 1):
    """Quest 8914 - Rewards Book of Fire"""
    target = "Book of Fire"
    cmd.farming_logger(target, qty)
    await cmd.bank_to_inv(ARCHMAGE_WHITELIST)
    cmd.add_drop(ARCHMAGE_WHITELIST)

    while cmd.get_quant_item(target) < qty and cmd.is_still_connected():
        await cmd.ensure_accept_quest(8914)
        await craft_scroll(cmd, "Scroll of Fire Storm", "Archmage Ink", "Mystic Shards", 2343, "Fire Storm", 50)
        await hunt_item(cmd, "ShadowFire Wisps", 200, "fireavatar", cell="r2", pad="Left")
        await hunt_item(cmd, "Spark of Life", 200, "fotia", cell="r5", pad="Left")
        await hunt_item(cmd, "Emblazoned Basalt", 200, "mafic", cell="r12", pad="Left")
        await hunt_item(cmd, "Dense Dragon Crystal", 200, "underlair", cell="r6", pad="Left")
        await cmd.ensure_turn_in_quest(8914)

async def book_of_ice(cmd: Command, qty: int = 1):
    """Quest 8915 - Rewards Book of Ice"""
    target = "Book of Ice"
    cmd.farming_logger(target, qty)
    await cmd.bank_to_inv(ARCHMAGE_WHITELIST)
    cmd.add_drop(ARCHMAGE_WHITELIST)

    while cmd.get_quant_item(target) < qty and cmd.is_still_connected():
        await cmd.ensure_accept_quest(8915)
        await craft_scroll(cmd, "Scroll of Frostbite", "Elemental Ink", "Mystic Quills", 2318, "Frostbite", 50)
        
        while cmd.get_quant_item("Ice Diamond") < 100 and cmd.is_still_connected():
            await cmd.ensure_accept_quest(7279)
            await hunt_item(cmd, "Frozen Coal", 10, "kingcoal", cell="r1", pad="Right", is_temp=True)
            await cmd.ensure_turn_in_quest(7279)
            
        await hunt_item(cmd, "Rimeblossom", 100, "icepike", cell="r14", pad="Right")
        await hunt_item(cmd, "Starlit Frost", 100, "icepike", cell="r15", pad="Left")
        await hunt_item(cmd, "Temporal Floe", 100, "icedungeon", cell="r23", pad="Left")
        await cmd.ensure_turn_in_quest(8915)

async def book_of_aether(cmd: Command, qty: int = 1):
    """Quest 8916 - Rewards Book of Aether"""
    target = "Book of Aether"
    cmd.farming_logger(target, qty)
    await cmd.bank_to_inv(ARCHMAGE_WHITELIST)
    cmd.add_drop(ARCHMAGE_WHITELIST)

    while cmd.get_quant_item(target) < qty and cmd.is_still_connected():
        await cmd.ensure_accept_quest(8916)
        await craft_scroll(cmd, "Scroll of Eclipse", "Fading Ink", "Mystic Quills", 2312, "Eclipse", 50)
        await hunt_item(cmd, "A Fragment of the Beginning", 1, "streamwar", cell="r5", pad="Left")
        await hunt_item(cmd, "Vital Exanima", 1, "dage", cell="Boss", pad="Right")
        await hunt_item(cmd, "Everlight Flame", 1, "fireavatar", cell="r9", pad="Left", monster_name="Avatar Tyndarius")
        await cmd.ensure_turn_in_quest(8916)

async def book_of_arcana(cmd: Command, qty: int = 1):
    """Quest 8917 - Rewards Book of Arcana"""
    target = "Book of Arcana"
    cmd.farming_logger(target, qty)
    await cmd.bank_to_inv(ARCHMAGE_WHITELIST)
    cmd.add_drop(ARCHMAGE_WHITELIST)

    while cmd.get_quant_item(target) < qty and cmd.is_still_connected():
        await cmd.ensure_accept_quest(8917)
        await craft_scroll(cmd, "Scroll of Ethereal Curse", "Archmage Ink", "Mystic Shards", 2348, "Etheral Curse", 50)
        await cmd.ensure_turn_in_quest(8917)

async def unbound_thread(cmd: Command, qty: int = 100):
    """Quest 8869 - Rewards Unbound Thread"""
    target = "Unbound Thread"
    cmd.farming_logger(target, qty)
    await cmd.bank_to_inv(ARCHMAGE_WHITELIST)
    cmd.add_drop(ARCHMAGE_WHITELIST)

    while cmd.get_quant_item(target) < qty and cmd.is_still_connected():
        await cmd.ensure_accept_quest(8869)
        await hunt_item(cmd, "Armor Scrap", 8, "deadlines", cell="r5", pad="Left", is_temp=True)
        await hunt_item(cmd, "Captured Mana", 8, "deadlines", cell="r7", pad="Left", is_temp=True)
        await hunt_item(cmd, "Eternal Dragon Scale", 1, "deadlines", cell="r10", pad="Left", is_temp=True)
        await cmd.ensure_turn_in_quest(8869)
