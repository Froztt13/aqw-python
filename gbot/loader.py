from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Union

import commands as cmd
from abstracts.base_command import BaseCommand
from core.bot import Bot


def _extract_values(node: Any) -> list:
    if isinstance(node, list):
        return node
    if isinstance(node, dict):
        vals = node.get("$values")
        if isinstance(vals, list):
            return vals
    return []


def _class_name_from_type(type_str: str) -> str:
    # "Grimoire.Botting.Commands.Map.CmdJoin, Grimoire" -> "CmdJoin"
    full = (type_str or "").split(",", 1)[0].strip()
    return full.rsplit(".", 1)[-1]


def _int(val: Any, default: int = 0) -> int:
    try:
        return int(val)
    except (TypeError, ValueError):
        return default


def _bool(val: Any, default: bool = False) -> bool:
    if val is None:
        return default
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in ("1", "true", "yes")


def _str(val: Any, default: str = "") -> str:
    if val is None:
        return default
    return str(val)


def _quest_id(d: dict) -> int:
    q = d.get("Quest")
    if isinstance(q, dict):
        return _int(q.get("QuestID"), 0)
    return _int(d.get("QuestID") or d.get("Id"), 0)


def _quest_item_id(d: dict) -> int:
    q = d.get("Quest")
    raw = q.get("ItemId") if isinstance(q, dict) else d.get("ItemId")
    try:
        return int(raw) if raw not in (None, "", "0") else -1
    except (TypeError, ValueError):
        return -1


