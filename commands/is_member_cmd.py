from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand

class IsMemberCmd(BaseCommand):
    skip_delay = True
    
    async def execute(self, bot: Bot, cmd: Command):
        if not bot.player.is_member:
            bot.index += 1
        
    def to_string(self):
        return "Is Member"
