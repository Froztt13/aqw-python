import asyncio
from typing import Optional
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class JoinMapCmd(BaseCommand):
    def __init__(
        self,
        mapName: str,
        roomNumber: Optional[int] = None,
        safeLeave: bool = True,
        cell: Optional[str] = None,
        pad: str = "Left",
        tries: int = 1,
        map_swf: str = "",
    ):
        self.mapName = mapName
        self.roomNumber = roomNumber
        self.safeLeave = safeLeave
        self.cell = cell
        self.pad = pad
        self.tries = tries
        self.map_swf = map_swf

    async def execute(self, bot: Bot, cmd: Command):
        map_name = bot.resolve_vars(self.mapName)
        base_map = map_name.split("-", 1)[0].lower()
        attempts = max(1, int(self.tries))

        for _ in range(attempts):
            if not cmd.is_still_connected():
                return
            if bot.strMapName.lower() == base_map and not bot.is_joining_map:
                break
            await cmd.join_map(map_name, self.roomNumber, self.safeLeave)
            if self.cell is not None or attempts > 1:
                for _ in range(60):
                    if not cmd.is_still_connected():
                        return
                    if not bot.is_joining_map and bot.strMapName.lower() == base_map:
                        break
                    await asyncio.sleep(0.25)

        if self.cell is not None and bot.strMapName.lower() == base_map:
            target_cell = bot.resolve_vars(self.cell)
            target_pad = bot.resolve_vars(self.pad) or "Left"
            if target_cell:
                for _ in range(5):
                    if not cmd.is_still_connected():
                        return
                    if (
                        str(bot.player.CELL or "").lower() == target_cell.lower()
                        and str(bot.player.PAD or "").lower() == target_pad.lower()
                    ):
                        break
                    await cmd.jump_cell(target_cell, target_pad)
                    await asyncio.sleep(0.5)

    def to_string(self):
        if self.roomNumber is not None:
            return f"Join : {self.mapName}-{self.roomNumber}"
        if self.cell is not None:
            return f"Join : {self.mapName}, {self.cell}, {self.pad}"
        return f"Join : {self.mapName}"