# Registry mapping every Grimoire / Grimlite-Li C# command class name to a factory(dict) -> BaseCommand
COMMAND_REGISTRY: Dict[str, Callable[[dict], BaseCommand]] = {
    # --- Combat ---
    "CmdAttack": lambda d: cmd.AttackCmd(
        monster=_str(d.get("Monster"), "*"),
        use_skill=_bool(d.get("UseSkill"), False),
    ),
    "CmdCancelTarget": lambda d: cmd.CancelTargetCmd(
        leave_combat=_bool(d.get("LeaveCombat"), False),
    ),
    "CmdFollow": lambda d: cmd.FollowCmd(
        player_name=_str(d.get("PlayerName"), ""),
        kill_priority=_str(d.get("KillPriority"), ""),
        max_goto_try=_int(d.get("MaxGotoTry"), 5),
        wait_forever=_bool(d.get("WaitForever"), False),
        anti_counter=_bool(d.get("AntiCounter"), False),
    ),
    "CmdKill": lambda d: cmd.KillCmd(
        monsterName=_str(d.get("Monster"), "*"),
        kill_priority=_str(d.get("KillPriority"), ""),
        anti_counter=_bool(d.get("AntiCounter"), False),
    ),
    "CmdKillFor": lambda d: cmd.KillForCmd(
        monster=_str(d.get("Monster"), "*"),
        item_name=_str(d.get("ItemName"), ""),
        quantity=_str(d.get("Quantity"), "1"),
        item_type=d.get("ItemType", 0),
        kill_priority=_str(d.get("KillPriority"), ""),
        anti_counter=_bool(d.get("AntiCounter"), False),
        quest_id=d.get("QuestId"),
        delay_after_kill=_int(d.get("DelayAfterKill"), 500),
    ),
    "CmdQuestHunt": lambda d: cmd.QuestHuntCmd(
        map_name=_str(d.get("Map"), ""),
        cell=_str(d.get("Cell"), "Enter"),
        pad=_str(d.get("Pad"), "Spawn"),
        monster=_str(d.get("Monster"), "*"),
        item_name=_str(d.get("ItemName"), ""),
        quantity=_str(d.get("Quantity"), "1"),
        qid=_int(d.get("QID"), 0),
        maxcell=_int(d.get("maxcell"), 10),
        blank_first=_bool(d.get("BlankFirst"), False),
    ),
    "CmdRest": lambda d: cmd.RestCmd(
        full=_bool(d.get("Full"), False),
    ),
    "CmdShortHunt": lambda d: cmd.ShortHuntCmd(
        map_name=_str(d.get("Map"), ""),
        cell=_str(d.get("Cell"), "Enter"),
        pad=_str(d.get("Pad"), "Spawn"),
        monster=_str(d.get("Monster"), "*"),
        item_name=_str(d.get("ItemName"), ""),
        quantity=_str(d.get("Quantity"), "1"),
        item_type=d.get("ItemType", 0),
        kill_priority=_str(d.get("KillPriority"), ""),
        anti_counter=_bool(d.get("AntiCounter"), False),
        quest_id=d.get("QuestId"),
        delay_after_kill=_int(d.get("DelayAfterKill"), 50),
        blank_first=_bool(d.get("BlankFirst"), False),
    ),
    "CmdSkillSet": lambda d: cmd.SkillSetCmd(
        name=_str(d.get("Name"), ""),
    ),
    "CmdUseSkill": lambda d: cmd.UseSkillCmd(
        index=_int(d.get("Index"), 0),
        target_monsters=_str(d.get("Monster"), "*"),
        wait=_bool(d.get("Wait"), False),
        force=_bool(d.get("Force"), False),
    ),

    # --- Item ---
    "CmdBankSwap": lambda d: cmd.BankSwapCmd(
        bank_item_name=_str(d.get("BankItemName"), ""),
        inventory_item_name=_str(d.get("InventoryItemName"), ""),
    ),
    "CmdBankTransfer": lambda d: cmd.BankTransferCmd(
        item_name=_str(d.get("ItemName"), ""),
        transfer_from_bank=_bool(d.get("TransferFromBank"), True),
    ),
    "CmdBuy": lambda d: cmd.BuyItemCmd(
        item_name=_str(d.get("ItemName"), ""),
        shop_id=_int(d.get("ShopId"), 0),
        qty=_int(d.get("Qty"), 1),
        by_id=_bool(d.get("ByID"), False),
        item_id=_int(d.get("ItemId"), 0),
        shop_item_id=_int(d.get("ShopItemId"), 0),
    ),
    "CmdBuyBack": lambda d: cmd.BuyBackCmd(
        item_name=_str(d.get("ItemName"), ""),
        page_number_cap=_int(d.get("PageNumberCap"), 1),
    ),
    "CmdBuyFast": lambda d: cmd.BuyFastCmd(
        item_name=_str(d.get("ItemName"), ""),
        qty=_int(d.get("Qty"), 1),
    ),
    "CmdEquip": lambda d: cmd.EquipItemCmd(
        item_name=_str(d.get("ItemName"), ""),
        safe=_bool(d.get("Safe"), True),
    ),
    "CmdEquipSet": lambda d: cmd.EquipSetCmd(
        item_name=_str(d.get("ItemName"), ""),
    ),
    "CmdGetDrop": lambda d: cmd.GetDropCmd(
        item_name=_str(d.get("ItemName"), ""),
    ),
    "CmdLoad": lambda d: cmd.LoadShopCmd(
        shop_id=_int(d.get("ShopId"), 0),
    ),
    "CmdLoadTravel": lambda d: cmd.LoadTravelCmd(
        shop_id=_int(d.get("ShopId"), 0),
    ),
    "CmdMapItem": lambda d: cmd.GetMapItemCmd(
        map_item_id=_int(d.get("ItemId"), 0),
    ),
    "CmdSell": lambda d: cmd.SellItemCmd(
        item_name=_str(d.get("ItemName"), ""),
        qty=_str(d.get("Qty"), "1"),
    ),
    "CmdWhitelist": lambda d: cmd.WhitelistCmd(
        state=_str(d.get("state"), "Add"),
        item_name=_str(d.get("ItemName"), ""),
    ),

    # --- Map ---
    "CmdJoin": lambda d: cmd.JoinMapCmd(
        mapName=_str(d.get("Map"), ""),
        cell=_str(d.get("Cell"), "Enter"),
        pad=_str(d.get("Pad"), "Spawn"),
        tries=_int(d.get("Try"), 1),
        map_swf=_str(d.get("MapSwf"), ""),
    ),
    "CmdMoveToCell": lambda d: cmd.JumpCmd(
        cell=_str(d.get("Cell"), "Enter"),
        pad=_str(d.get("Pad"), "Spawn"),
    ),
    "CmdMoveToCell2": lambda d: cmd.MoveToCellLoopCmd(
        cell=_str(d.get("Cell"), "Enter"),
        pad=_str(d.get("Pad"), "Spawn"),
        target=_str(d.get("target"), "*"),
        stop=_bool(d.get("stop"), False),
        maxcell=_int(d.get("maxcell"), 5),
    ),
    "CmdSetSpawn": lambda _d: cmd.SetSpawnCmd(),
    "CmdTravel": lambda d: cmd.TravelCmd(
        map_name=_str(d.get("Map"), ""),
        cell=_str(d.get("Cell"), "Enter"),
        pad=_str(d.get("Pad"), "Spawn"),
    ),
    "CmdWalk": lambda d: cmd.WalkCmd(
        x=_str(d.get("X"), "0"),
        y=_str(d.get("Y"), "0"),
        wait=_int(d.get("Wait"), 5000),
        walk_type=_str(d.get("Type"), "Normal"),
    ),
    "CmdYulgar": lambda _d: cmd.YulgarCmd(),

    # --- Quest ---
    "CmdAcceptQuest": lambda d: cmd.AcceptQuestCmd(
        quest_id=_quest_id(d),
        ghost_accept=_bool(d.get("ghostAccept"), False),
    ),
    "CmdAddQuestList": lambda d: cmd.AddQuestListCmd(
        quest_id=_int(d.get("Id"), 0),
        item_id=d.get("ItemId"),
        safe_relogin=_bool(d.get("SafeRelogin"), False),
    ),
    "CmdCompleteQuest": lambda d: cmd.TurnInQuestCmd(
        quest_id=_quest_id(d),
        item_id=_quest_item_id(d),
        complete_try=_int(d.get("CompleteTry"), 1),
        re_accept=_bool(d.get("ReAccept"), False),
        in_blank=_bool(d.get("InBlank"), False),
    ),
    "CmdRemoveQuestList": lambda d: cmd.RemoveQuestListCmd(
        quest_id=_int(d.get("Id"), 0),
        item_id=d.get("ItemId"),
        safe_relogin=_bool(d.get("SafeRelogin"), False),
    ),

    # --- Misc ---
    "CmdBackgroundPacket": lambda d: cmd.BackgroundPacketCmd(
        action=_str(d.get("ActionW"), "ADD"),
        label=_str(d.get("Label"), ""),
        packet=_str(d.get("Packet"), ""),
        delay=_int(d.get("Delay"), 500),
    ),
    "CmdBankList": lambda _d: cmd.BankListCmd(),
    "CmdBeep": lambda d: cmd.BeepCmd(
        times=_int(d.get("Times"), 10),
    ),
    "CmdBlank": lambda _d: cmd.BlankCmd(),
    "CmdBlank2": lambda d: cmd.BlankCmd(
        text=_str(d.get("Text"), ""),
    ),
    "CmdBlank3": lambda d: cmd.BlankCmd(
        text=_str(d.get("Text"), ""),
        alpha=_int(d.get("Alpha"), 255),
        r=_int(d.get("R"), 220),
        g=_int(d.get("G"), 220),
        b=_int(d.get("B"), 220),
    ),
    "CmdBotDelay": lambda d: cmd.BotDelayCmd(
        delay=_int(d.get("Delay"), 1000),
    ),
    "CmdChange": lambda d: cmd.ChangeCmd(
        guild=_bool(d.get("Guild"), False),
        text=_str(d.get("Text"), ""),
    ),
    "CmdClearTemp": lambda _d: cmd.ClearTempCmd(),
    "CmdClientMessage": lambda d: cmd.ClientMessageCmd(
        messages=_str(d.get("Messages"), ""),
        is_warning=_bool(d.get("IsWarning"), False),
        msg_type=_str(d.get("MsgType"), "server"),
        sender_name=_str(d.get("SenderName"), "SERVER"),
        hex_color=_str(d.get("HexColor"), ""),
    ),
    "CmdDelay": lambda d: cmd.SleepCmd(
        milliseconds=_int(d.get("Delay"), 1000),
    ),
    "CmdGotoLabel": lambda d: cmd.ToLabelCmd(
        label=_str(d.get("Label"), ""),
    ),
    "CmdGotoPlayer": lambda d: cmd.GotoPlayerCmd(
        player_name=_str(d.get("PlayerName"), ""),
    ),
    "CmdIndex": lambda d: cmd.IndexCmd(
        index_type=_str(d.get("Type"), "Goto"),
        index=_int(d.get("Index"), 0),
        index_string=_str(d.get("IndexString"), ""),
    ),
    "CmdInt": lambda d: cmd.IntCmd(
        int_type=_str(d.get("type"), "Set"),
        int_name=_str(d.get("Int"), ""),
        value=_int(d.get("Value"), 0),
    ),
    "CmdInt2": lambda d: cmd.Int2Cmd(
        int_key=_str(d.get("IntKey"), ""),
        value=_str(d.get("Value"), "0"),
    ),
    "CmdLabel": lambda d: cmd.LabelCmd(
        label=_str(d.get("Name"), ""),
    ),
    "CmdLoadBot": lambda d: cmd.LoadBotCmd(
        bot_file_name=_str(d.get("BotFileName"), ""),
        bot_file_path=_str(d.get("BotFilePath"), ""),
        pass_drop_list=_bool(d.get("PassDropList"), True),
        pass_skill_preset=_bool(d.get("PassSkillPreset"), False),
    ),
    "CmdLog": lambda d: cmd.LogCmd(
        text=_str(d.get("Text"), ""),
        debug=_bool(d.get("Debug"), False),
        mod_message=_bool(d.get("ModMessage"), False),
    ),
    "CmdLogout": lambda _d: cmd.LogoutCmd(),
    "CmdPacket": lambda d: cmd.PacketCmd(
        packet=_str(d.get("Packet"), ""),
        spam_times=_int(d.get("SpamTimes"), 1),
        delay=_int(d.get("Delay"), 1000),
        for_client=_bool(d.get("ForClient"), False) or _bool(d.get("Client"), False),
    ),
    "CmdPacketDelay": lambda d: cmd.PacketDelayCmd(
        packet=_str(d.get("Packet"), ""),
        delay=_int(d.get("Delay"), 1000),
        client=_bool(d.get("Client"), False),
    ),
    "CmdPacketSpammer": lambda d: cmd.PacketSpammerCmd(
        cmd_type=_str(d.get("type"), "Start"),
        packet=_str(d.get("Packet"), ""),
        delay=_int(d.get("Delay"), 500),
    ),
    "CmdPing": lambda d: cmd.PingCmd(
        count=_int(d.get("Count"), 10),
        pop_msg=_bool(d.get("PopMsg"), False),
    ),
    "CmdProvoke": lambda d: cmd.ProvokeCmd(
        set_provoke=_bool(d.get("Set"), True),
    ),
    "CmdRestart": lambda _d: cmd.RestartBotCmd(),
    "CmdReturn": lambda _d: cmd.ReturnCmd(),
    "CmdSetFPS": lambda d: cmd.SetFpsCmd(
        fps=_int(d.get("FPS"), 60),
    ),
    "CmdSpecialHandler": lambda d: cmd.SpecialHandlerCmd(
        zone=_str(d.get("Zone"), ""),
        mode=_str(d.get("Mode"), "Start"),
    ),
    "CmdStop": lambda d: cmd.StopBotCmd(
        keep_lagkiller=_bool(d.get("KeepLagkiller"), False),
    ),
    "CmdTauntcycle": lambda d: cmd.TauntCycleCmd(
        action=_str(d.get("type"), "Start"),
        cycle=_int(d.get("cycle"), 2),
        target=_str(d.get("target"), "*"),
        second=_int(d.get("second"), 14),
        order=_int(d.get("order"), -1),
    ),
    "CmdToggleProvoke": lambda d: cmd.ToggleProvokeCmd(
        toggle_type=_int(d.get("Type"), 2),
    ),

    # --- Statements ---
    "CmdCellIs": lambda d: cmd.CellIsCmd(_str(d.get("Value1"), "")),
    "CmdCellIsNot": lambda d: cmd.CellIsNotCmd(_str(d.get("Value1"), "")),
    "CmdEquipped": lambda d: cmd.IsItemEquipedCmd(_str(d.get("Value1"), "")),
    "CmdNotEquipped": lambda d: cmd.IsItemNotEquipedCmd(_str(d.get("Value1"), "")),
    "CmdFactionRankGreaterThan": lambda d: cmd.FactionRankGreaterThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdFactionRankLessThan": lambda d: cmd.FactionRankLessThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdGoldGreaterThan": lambda d: cmd.GoldGreaterThanCmd(_str(d.get("Value1"), "0")),
    "CmdGoldLessThan": lambda d: cmd.GoldLessThanCmd(_str(d.get("Value1"), "0")),
    "CmdHasTarget": lambda _d: cmd.HasTargetCmd(),
    "CmdNotHasTarget": lambda _d: cmd.NotHasTargetCmd(),
    "CmdHealthGreaterThan": lambda d: cmd.HealthGreaterThanCmd(_str(d.get("Value1"), "0")),
    "CmdHealthLessThan": lambda d: cmd.HealthLessThanCmd(_str(d.get("Value1"), "0")),
    "CmdInBank": lambda d: cmd.IsInBankCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdNotInBank": lambda d: cmd.NotInBankCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdInBankOrInvent": lambda d: cmd.InBankOrInventCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdNotInBankAndInvent": lambda d: cmd.NotInBankAndInventCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdInCombat": lambda _d: cmd.InCombatCmd(),
    "CmdNotInCombat": lambda _d: cmd.NotInCombatCmd(),
    "CmdInHouse": lambda d: cmd.InHouseCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdNotInHouse": lambda d: cmd.NotInHouseCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdInInventory": lambda d: cmd.IsInInvCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdNotInInventory": lambda d: cmd.NotInInvCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdInTemp": lambda d: cmd.InTempCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdNotInTemp": lambda d: cmd.NotInTempCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "1")),
    "CmdIntEqualInt": lambda d: cmd.IntEqualIntCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "")),
    "CmdIntNotEqualInt": lambda d: cmd.IntNotEqualIntCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "")),
    "CmdIntGreaterThan": lambda d: cmd.IntGreaterThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "0")),
    "CmdIntLessThan": lambda d: cmd.IntLessThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "0")),
    "CmdIntIs": lambda d: cmd.IntIsCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "0")),
    "CmdIntIsNot": lambda d: cmd.IntIsNotCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "0")),
    "CmdIsMaxStack": lambda d: cmd.IsMaxStackCmd(_str(d.get("Value1"), "")),
    "CmdIsNotMaxStack": lambda d: cmd.IsNotMaxStackCmd(_str(d.get("Value1"), "")),
    "CmdIsMember": lambda _d: cmd.IsMemberCmd(),
    "CmdIsNotMember": lambda _d: cmd.IsNotMemberCmd(),
    "CmdItemPickupable": lambda d: cmd.ItemPickupableCmd(_str(d.get("Value1"), "")),
    "CmdItemNotPickupable": lambda d: cmd.ItemNotPickupableCmd(_str(d.get("Value1"), "")),
    "CmdLevelGreaterThan": lambda d: cmd.LevelGreaterThanCmd(_str(d.get("Value1"), "1")),
    "CmdLevelIs": lambda d: cmd.LevelIsCmd(_str(d.get("Value1"), "1")),
    "CmdLevelLessThan": lambda d: cmd.LevelLessThanCmd(_str(d.get("Value1"), "1")),
    "CmdListInInv": lambda _d: cmd.ListInInvCmd(),
    "CmdManaGreaterThan": lambda d: cmd.ManaGreaterThanCmd(_str(d.get("Value1"), "0")),
    "CmdManaLessThan": lambda d: cmd.ManaLessThanCmd(_str(d.get("Value1"), "0")),
    "CmdMapIs": lambda d: cmd.IsInMapCmd(_str(d.get("Value1"), "")),
    "CmdMapIsNot": lambda d: cmd.IsNotInMapCmd(_str(d.get("Value1"), "")),
    "CmdMonsterHealthGreaterThan": lambda d: cmd.MonsterHealthGreaterThanCmd(_str(d.get("Value1"), "*"), _str(d.get("Value2"), "0")),
    "CmdMonsterHealthLessThan": lambda d: cmd.MonsterHealthLessThanCmd(_str(d.get("Value1"), "*"), _str(d.get("Value2"), "0")),
    "CmdMonsterInRoom": lambda d: cmd.MonsterInRoomCmd(_str(d.get("Value1"), "*")),
    "CmdMonsterNotInRoom": lambda d: cmd.MonsterNotInRoomCmd(_str(d.get("Value1"), "*")),
    "CmdMonstersGreaterThan": lambda d: cmd.MonstersGreaterThanCmd(_str(d.get("Value1"), "0")),
    "CmdMonstersLessThan": lambda d: cmd.MonstersLessThanCmd(_str(d.get("Value1"), "0")),
    "CmdNameEquals": lambda d: cmd.NameEqualsCmd(_str(d.get("Value1"), "")),
    "CmdPlayerAuraEquals": lambda d: cmd.PlayerAuraEqualsCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "0")),
    "CmdPlayerAuraGreaterThan": lambda d: cmd.PlayerAuraGreaterThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "0")),
    "CmdPlayerAuraLessThan": lambda d: cmd.PlayerAuraLessThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "0")),
    "CmdPlayersHPGreaterThan": lambda d: cmd.PlayerHpGreaterThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "50")),
    "CmdPlayerHPGreaterThan": lambda d: cmd.PlayerHpGreaterThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "50")),
    "CmdPlayersHPLessThan": lambda d: cmd.PlayerHpLessThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "50")),
    "CmdPlayerHPLessThan": lambda d: cmd.PlayerHpLessThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "50")),
    "CmdPlayerInMyCellGreaterThan": lambda d: cmd.PlayerInMyCellGreaterThanCmd(_str(d.get("Value1"), "0")),
    "CmdPlayerInMyCellLessThan": lambda d: cmd.PlayerInMyCellLessThanCmd(_str(d.get("Value1"), "0")),
    "CmdPlayerInRoom": lambda d: cmd.PlayerInRoomCmd(_str(d.get("Value1"), "")),
    "CmdPlayerNotInRoom": lambda d: cmd.PlayerNotInRoomCmd(_str(d.get("Value1"), "")),
    "CmdPlayerIsInCell": lambda d: cmd.PlayerIsInCellCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "")),
    "CmdPlayerIsNotInCell": lambda d: cmd.PlayerIsNotInCellCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "")),
    "CmdPlayerIsInMyCell": lambda d: cmd.PlayerIsInMyCellCmd(_str(d.get("Value1"), "")),
    "CmdPlayerIsNotInMyCell": lambda d: cmd.PlayerIsNotInMyCellCmd(_str(d.get("Value1"), "")),
    "CmdPlayersGreaterThan": lambda d: cmd.PlayersGreaterThanCmd(_str(d.get("Value1"), "0")),
    "CmdPlayersLessThan": lambda d: cmd.PlayersLessThanCmd(_str(d.get("Value1"), "0")),
    "CmdQuestAvailable": lambda d: cmd.QuestAvailableCmd(_str(d.get("Value1"), "0")),
    "CmdQuestNotAvailable": lambda d: cmd.QuestNotAvailableCmd(_str(d.get("Value1"), "0")),
    "CmdQuestCompleted": lambda d: cmd.CanTurnInQuestCmd(_int(d.get("Value1"), 0)),
    "CmdQuestNotCompleted": lambda d: cmd.CannotTurnInQuestCmd(_int(d.get("Value1"), 0)),
    "CmdQuestInProgress": lambda d: cmd.QuestInProgressCmd(_int(d.get("Value1"), 0)),
    "CmdQuestNotInProgress": lambda d: cmd.QuestNotInProgressCmd(_int(d.get("Value1"), 0)),
    "CmdSetVar": lambda d: cmd.SetVarCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), ""), _bool(d.get("skipScan"), False)),
    "CmdUpdateVar": lambda d: cmd.UpdateVarCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "")),
    "CmdVarEqualVar": lambda d: cmd.VarEqualVarCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "")),
    "CmdVarNotEqualVar": lambda d: cmd.VarNotEqualVarCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "")),
    "CmdSpecialAnims": lambda d: cmd.SpecialAnimsCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "")),
    "CmdDelayedAnims": lambda d: cmd.DelayedAnimsCmd(
        _str(d.get("Value1"), ""),
        _str(d.get("Value2"), ""),
        delay_preskill=_int(d.get("delayPreskill"), 0),
        target=_str(d.get("target"), "*"),
    ),
    "CmdTargetAuraDuration": lambda d: cmd.TargetAuraDurationCmd(
        _str(d.get("Value1"), ""),
        _str(d.get("Value2"), "0"),
        target_id=_int(d.get("targetId"), 0),
    ),
    "CmdTargetAuraEquals": lambda d: cmd.TargetAuraEqualsCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "0")),
    "CmdTargetAuraGreaterThan": lambda d: cmd.TargetAuraGreaterThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "0")),
    "CmdTargetAuraLessThan": lambda d: cmd.TargetAuraLessThanCmd(_str(d.get("Value1"), ""), _str(d.get("Value2"), "0")),
    "CmdTargetHealthBetween": lambda d: cmd.TargetHealthBetweenCmd(_str(d.get("Value1"), "0,100"), _str(d.get("Value2"), "false")),
    "CmdTargetHealthGreaterThan": lambda d: cmd.TargetHealthGreaterThanCmd(_str(d.get("Value1"), "0"), _str(d.get("Value2"), "false")),
    "CmdTargetHealthLessThan": lambda d: cmd.TargetHealthLessThanCmd(_str(d.get("Value1"), "0"), _str(d.get("Value2"), "false")),
}


