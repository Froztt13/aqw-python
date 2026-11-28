import asyncio
import json
import random
import re
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


def format_grimoire_packet(bot: Bot, raw_packet: str) -> str:
    """Resolve Grimoire variables and packet placeholders."""
    text = bot.resolve_vars(raw_packet)
    text = (
        text.replace("{ROOM_ID}", str(bot.areaId or 1))
        .replace("{ROOM_NUMBER}", str(bot.roomNumber or 1))
        .replace("PLAYERNAME", str(bot.player.USER or bot.username))
        .replace("{GETMAP}", str(bot.strMapName or ""))
    )
    while "--" in text:
        text = re.sub(r"-{1,}", "-", text)
    text = re.sub(r"(1e)[0-9]+", lambda _m: str(random.randint(1001, 99999)), text, flags=re.IGNORECASE)
    return text


class PacketCmd(BaseCommand):
    def __init__(
        self,
        packet: str,
        spam_times: int = 1,
        delay: int = 1000,
        for_client: bool = False,
    ):
        self.packet = packet
        self.spam_times = spam_times
        self.delay = delay
        self.for_client = for_client

    async def execute(self, bot: Bot, cmd: Command):
        count = max(1, int(self.spam_times))
        for i in range(count):
            if not cmd.is_still_connected():
                break
            text = format_grimoire_packet(bot, self.packet)
            if self.for_client:
                if text.startswith("Level "):
                    lvl = text.split(" ", 1)[1]
                    text = json.dumps({
                        "t": "xt",
                        "b": {"r": -1, "o": {"cmd": "levelUp", "intExpToLevel": "200000", "intLevel": int(lvl)}},
                    })
                await bot.handle_server_response(text)
            else:
                bot.write_message(text)
            if i < count - 1 or self.spam_times > 1:
                await asyncio.sleep(max(0, self.delay) / 1000)

    def to_string(self):
        prefix = "To client" if self.for_client else "Send packet"
        return f"{prefix} [{self.spam_times}x]: {self.packet}"
