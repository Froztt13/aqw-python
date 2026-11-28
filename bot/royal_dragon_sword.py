from core.bot import Bot
from core.command import Command
from templates.hunt import hunt_item

target_item = "Royal Dragon Sword"
target_qty = 1

whitelist = [
    "Royal Dragon Sword",
    "Endured Against the Defiler",
    "Endured Against the Monster King",
    "Endured Against a Fallen Friend",
    "Endured Against Chaos",
    "Endured Against the Great Dragon"
]

hunt_tasks = [
    {
        "item_name": "Endured Against the Monster King",
        "item_qty": 90,
        "map_name": "ebondungeon",
        "cell": "r7",
        "pad": "Left",
        "monster_name": "*",
    },
    {
        "item_name": "Endured Against a Fallen Friend",
        "item_qty": 100,
        "map_name": "sepulchurebattle",
        "cell": "Enter",
        "pad": "Spawn",
        "monster_name": "*",
    },
    {
        "item_name": "Endured Against Chaos",
        "item_qty": 113,
        "map_name": "chaosboss",
        "cell": "r2",
        "pad": "Spawn",
        "monster_name": "*",
    },
    {
        "item_name": "Endured Against the Great Dragon",
        "item_qty": 70,
        "map_name": "naoisegrave",
        "cell": "r10",
        "pad": "Left",
        "monster_name": "*",
    },
    {
        "item_name": "Endured Against the Defiler",
        "item_qty": 100,
        "map_name": "infernalarena",
        "cell": "r16",
        "pad": "Top",
        "monster_name": "*",
    },
]

async def main(cmd: Command):
    private_room_number = 99999

    await cmd.bank_to_inv(whitelist)

    while cmd.is_in_inventory(target_item, target_qty, "<") and cmd.is_still_connected():
        await cmd.ensure_accept_quest(10442)

        if cmd.can_turnin_quest(10442):
            await cmd.ensure_turn_in_quest(10442)
            await cmd.ensure_accept_quest(10442)

        cmd.farming_logger(target_item, target_qty)

        for task in hunt_tasks:
            if not cmd.is_still_connected():
                return
            await hunt_item(
                cmd,
                item_name=task["item_name"],
                item_qty=task["item_qty"],
                map_name=task["map_name"],
                room_number=private_room_number,
                cell=task["cell"],
                pad=task["pad"],
                monster_name=task["monster_name"],
                farming_logger=True,
                skill_list=[1, 2, 3, 4],  # Void Highlord skills rotation
            )

        if cmd.can_turnin_quest(10442):
            await cmd.ensure_turn_in_quest(10442)

if __name__ == "__main__":
    import asyncio
    b = Bot(
        itemsDropWhiteList=whitelist,
        cmdDelay=600,
        showLog=True,
        showDebug=False,
        showChat=True,
        autoRelogin=True,
        isScriptable=True
    )
    b.set_login_info("u", "p", "twilly")
    asyncio.run(b.start_bot(main))
