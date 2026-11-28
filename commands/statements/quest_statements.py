from core.bot import Bot
from core.command import Command
from ._base import StatementBase


class QuestAvailableCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        qid = self.to_int(self.v1(bot), 0)
        return cmd.is_quest_available(qid)

    def to_string(self):
        return f"Quest is available:{self.value1}"


class QuestNotAvailableCmd(StatementBase):
    def __init__(self, value1: str = "0"):
        super().__init__(value1)

    def evaluate(self, bot: Bot, cmd: Command) -> bool:
        qid = self.to_int(self.v1(bot), 0)
        return not cmd.is_quest_available(qid)

    def to_string(self):
        return f"Quest is not available: {self.value1}"
