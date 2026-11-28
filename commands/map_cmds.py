import asyncio
import random
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class MoveToCellLoopCmd(BaseCommand):
    skip_delay = True

    def __init__(
        self,
        cell: str = "Enter",
        pad: str = "Spawn",
        target: str = "*",
        stop: bool = False,
        maxcell: int = 5,
    ):
        self.cell = cell
        self.pad = pad
        self.target = target
        self.stop = stop
        self.maxcell = maxcell

    async def execute(self, bot: Bot, cmd: Command):
        existing = getattr(bot, "move_cell_task", None)
        if existing and not existing.done():
            existing.cancel()
            bot.move_cell_task = None

        if self.stop:
            return

        cells = [c.strip() for c in bot.resolve_vars(self.cell).split(",") if c.strip()] or ["Enter"]
        pads = [p.strip() for p in bot.resolve_vars(self.pad).split(",") if p.strip()] or ["Left"]
        target = bot.resolve_vars(self.target)

        if target and target != "*":
            mon_cells = cmd.get_monster_cells(target)
            if mon_cells:
                cells = mon_cells

        limit = min(len(cells), max(1, int(self.maxcell)))

        async def _loop():
            i = 0
            delay_s = max(0.05, bot.cmdDelay / 1000)
            while cmd.is_still_connected():
                if cmd.is_monster_available(target):
                    await asyncio.sleep(delay_s)
                    continue
                target_cell = cells[i]
                target_pad = pads[i] if i < len(pads) else "Left"
                if str(bot.player.CELL or "").lower() != target_cell.lower():
                    await cmd.jump_cell(target_cell, target_pad)
                await asyncio.sleep(0.1)
                i = (i + 1) % limit

        bot.move_cell_task = asyncio.create_task(_loop())

    def to_string(self):
        if self.stop:
            return "Stop Cell Jump"
        if self.target and self.target != "*":
            return f"Start Jump and Find : {self.target}"
        return f"Start Jump between : {self.cell.replace(',', '|')}"


class SetSpawnCmd(BaseCommand):
    skip_delay = True

    async def execute(self, bot: Bot, cmd: Command):
        bot.respawn_cell_pad = [bot.player.CELL, bot.player.PAD]

    def to_string(self):
        return "Set Spawnpoint"


class TravelCmd(BaseCommand):
    def __init__(self, map_name: str, cell: str = "Enter", pad: str = "Spawn"):
        self.map_name = map_name
        self.cell = cell
        self.pad = pad

    async def execute(self, bot: Bot, cmd: Command):
        map_name = bot.resolve_vars(self.map_name)
        cell = bot.resolve_vars(self.cell)
        pad = bot.resolve_vars(self.pad)
        base_map = map_name.split("-", 1)[0].lower()

        if bot.strMapName.lower() != base_map:
            await cmd.join_map(map_name)
            for _ in range(80):
                if not bot.is_joining_map and bot.strMapName.lower() == base_map:
                    break
                await asyncio.sleep(0.25)
        if cell:
            await cmd.jump_cell(cell, pad or "Spawn")

    def to_string(self):
        return f"Travel: {self.map_name}, {self.cell}, {self.pad}"


class YulgarCmd(BaseCommand):
    async def execute(self, bot: Bot, cmd: Command):
        if bot.strMapName.lower() != "yulgar":
            await cmd.join_map("yulgar")
            for _ in range(80):
                if not bot.is_joining_map and bot.strMapName.lower() == "yulgar":
                    break
                await asyncio.sleep(0.25)
            await cmd.jump_cell("Enter", "Spawn")
        rx = random.randint(150, 700)
        ry = random.randint(320, 450)
        await cmd.walk_to(rx, ry)
        bot.stop_bot(user_triggered=True)

    def to_string(self):
        return "Join yulgar"
