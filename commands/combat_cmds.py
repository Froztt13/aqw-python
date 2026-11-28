import asyncio
from typing import Union
from core.bot import Bot
from core.command import Command
from abstracts.base_command import BaseCommand


def _is_temp_item_type(item_type: Union[int, str]) -> bool:
    if isinstance(item_type, int):
        return item_type == 1
    s = str(item_type).strip().lower()
    return s in ("1", "tempitems", "temp", "true")


def _items_collected(bot: Bot, items: list[str], quantities: list[str], is_temp: bool) -> bool:
    for i, raw_name in enumerate(items):
        name = raw_name.strip()
        if not name:
            continue
        qty = quantities[i].strip() if i < len(quantities) else (quantities[-1].strip() if quantities else "1")
        if not bot.player.isInInventory(name, qty, ">=", isTemp=is_temp)[0]:
            return False
    return True


class AttackCmd(BaseCommand):
    def __init__(self, monster: str = "*", use_skill: bool = False):
        self.monster = monster
        self.use_skill = use_skill

    async def execute(self, bot: Bot, cmd: Command):
        await cmd.attack_monster(self.monster, use_skill=self.use_skill)

    def to_string(self):
        return f"Attack {self.monster}"


class CancelTargetCmd(BaseCommand):
    def __init__(self, leave_combat: bool = False):
        self.leave_combat = leave_combat

    async def execute(self, bot: Bot, cmd: Command):
        await cmd.cancel_target(leave_combat=self.leave_combat)

    def to_string(self):
        return "Leave Combat" if self.leave_combat else "Stop Attack"


class FollowCmd(BaseCommand):
    def __init__(
        self,
        player_name: str,
        kill_priority: str = "",
        max_goto_try: int = 5,
        wait_forever: bool = False,
        anti_counter: bool = False,
    ):
        self.player_name = player_name
        self.kill_priority = kill_priority
        self.max_goto_try = max_goto_try
        self.wait_forever = wait_forever
        self.anti_counter = anti_counter

    async def execute(self, bot: Bot, cmd: Command):
        target_player = bot.resolve_vars(self.player_name).lower()
        max_try = 999 if self.max_goto_try == 0 else self.max_goto_try
        goto_try = 0
        goto_delay = 2.0
        following = True

        while cmd.is_still_connected() and (following or self.wait_forever):
            if bot.player.ISDEAD:
                await asyncio.sleep(1.0)
                continue

            area_player = cmd.get_player_in_map(target_player)
            if not area_player:
                await cmd.leave_combat()
                await asyncio.sleep(goto_delay)
                await cmd.goto_player(target_player)
                goto_try += 1
                following = goto_try < max_try
                goto_delay = 10.0 if (self.wait_forever and not following) else 2.0
            else:
                goto_try = 0
                if area_player.str_frame and area_player.str_frame.lower() != str(bot.player.CELL or "").lower():
                    await cmd.jump_cell(area_player.str_frame, area_player.str_pad or "Left")
                    bot.respawn_cell_pad = [area_player.str_frame, area_player.str_pad or "Left"]
                if self.anti_counter and getattr(bot, "anti_counter_active", False):
                    await cmd.cancel_target()
                    await asyncio.sleep(0.25)
                    continue
                target = cmd.resolve_priority_monster("*", self.kill_priority)
                await cmd.hunt_attack_tick(target, hunt=False)

    def to_string(self):
        return f"Follow kills: {self.player_name}"