def build_command(cmd_dict: dict) -> BaseCommand:
    """Instantiate an `aqw-python` BaseCommand from a serialized Grimoire `.gbot` command dict."""
    cls_name = _class_name_from_type(cmd_dict.get("$type", ""))
    factory = COMMAND_REGISTRY.get(cls_name)
    if factory is None:
        raise ValueError(f"Unsupported Grimoire command type: {cls_name!r} ({cmd_dict.get('$type', '')})")
    return factory(cmd_dict)


@dataclass
class GbotConfig:
    commands: List[BaseCommand] = field(default_factory=list)
    skills: List[dict] = field(default_factory=list)
    quests: List[dict] = field(default_factory=list)
    drops: List[str] = field(default_factory=list)
    items: List[str] = field(default_factory=list)
    boosts: List[dict] = field(default_factory=list)
    server_name: str = ""
    bot_delay: int = 1000
    relog_delay: int = 5000
    auto_relogin: bool = False
    exit_combat_before_rest: bool = True
    exit_combat_before_quest: bool = True
    enable_pickup: bool = True
    enable_rejection: bool = False
    rest_hp: int = 60
    rest_mp: int = 60
    restart_upon_death: bool = True
    skip_attack: bool = False
    skip_delay_index_if: bool = True
    walk_speed: int = 8
    skill_delay: int = 500
    wait_for_skill: bool = False
    wait_for_all_skills: bool = False
    bank_on_stop: bool = False
    follow_name: str = ""
    author: str = ""
    description: str = ""
    source_path: Optional[str] = None
    raw: dict = field(default_factory=dict)


