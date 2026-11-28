import ast
import asyncio
import operator
import os
import re
from datetime import datetime
from typing import Optional, Union
from colorama import Fore
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand
from commands.packet_cmd import format_grimoire_packet
from model.faction import Faction
from model.inventory import ItemInventory


_SAFE_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.floordiv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}
_SAFE_UNARYOPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _eval_int_expr(expr: str) -> Optional[int]:
    """Safely evaluate integer arithmetic expressions like '5+2' or '-3'."""
    expr = expr.strip()
    if not expr:
        return None
    try:
        return int(expr)
    except ValueError:
        pass
    try:
        node = ast.parse(expr, mode="eval").body
    except SyntaxError:
        return None

    def _eval(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return int(n.value)
        if isinstance(n, ast.UnaryOp) and type(n.op) in _SAFE_UNARYOPS:
            return _SAFE_UNARYOPS[type(n.op)](_eval(n.operand))
        if isinstance(n, ast.BinOp) and type(n.op) in _SAFE_BINOPS:
            return _SAFE_BINOPS[type(n.op)](_eval(n.left), _eval(n.right))
        raise ValueError("Unsupported AST node")

    try:
        return int(_eval(node))
    except Exception:
        return None


class BackgroundPacketCmd(BaseCommand):
    skip_delay = True

    def __init__(self, action: Union[str, int] = "ADD", label: str = "", packet: str = "", delay: int = 500):
        self.action = str(action)
        self.label = label
        self.packet = packet
        self.delay = delay

    async def execute(self, bot: Bot, cmd: Command):
        act = self.action.strip().upper()
        key = self.label or self.packet
        existing = bot.background_spammers.get(key)
        if act in ("1", "STOP"):
            if existing and not existing.done():
                existing.cancel()
            bot.background_spammers.pop(key, None)
            return

        if existing and not existing.done():
            existing.cancel()

        async def _spam():
            while cmd.is_still_connected():
                pkt = format_grimoire_packet(bot, self.packet)
                bot.write_message(pkt)
                await asyncio.sleep(max(0.05, self.delay / 1000))

        bot.background_spammers[key] = asyncio.create_task(_spam())

    def to_string(self):
        act = "STOP" if self.action.strip().upper() in ("1", "STOP") else "ADD"
        return f"Spammer [{act}]: {self.label}"


class BankListCmd(BaseCommand):
    skip_delay = True

    async def execute(self, bot: Bot, cmd: Command):
        pass

    def to_string(self):
        return "Bank Item list"


class BeepCmd(BaseCommand):
    skip_delay = True

    def __init__(self, times: int = 10):
        self.times = times

    async def execute(self, bot: Bot, cmd: Command):
        for _ in range(max(0, int(self.times))):
            print("\a", end="", flush=True)

    def to_string(self):
        return f"Beep {self.times} Times"


class BlankCmd(BaseCommand):
    skip_delay = True

    def __init__(self, text: str = "", alpha: int = 255, r: int = 220, g: int = 220, b: int = 220):
        self.text = text
        self.alpha = alpha
        self.r = r
        self.g = g
        self.b = b

    async def execute(self, bot: Bot, cmd: Command):
        pass

    def to_string(self):
        return self.text or ""


class BotDelayCmd(BaseCommand):
    skip_delay = True

    def __init__(self, delay: int):
        self.delay = delay

    async def execute(self, bot: Bot, cmd: Command):
        bot.cmdDelay = int(self.delay)

    def to_string(self):
        return f"Set bot delay: {self.delay}"


class ChangeCmd(BaseCommand):
    skip_delay = True

    def __init__(self, guild: bool = False, text: str = ""):
        self.guild = guild
        self.text = text

    async def execute(self, bot: Bot, cmd: Command):
        if self.guild:
            bot.custom_guild = self.text
        else:
            bot.custom_name = self.text

    def to_string(self):
        return f"Guild: {self.text}" if self.guild else f"Name: {self.text}"


class ClearTempCmd(BaseCommand):
    skip_delay = True

    async def execute(self, bot: Bot, cmd: Command):
        bot.temp_ints.clear()
        bot.temp_vars.clear()

    def to_string(self):
        return "Clear TempVar"


class ClientMessageCmd(BaseCommand):
    skip_delay = True

    def __init__(
        self,
        messages: str = "",
        is_warning: bool = False,
        msg_type: str = "server",
        sender_name: str = "SERVER",
        hex_color: str = "",
    ):
        self.messages = messages
        self.is_warning = is_warning
        self.msg_type = msg_type
        self.sender_name = sender_name
        self.hex_color = hex_color

    async def execute(self, bot: Bot, cmd: Command):
        msg = bot.resolve_vars(self.messages)
        color = Fore.RED if self.is_warning else Fore.CYAN
        print(f"{color}[{self.sender_name}] {msg}{Fore.RESET}")

    def to_string(self):
        warn = "warning" if self.is_warning else "info"
        return f"Send {warn} : {self.messages}"


class GotoPlayerCmd(BaseCommand):
    def __init__(self, player_name: str):
        self.player_name = player_name

    async def execute(self, bot: Bot, cmd: Command):
        target = bot.resolve_vars(self.player_name)
        await cmd.goto_player(target)
        for _ in range(40):
            if cmd.get_player_in_map(target) and not bot.is_joining_map:
                break
            await asyncio.sleep(0.25)

    def to_string(self):
        return f"Goto player: {self.player_name}"


class IndexCmd(BaseCommand):
    skip_delay = True

    def __init__(self, index_type: Union[str, int] = "Goto", index: int = 0, index_string: str = ""):
        self.index_type = str(index_type)
        self.index = index
        self.index_string = index_string

    async def execute(self, bot: Bot, cmd: Command):
        idx = int(self.index)
        if self.index_string:
            resolved = bot.resolve_vars(self.index_string)
            parsed = _eval_int_expr(resolved)
            if parsed is not None:
                idx = parsed

        t = self.index_type.strip().lower()
        if t in ("1", "down"):
            delta = idx - 1
            if delta > 0 and (bot.index + delta) < len(bot.cmds):
                bot.index += delta
        elif t in ("0", "up"):
            delta = idx + 1
            if delta > 0:
                bot.index = max(-1, bot.index - delta)
        else:
            # Goto (Grimoire uses index - 1 because loop increments index afterwards)
            bot.index = max(-1, idx - 1)

    def to_string(self):
        t = self.index_type.strip().lower()
        if t in ("1", "down"):
            return f"Index down: {self.index}"
        if t in ("0", "up"):
            return f"Index up: {self.index}"
        return f"Goto index: {self.index_string or self.index}"


class IntCmd(BaseCommand):
    skip_delay = True

    def __init__(self, int_type: Union[str, int] = "Set", int_name: str = "", value: int = 0):
        self.int_type = str(int_type)
        self.int_name = int_name
        self.value = value

    async def execute(self, bot: Bot, cmd: Command):
        if self.int_name not in bot.temp_ints:
            bot.temp_ints[self.int_name] = 0
        t = self.int_type.strip().lower()
        if t in ("0", "set"):
            bot.temp_ints[self.int_name] = int(self.value)
        elif t in ("1", "upper"):
            bot.temp_ints[self.int_name] += 1
        else:
            bot.temp_ints[self.int_name] -= 1

    def to_string(self):
        t = self.int_type.strip().lower()
        if t in ("0", "set"):
            return f"Set {self.int_name}: {self.value}"
        if t in ("1", "upper"):
            return f"Increase {self.int_name} by 1"
        return f"Decrease {self.int_name} by 1"


class Int2Cmd(BaseCommand):
    skip_delay = True

    def __init__(self, int_key: str = "", value: str = "0"):
        self.int_key = int_key
        self.value = str(value)
        self._current_value: Optional[int] = None

    async def execute(self, bot: Bot, cmd: Command):
        resolved = bot.resolve_vars(self.value)
        val = _eval_int_expr(resolved)
        if val is None:
            return
        bot.temp_ints[self.int_key] = val
        self._current_value = val

    def to_string(self):
        suffix = f" => {self._current_value}" if self._current_value is not None else ""
        return f"Set Int [{self.int_key}] : {self.value}{suffix}"


class LoadBotCmd(BaseCommand):
    skip_delay = True

    def __init__(
        self,
        bot_file_name: str = "",
        bot_file_path: str = "",
        pass_drop_list: bool = True,
        pass_skill_preset: bool = False,
    ):
        self.bot_file_name = bot_file_name
        self.bot_file_path = bot_file_path
        self.pass_drop_list = pass_drop_list
        self.pass_skill_preset = pass_skill_preset

    async def execute(self, bot: Bot, cmd: Command):
        from gbot.loader import apply_gbot_to_bot, parse_gbot

        path = bot.resolve_vars(self.bot_file_path or self.bot_file_name)
        if path and not os.path.exists(path):
            base_dir = getattr(bot, "gbot_base_dir", "")
            if base_dir:
                candidate = os.path.join(base_dir, path)
                if os.path.exists(candidate):
                    path = candidate
        if not path or not os.path.exists(path):
            print(Fore.YELLOW + f"[CmdLoadBot] Bot file not found: {path}" + Fore.RESET)
            return

        bot.config_stack.append({
            "cmds": list(bot.cmds),
            "index": bot.index,
            "drops": list(bot.items_drop_whitelist),
            "gbot_skills": list(bot.gbot_skills),
            "active_skill_set": bot.active_skill_set,
            "quests": list(bot.registered_auto_quest_ids),
        })

        new_cfg = parse_gbot(path)
        apply_gbot_to_bot(
            bot,
            new_cfg,
            pass_drop_list=self.pass_drop_list,
            pass_skill_preset=self.pass_skill_preset,
        )
        bot.index = -1

    def to_string(self):
        return f"Load bot: {self.bot_file_name or self.bot_file_path}"


class LogCmd(BaseCommand):
    skip_delay = True

    def __init__(self, text: str = "", debug: bool = False, mod_message: bool = False):
        self.text = text
        self.debug = debug
        self.mod_message = mod_message

    def _format_text(self, bot: Bot) -> str:
        txt = bot.resolve_vars(self.text)
        txt = (
            txt.replace("{USERNAME}", str(bot.player.USER or bot.username))
            .replace("{MAP}", str(bot.strMapName or ""))
            .replace("{ROOM_ID}", str(bot.areaId or ""))
            .replace("{ROOM_NUM}", str(bot.roomNumber or ""))
            .replace("{GOLD}", str(bot.player.GOLD))
            .replace("{LEVEL}", str(bot.player.LEVEL))
            .replace("{CELL}", str(bot.player.CELL))
            .replace("{PAD}", str(bot.player.PAD))
            .replace("{HEALTH}", str(bot.player.CURRENT_HP))
            .replace("{MANA}", str(bot.player.MANA))
            .replace("{TIME}", datetime.now().strftime("%H:%M:%S"))
            .replace("{TIME: 12}", datetime.now().strftime("%I:%M:%S %p"))
            .replace("{TIME: 24}", datetime.now().strftime("%H:%M:%S"))
        )

        def _inv_item(name: str) -> ItemInventory:
            return bot.player.get_item_inventory(name) or ItemInventory({})

        def _faction(name: str) -> Faction:
            for fac in bot.player.FACTIONS:
                if fac.faction_name == name.lower().strip():
                    return fac
            return Faction({})

        txt = re.sub(r"\{ITEM:\s*(.*?)\}", lambda m: str(_inv_item(m.group(1)).qty), txt, flags=re.IGNORECASE)
        txt = re.sub(r"\{ITEM MAX:\s*(.*?)\}", lambda m: str(_inv_item(m.group(1)).stackable), txt, flags=re.IGNORECASE)
        txt = re.sub(r"\{REP CURRENT:\s*(.*?)\}", lambda m: str(_faction(m.group(1)).get_rep()), txt, flags=re.IGNORECASE)
        txt = re.sub(r"\{REP TOTAL:\s*(.*?)\}", lambda m: str(_faction(m.group(1)).get_rep()), txt, flags=re.IGNORECASE)
        txt = re.sub(r"\{REP RANK:\s*(.*?)\}", lambda m: str(_faction(m.group(1)).get_rank()), txt, flags=re.IGNORECASE)
        txt = re.sub(
            r"\{INT VALUE:\s*(.*?)\}",
            lambda m: str(bot.temp_ints.get(m.group(1).strip(), 0)),
            txt,
            flags=re.IGNORECASE,
        )
        clean = txt.split("\\", 1)[0].replace(">", "").replace("<", "")
        return clean

    async def execute(self, bot: Bot, cmd: Command):
        msg = self._format_text(bot)
        if self.debug:
            bot.debug(msg)
        else:
            print(Fore.GREEN + f"[{datetime.now().strftime('%H:%M:%S')}] [LOG] {msg}" + Fore.RESET)

    def to_string(self):
        kind = "Debug" if self.debug else "Script"
        action = "Clear" if "{CLEAR}" in (self.text or "") else "Log"
        return f"{action} {kind}: {self.text}"


class LogoutCmd(BaseCommand):
    async def execute(self, bot: Bot, cmd: Command):
        bot.stop_bot(user_triggered=True)

    def to_string(self):
        return "Logout"


class PacketDelayCmd(BaseCommand):
    skip_delay = True

    def __init__(self, packet: str, delay: int = 1000, client: bool = False):
        self.packet = packet
        self.delay = delay
        self.client = client

    async def execute(self, bot: Bot, cmd: Command):
        text = format_grimoire_packet(bot, self.packet)
        await asyncio.sleep(max(0, int(self.delay)) / 1000)
        if self.client:
            await bot.handle_server_response(text)
        else:
            bot.write_message(text)

    def to_string(self):
        prefix = "Send delayed client packet" if self.client else "Send delayed packet"
        return f"{prefix}: {self.packet}"


class PacketSpammerCmd(BaseCommand):
    skip_delay = True

    def __init__(self, cmd_type: Union[str, int] = "Start", packet: str = "", delay: int = 500):
        self.cmd_type = str(cmd_type)
        self.packet = packet
        self.delay = delay

    def _start_spammer(self, bot: Bot, cmd: Command):
        existing = bot.packet_spammer_task
        if existing and not existing.done():
            existing.cancel()

        async def _run():
            while cmd.is_still_connected():
                for raw in list(bot.packet_spammer_items):
                    if not cmd.is_still_connected():
                        break
                    bot.write_message(format_grimoire_packet(bot, raw))
                await asyncio.sleep(max(0.05, bot.packet_spammer_delay / 1000))

        bot.packet_spammer_task = asyncio.create_task(_run())

    async def execute(self, bot: Bot, cmd: Command):
        t = self.cmd_type.strip().lower()
        if t in ("0", "add"):
            if self.packet:
                bot.packet_spammer_items.append(self.packet)
        elif t in ("1", "remove"):
            if self.packet in bot.packet_spammer_items:
                bot.packet_spammer_items.remove(self.packet)
        elif t in ("4", "clear"):
            bot.packet_spammer_items.clear()
        elif t in ("6", "setdelay"):
            bot.packet_spammer_delay = int(self.delay)
        elif t in ("2", "start"):
            self._start_spammer(bot, cmd)
        elif t in ("3", "stop"):
            if bot.packet_spammer_task and not bot.packet_spammer_task.done():
                bot.packet_spammer_task.cancel()
            bot.packet_spammer_task = None
        elif t in ("5", "restart"):
            if bot.packet_spammer_task and not bot.packet_spammer_task.done():
                bot.packet_spammer_task.cancel()
            self._start_spammer(bot, cmd)

    def to_string(self):
        return f"{self.cmd_type} P.S."


class PingCmd(BaseCommand):
    skip_delay = True

    def __init__(self, count: int = 10, pop_msg: bool = False):
        self.count = count
        self.pop_msg = pop_msg

    async def execute(self, bot: Bot, cmd: Command):
        for _ in range(max(0, int(self.count))):
            print("\a", end="", flush=True)
        if self.pop_msg:
            print(Fore.YELLOW + "[PING] Your ping!" + Fore.RESET)

    def to_string(self):
        extra = "and pop msg" if self.pop_msg else ""
        return f"Ping: {self.count}x beep {extra}".strip()


class ProvokeCmd(BaseCommand):
    skip_delay = True

    def __init__(self, set_provoke: bool = True):
        self.set_provoke = set_provoke

    async def execute(self, bot: Bot, cmd: Command):
        bot.provoke_monsters = bool(self.set_provoke)

    def to_string(self):
        return "Provoke ON" if self.set_provoke else "Provoke OFF"


class RestartBotCmd(BaseCommand):
    skip_delay = True

    async def execute(self, bot: Bot, cmd: Command):
        bot.index = -1

    def to_string(self):
        return "Restart bot"


class ReturnCmd(BaseCommand):
    skip_delay = True

    async def execute(self, bot: Bot, cmd: Command):
        if not bot.config_stack:
            return
        prev = bot.config_stack.pop()
        bot.cmds = prev["cmds"]
        bot.index = prev["index"]
        bot.items_drop_whitelist = prev["drops"]
        bot.gbot_skills = prev["gbot_skills"]
        bot.active_skill_set = prev["active_skill_set"]
        bot.registered_auto_quest_ids = prev["quests"]

    def to_string(self):
        return "Return"


class SetFpsCmd(BaseCommand):
    skip_delay = True

    def __init__(self, fps: int = 60):
        self.fps = fps

    async def execute(self, bot: Bot, cmd: Command):
        bot.fps = int(self.fps)

    def to_string(self):
        return f"Set FPS: {self.fps}"


class SpecialHandlerCmd(BaseCommand):
    skip_delay = True

    def __init__(self, zone: str = "", mode: Union[str, int] = "Start"):
        self.zone = zone
        self.mode = str(mode)

    async def execute(self, bot: Bot, cmd: Command):
        if not self.zone:
            return
        bot.special_handler_zone = self.zone
        m = self.mode.strip().lower()
        if m in ("0", "start"):
            bot.special_handler_enabled = True
        elif m in ("1", "stop"):
            bot.special_handler_enabled = False

    def to_string(self):
        return f"Special {self.mode}: {self.zone}" if self.zone else f"Special {self.mode}"


class TauntCycleCmd(BaseCommand):
    skip_delay = True

    def __init__(
        self,
        action: Union[str, int] = "Start",
        cycle: int = 2,
        target: str = "*",
        second: int = 14,
        order: int = -1,
    ):
        self.action = str(action)
        self.cycle = cycle
        self.target = target
        self.second = second
        self.order = order

    async def execute(self, bot: Bot, cmd: Command):
        existing = getattr(bot, "taunt_cycle_task", None)
        if existing and not existing.done():
            existing.cancel()
            bot.taunt_cycle_task = None

        act = self.action.strip().lower()
        if act in ("1", "stop"):
            return

        order = self.order
        if order <= 0:
            players = sorted(p.str_username.lower() for p in bot.player_in_area if p.str_username)
            me = (bot.player.USER or bot.username).lower()
            order = (players.index(me) + 1) if me in players else 1

        cycle_count = max(1, int(self.cycle))
        interval = max(1, int(self.second))
        slot_offset = max(0, order - 1)

        async def _taunt_loop():
            turn = 0
            while cmd.is_still_connected():
                if (turn % cycle_count) == (slot_offset % cycle_count):
                    await cmd.use_skill(5, self.target)
                turn += 1
                await asyncio.sleep(interval)

        bot.taunt_cycle_task = asyncio.create_task(_taunt_loop())

    def to_string(self):
        if self.action.strip().lower() in ("1", "stop"):
            return "Stop Tauntcycle"
        desc = "Dynamic" if self.order <= 0 else str(self.order)
        return f"Start Tauntcycle : {self.cycle}T [{self.target}] every {self.second}s {desc}"


class ToggleProvokeCmd(BaseCommand):
    skip_delay = True

    def __init__(self, toggle_type: int = 2):
        self.toggle_type = int(toggle_type)

    async def execute(self, bot: Bot, cmd: Command):
        if self.toggle_type == 0:
            bot.provoke_monsters = False
        elif self.toggle_type == 1:
            bot.provoke_monsters = True
        else:
            bot.provoke_monsters = not bot.provoke_monsters

    def to_string(self):
        if self.toggle_type == 0:
            return "Provoke Off"
        if self.toggle_type == 1:
            return "Provoke On"
        return "Provoke Toggle"