class KillForCmd(BaseCommand):
    def __init__(
        self,
        monster: str = "*",
        item_name: str = "",
        quantity: str = "1",
        item_type: Union[int, str] = 0,
        kill_priority: str = "",
        anti_counter: bool = False,
        quest_id: Union[str, int, None] = None,
        delay_after_kill: int = 500,
    ):
        self.monster = monster
        self.item_name = item_name
        self.quantity = str(quantity)
        self.item_type = item_type
        self.kill_priority = kill_priority
        self.anti_counter = anti_counter
        self.quest_id = "" if quest_id is None else str(quest_id)
        self.delay_after_kill = delay_after_kill

    async def execute(self, bot: Bot, cmd: Command, cancel_event: asyncio.Event = None):
        monster = bot.resolve_vars(self.monster)
        item_raw = bot.resolve_vars(self.item_name).strip()
        qty_raw = bot.resolve_vars(self.quantity).strip()
        is_temp = _is_temp_item_type(self.item_type)

        if self.quest_id and str(self.quest_id).strip().isdigit():
            qid = int(str(self.quest_id).strip())
            while cmd.is_still_connected() and cmd.quest_not_in_progress(qid):
                if cancel_event and cancel_event.is_set():
                    return
                bot.accept_quest(qid)
                await asyncio.sleep(1.0)
            while cmd.is_still_connected() and not bot.can_turn_in_quest(qid):
                if cancel_event and cancel_event.is_set():
                    return
                if getattr(bot, "skip_attack", False):
                    await cmd.cancel_target()
                    return
                if bot.player.ISDEAD:
                    await asyncio.sleep(0.5)
                    continue
                if self.anti_counter and getattr(bot, "anti_counter_active", False):
                    await cmd.cancel_target()
                    await asyncio.sleep(0.25)
                    continue
                target = cmd.resolve_priority_monster(monster, self.kill_priority)
                await cmd.hunt_attack_tick(target, hunt=False)
            await cmd.leave_combat()
            return

        items = [x.strip() for x in item_raw.split(",") if x.strip()]
        quantities = [x.strip() for x in qty_raw.split(",") if x.strip()] or ["1"]
        if not is_temp:
            for item in items:
                cmd.add_drop(item)

        while cmd.is_still_connected() and not _items_collected(bot, items, quantities, is_temp):
            if cancel_event and cancel_event.is_set():
                break
            if getattr(bot, "skip_attack", False):
                await cmd.cancel_target()
                break
            if bot.player.ISDEAD:
                await asyncio.sleep(0.5)
                continue
            if self.anti_counter and getattr(bot, "anti_counter_active", False):
                await cmd.cancel_target()
                await asyncio.sleep(0.25)
                continue
            target = cmd.resolve_priority_monster(monster, self.kill_priority)
            await cmd.hunt_attack_tick(target, hunt=False)

        await cmd.leave_combat()

    def to_string(self):
        if self.quest_id and str(self.quest_id).strip().isdigit():
            return f"KFQuest: [{self.quest_id}] [{self.monster}]"
        kind = "KFTemps" if _is_temp_item_type(self.item_type) else "KFItems"
        return f"{kind}: [{self.item_name} {self.quantity}x] [{self.monster}]"