def _parse_skill_entry(raw_skill: dict) -> dict:
    s_type_enum = _int(raw_skill.get("Type"), 0)
    safe_type = _int(raw_skill.get("SType"), 0)
    is_label = s_type_enum == 2 or str(raw_skill.get("Text", "")).startswith("[")
    return {
        "text": _str(raw_skill.get("Text"), ""),
        "index": _int(raw_skill.get("Index"), 0),
        "is_label": is_label,
        "is_safe": s_type_enum == 1,
        "safe_value": raw_skill.get("SafeValue"),
        "safe_mp": _bool(raw_skill.get("IsSafeMp"), False),
        "safe_less_than": safe_type == 0 and raw_skill.get("SafeType") == 0,
        "wait_cd": _bool(raw_skill.get("waitCd"), False) or _bool(raw_skill.get("Wait"), False),
    }


def parse_gbot(source: Union[str, Path, dict]) -> GbotConfig:
    """Parse a Grimlite-Li `.gbot` JSON file path or dict into a `GbotConfig`."""
    source_path: Optional[str] = None
    if isinstance(source, dict):
        data = source
    else:
        source_path = str(source)
        with open(source_path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)

    commands_list = [build_command(c) for c in _extract_values(data.get("Commands"))]
    skills_list = [_parse_skill_entry(s) for s in _extract_values(data.get("Skills"))]
    quests_list = [
        {
            "quest_id": _int(q.get("QuestID"), 0),
            "item_id": q.get("ItemId"),
            "safe_relogin": _bool(q.get("SafeRelogin"), False),
        }
        for q in _extract_values(data.get("Quests"))
        if _int(q.get("QuestID"), 0) > 0
    ]
    drops_list = [str(x) for x in _extract_values(data.get("Drops")) if x]
    items_list = [str(x) for x in _extract_values(data.get("Items")) if x]
    boosts_list = list(_extract_values(data.get("Boosts")))

    server_obj = data.get("Server") or {}
    server_name = _str(server_obj.get("sName"), "") if isinstance(server_obj, dict) else ""

    follow = _str(data.get("FollowName"), "").strip()
    if follow.lower() == "player":
        follow = ""

    return GbotConfig(
        commands=commands_list,
        skills=skills_list,
        quests=quests_list,
        drops=drops_list,
        items=items_list,
        boosts=boosts_list,
        server_name=server_name,
        bot_delay=_int(data.get("BotDelay"), 1000),
        relog_delay=_int(data.get("RelogDelay"), 5000),
        auto_relogin=_bool(data.get("AutoRelogin"), False),
        exit_combat_before_rest=_bool(data.get("ExitCombatBeforeRest"), True),
        exit_combat_before_quest=_bool(data.get("ExitCombatBeforeQuest"), True),
        enable_pickup=_bool(data.get("EnablePickup"), True),
        enable_rejection=_bool(data.get("EnableRejection"), False),
        rest_hp=_int(data.get("RestHp"), 60),
        rest_mp=_int(data.get("RestMp"), 60),
        restart_upon_death=_bool(data.get("RestartUponDeath"), True),
        skip_attack=_bool(data.get("SkipAttack"), False),
        skip_delay_index_if=_bool(data.get("SkipDelayIndexIf"), True),
        walk_speed=_int(data.get("WalkSpeed"), 8),
        skill_delay=_int(data.get("SkillDelay"), 500),
        wait_for_skill=_bool(data.get("WaitForSkill"), False),
        wait_for_all_skills=_bool(data.get("WaitForAllSkills"), False),
        bank_on_stop=_bool(data.get("BankOnStop"), False),
        follow_name=follow,
        author=_str(data.get("Author"), ""),
        description=_str(data.get("Description"), ""),
        source_path=source_path,
        raw=data,
    )


