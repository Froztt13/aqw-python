from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


class AddQuestListCmd(BaseCommand):
    def __init__(self, quest_id: int, item_id: str = None, safe_relogin: bool = False):
        self.quest_id = quest_id
        self.item_id = item_id
        self.safe_relogin = safe_relogin

    async def execute(self, bot: Bot, cmd: Command):
        if self.quest_id not in bot.registered_auto_quest_ids:
            bot.registered_auto_quest_ids.append(self.quest_id)
            bot.gbot_quests.append({
                "quest_id": self.quest_id,
                "item_id": self.item_id,
                "safe_relogin": self.safe_relogin,
            })
            bot.accept_quest(self.quest_id)
        if not bot.is_register_quest_task_running:
            bot.run_register_quest_task()
            bot.is_register_quest_task_running = True

    def to_string(self):
        safe = " [SafeRelogin]" if self.safe_relogin else ""
        item_str = f" {self.item_id}" if self.item_id is not None else ""
        return f"Add Quest list : {self.quest_id}{item_str}{safe}"


class RemoveQuestListCmd(BaseCommand):
    def __init__(self, quest_id: int, item_id: str = None, safe_relogin: bool = False):
        self.quest_id = quest_id
        self.item_id = item_id
        self.safe_relogin = safe_relogin

    async def execute(self, bot: Bot, cmd: Command):
        if self.quest_id in bot.registered_auto_quest_ids:
            bot.registered_auto_quest_ids.remove(self.quest_id)
        bot.gbot_quests = [q for q in bot.gbot_quests if q.get("quest_id") != self.quest_id]

    def to_string(self):
        safe = " [SafeRelogin]" if self.safe_relogin else ""
        item_str = f" {self.item_id}" if self.item_id is not None else ""
        return f"Remove Quest list : {self.quest_id}{item_str}{safe}"
