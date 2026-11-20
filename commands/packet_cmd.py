from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand

class PacketCmd(BaseCommand):
    def __init__(self, packet: str):
        self.packet = packet
        
    async def execute(self, bot: Bot, cmd: Command):
        await cmd.send_packet(self.packet)
        
    def to_string(self):
        return f"Send packet: {self.packet}"