class ShortHuntCmd(BaseCommand):
    def __init__(
        self,
        map_name: str,
        cell: str = "Enter",
        pad: str = "Spawn",
        monster: str = "*",
        item_name: str = "",
        quantity: str = "1",
        item_type: Union[int, str] = 0,
        kill_priority: str = "",
        anti_counter: bool = False,
        quest_id: Union[str, int, None] = None,
        delay_after_kill: int = 50,
        blank_first: bool = False,
    ):
        self.map_name = map_name
        self.cell = cell
        self.pad = pad
        self.monster = monster
        self.item_name = item_name
        self.quantity = str(quantity)
        self.item_type = item_type
        self.kill_priority = kill_priority
        self.anti_counter = anti_counter
        self.quest_id = "" if quest_id is None else str(quest_id)
        self.delay_after_kill = delay_after_kill
        self.blank_first = blank_first

    async def execute(self, bot: Bot, cmd: Command):
        item_raw = bot.resolve_vars(self.item_name).strip()
        qty_raw = bot.resolve_vars(self.quantity).strip()
        map_raw = bot.resolve_vars(self.map_name).lower()
        cells = [c.strip() for c in bot.resolve_vars(self.cell).split(",") if c.strip()] or ["Enter"]
        pads = [p.strip() for p in bot.resolve_vars(self.pad).split(",") if p.strip()] or ["Spawn"]
        is_temp = _is_temp_item_type(self.item_type)

        items = [x.strip() for x in item_raw.split(",") if x.strip()]
        quantities = [x.strip() for x in qty_raw.split(",") if x.strip()] or ["1"]

        is_quest_mode = bool(self.quest_id and str(self.quest_id).strip().isdigit())
        if items and not is_quest_mode:
            if _items_collected(bot, items, quantities, is_temp):
                return
            if not is_temp:
                for item in items:
                    cmd.add_drop(item)

        base_map = map_raw.split("-", 1)[0]
        while cmd.is_not_in_map(base_map) and cmd.is_still_connected():
            if self.blank_first:
                await cmd.leave_combat(safeLeave=True)
                await asyncio.sleep(1.0)
            await cmd.join_map(map_raw)
            for _ in range(60):
                if not cmd.is_still_connected():
                    return
                if not bot.is_joining_map and not cmd.is_not_in_map(base_map):
                    break
                await asyncio.sleep(0.25)

        if len(cells) == 1:
            for _ in range(5):
                if not cmd.is_still_connected():
                    return
                if not cmd.is_not_in_cell(cells[0]):
                    break
                await cmd.jump_cell(cells[0], pads[0])
                await asyncio.sleep(0.5)
        else:
            await cmd.jump_cell(cells[0], pads[0])

        if is_quest_mode:
            qid = int(str(self.quest_id).strip())
            while cmd.is_still_connected() and cmd.quest_not_in_progress(qid):
                bot.accept_quest(qid)
                await asyncio.sleep(1.0)

            cell_idx = 0
            while cmd.is_still_connected() and not bot.can_turn_in_quest(qid):
                if len(cells) > 1 and not cmd.is_monster_alive(self.monster):
                    cell_idx = (cell_idx + 1) % len(cells)
                    pad_val = pads[cell_idx] if cell_idx < len(pads) else "Left"
                    await cmd.jump_cell(cells[cell_idx], pad_val)
                if self.anti_counter and getattr(bot, "anti_counter_active", False):
                    await cmd.cancel_target()
                    await asyncio.sleep(0.25)
                    continue
                target = cmd.resolve_priority_monster(self.monster, self.kill_priority)
                await cmd.hunt_attack_tick(target, hunt=False)
            await cmd.leave_combat()
            return

        if items:
            cmd.farming_logger(items[0], int(quantities[0]) if quantities[0].isdigit() else 1, is_temp)

        cell_idx = 0
        while cmd.is_still_connected() and not _items_collected(bot, items, quantities, is_temp):
            if getattr(bot, "skip_attack", False):
                await cmd.cancel_target()
                break
            if bot.player.ISDEAD:
                await asyncio.sleep(0.5)
                continue
            if len(cells) > 1 and not cmd.is_monster_alive(self.monster):
                cell_idx = (cell_idx + 1) % len(cells)
                pad_val = pads[cell_idx] if cell_idx < len(pads) else "Left"
                await cmd.jump_cell(cells[cell_idx], pad_val)
            if self.anti_counter and getattr(bot, "anti_counter_active", False):
                await cmd.cancel_target()
                await asyncio.sleep(0.25)
                continue
            target = cmd.resolve_priority_monster(self.monster, self.kill_priority)
            await cmd.hunt_attack_tick(target, hunt=False)

        await cmd.leave_combat()

    def to_string(self):
        short_map = self.map_name[:5] + "..." if len(self.map_name) > 5 else self.map_name
        if self.quest_id and str(self.quest_id).strip().isdigit():
            return f"Quest [{self.quest_id}]: {short_map}, [{self.monster}]"
        kind = "Temps" if _is_temp_item_type(self.item_type) else "Items"
        return f"Hunt {kind}: {short_map}, {self.quantity}x {self.item_name}"


