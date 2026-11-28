import random
from typing import Union
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class WalkCmd(BaseCommand):
    def __init__(
        self,
        x: Union[str, int] = "0",
        y: Union[str, int] = "0",
        speed: int = 8,
        walk_type: str = "Normal",
        wait: int = 5000,
    ):
        self.x = x
        self.y = y
        self.speed = speed
        self.walk_type = walk_type
        self.wait = wait

    async def execute(self, bot: Bot, cmd: Command):
        walk_speed = getattr(bot, "walk_speed", self.speed) or self.speed
        if str(self.walk_type).lower() == "random":
            rx = random.randint(150, 700)
            ry = random.randint(320, 450)
            await cmd.walk_to(rx, ry, walk_speed)
            await cmd.sleep(1000)
        else:
            tx = int(float(bot.resolve_vars(str(self.x))))
            ty = int(float(bot.resolve_vars(str(self.y))))
            await bot.walk_to(tx, ty, walk_speed)

    def to_string(self):
        if str(self.walk_type).lower() == "random":
            return "Walk Randomly"
        return f"Walk : {self.x} {self.y}"
