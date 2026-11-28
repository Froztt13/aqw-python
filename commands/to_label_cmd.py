from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class ToLabelCmd(BaseCommand):
    skip_delay = True

    def __init__(self, label: str):
        self.label = label.upper()

    async def execute(self, bot: Bot, cmd: Command):
        target_label = bot.resolve_vars(self.label).upper()
        for i, c in enumerate(bot.cmds):
            try:
                s = c.to_string()
                if s and s.upper() == f"[{target_label}]":
                    bot.index = i
                    return
            except Exception:
                pass

    def to_string(self):
        return f"To label : [{self.label}]"