def apply_gbot_to_bot(
    bot: Bot,
    config: GbotConfig,
    *,
    pass_drop_list: bool = False,
    pass_skill_preset: bool = False,
) -> Bot:
    """Configure an existing `Bot` instance with a parsed `GbotConfig`."""
    bot.reset_cmds()
    bot.add_cmds(config.commands)
    bot.cmdDelay = config.bot_delay
    bot.enable_pickup = config.enable_pickup
    bot.enable_rejection = config.enable_rejection
    bot.exit_combat_before_rest = config.exit_combat_before_rest
    bot.exit_combat_before_quest = config.exit_combat_before_quest
    bot.rest_hp = config.rest_hp
    bot.rest_mp = config.rest_mp
    bot.restart_upon_death = config.restart_upon_death
    bot.skip_attack = config.skip_attack
    bot.walk_speed = config.walk_speed
    bot.skill_delay = config.skill_delay
    bot.wait_for_skill = config.wait_for_skill
    bot.wait_for_all_skills = config.wait_for_all_skills
    bot.bank_on_stop = config.bank_on_stop
    bot.items_list = list(config.items)
    if config.source_path:
        bot.gbot_base_dir = os.path.dirname(os.path.abspath(config.source_path))
    if config.follow_name:
        bot.follow_player = config.follow_name

    # Drops
    merged_drops = list(bot.items_drop_whitelist) if pass_drop_list else []
    seen_lower = {d.lower() for d in merged_drops}
    for d in config.drops:
        if d.lower() not in seen_lower:
            merged_drops.append(d)
            seen_lower.add(d.lower())
    bot.items_drop_whitelist = merged_drops

    # Skills
    if not (pass_skill_preset and bot.gbot_skills):
        bot.gbot_skills = list(config.skills)
        bot.active_skill_set = None
        bot.gbot_skill_index = 0

    # Auto Quests
    bot.registered_auto_quest_ids = []
    bot.gbot_quests = list(config.quests)
    for q in config.quests:
        qid = q["quest_id"]
        if qid not in bot.registered_auto_quest_ids:
            bot.registered_auto_quest_ids.append(qid)

    return bot


def create_bot_from_gbot(
    source: Union[str, Path, dict],
    username: str,
    password: str,
    server: Optional[str] = None,
    room_number: Optional[int] = None,
    **bot_kwargs,
) -> Bot:
    """Create and configure a ready-to-run `Bot` from a `.gbot` file or dict."""
    config = parse_gbot(source)
    target_server = server or config.server_name or "Twilly"
    defaults = {
        "roomNumber": room_number,
        "cmdDelay": config.bot_delay,
        "autoRelogin": config.auto_relogin,
        "showLog": True,
        "showChat": True,
    }
    defaults.update(bot_kwargs)
    bot = Bot(**defaults)
    bot.set_login_info(username, password, target_server)
    apply_gbot_to_bot(bot, config)
    return bot