class QuestHuntCmd(BaseCommand):
    def __init__(
        self,
        map_name: str,
        cell: str = "Enter",
        pad: str = "Spawn",
        monster: str = "*",
        item_name: str = "",
        quantity: str = "1",
        qid: int = 0,
        maxcell: int = 10,
        blank_first: bool = False,
    ):
        self.map_name = map_name
        self.cell = cell
        self.pad = pad
        self.monster = monster
        self.item_name = item_name
        self.quantity = str(quantity)
        self.qid = qid
        self.maxcell = maxcell
        self.blank_first = blank_first

    async def _join(self, bot: Bot, cmd: Command, map_name: str):
        base_map = map_name.split("-", 1)[0].lower()
        while cmd.is_not_in_map(base_map) and cmd.is_still_connected():
            if self.blank_first:
                await cmd.leave_combat(safeLeave=True)
            await cmd.join_map(map_name)
            for _ in range(60):
                if not cmd.is_still_connected():
                    return
                if not bot.is_joining_map and not cmd.is_not_in_map(base_map):
                    break
                await asyncio.sleep(0.25)

    async def _hunt_single(self, bot: Bot, cmd: Command, item: str, qty: str, target: str):
        if item.strip().isdigit():
            await cmd.get_map_item(int(item.strip()), int(qty) if qty.isdigit() else 1)
            return

        cmd.add_drop(item)
        target_cells = cmd.get_monster_cells(target)[: max(1, self.maxcell)]
        if not target_cells:
            await cmd.jump_cell(self.cell, self.pad)
        else:
            await cmd.jump_cell(target_cells[0], "Left")

        idx = 0
        while cmd.is_still_connected() and not (
            bot.player.isInInventory(item, qty, ">=", isTemp=False)[0]
            or bot.player.isInInventory(item, qty, ">=", isTemp=True)[0]
        ):
            if target_cells and not cmd.is_monster_available(target):
                idx = (idx + 1) % len(target_cells)
                c = target_cells[idx]
                if str(bot.player.CELL or "").lower() != c.lower():
                    await cmd.jump_cell(c, "Left")
            await cmd.hunt_attack_tick(target, hunt=False)

        await cmd.leave_combat()

    async def execute(self, bot: Bot, cmd: Command):
        items = [x.strip() for x in bot.resolve_vars(self.item_name).split(",")]
        monsters = [x.strip() for x in bot.resolve_vars(self.monster).split(",")]
        quantities = [x.strip() for x in bot.resolve_vars(self.quantity).split(",")]
        map_name = bot.resolve_vars(self.map_name)

        if self.qid != 0:
            if self.qid in getattr(bot, "one_time_questid", []):
                return
            await cmd.ensure_accept_quest(self.qid)
            q_info = getattr(bot, "quest_infos", {}).get(self.qid)
            reqs = q_info.get("turnin", []) if q_info else []
            if reqs:
                for i, req in enumerate(reqs):
                    if not cmd.is_still_connected():
                        break
                    req_id = str(req.get("ItemID", ""))
                    req_qty = str(req.get("iQty", 1))
                    req_name = str(req.get("sName", ""))
                    item_key = items[i] if i < len(items) and items[i] else (req_name or req_id)
                    mon = monsters[i] if i < len(monsters) and monsters[i] else "*"
                    if (req_name and (bot.player.isInInventory(req_name, req_qty, ">=", False)[0] or bot.player.isInInventory(req_name, req_qty, ">=", True)[0])) or (
                        req_id and (bot.player.isInInventory(req_id, req_qty, ">=", False)[0] or bot.player.isInInventory(req_id, req_qty, ">=", True)[0])
                    ):
                        continue
                    await self._join(bot, cmd, map_name)
                    await self._hunt_single(bot, cmd, item_key, req_qty, mon)
                if bot.can_turn_in_quest(self.qid):
                    await cmd.ensure_turn_in_quest(self.qid)
                return

        for i, item in enumerate(items):
            if not item or not cmd.is_still_connected():
                continue
            qty = quantities[i] if i < len(quantities) and quantities[i] else "1"
            mon = monsters[i] if i < len(monsters) and monsters[i] else "*"
            if bot.player.isInInventory(item, qty, ">=", False)[0] or bot.player.isInInventory(item, qty, ">=", True)[0]:
                continue
            await self._join(bot, cmd, map_name)
            await self._hunt_single(bot, cmd, item, qty, mon)

        if self.qid != 0 and bot.can_turn_in_quest(self.qid):
            await cmd.ensure_turn_in_quest(self.qid)

    def to_string(self):
        if self.qid != 0:
            return f"Quest-{self.qid} items:{self.item_name}"
        return f"Hunt : {self.item_name}"


class RestCmd(BaseCommand):
    def __init__(self, full: bool = False):
        self.full = full

    async def execute(self, bot: Bot, cmd: Command):
        await cmd.rest(full=self.full)

    def to_string(self):
        return "Rest fully" if self.full else "Rest"


class SkillSetCmd(BaseCommand):
    skip_delay = True

    def __init__(self, name: str):
        self.name = name

    async def execute(self, bot: Bot, cmd: Command):
        bot.active_skill_set = self.name.upper()
        bot.gbot_skill_index = 0

    def to_string(self):
        return f"Skill Set: {self.name}"
