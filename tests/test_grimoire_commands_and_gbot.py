import asyncio
import glob
import json
import re
import tempfile
import unittest
from pathlib import Path

import commands as cmd
from core.bot import Bot
from core.command import Command
from gbot import COMMAND_REGISTRY, apply_gbot_to_bot, build_command, create_bot_from_gbot, parse_gbot
from model.aura import Aura
from model.faction import Faction
from model.inventory import ItemInventory
from model.monster import Monster
from model.player_area import PlayerArea
from model.shop import Shop


def _run(coro):
    return asyncio.run(coro)


class FakeBot(Bot):
    def __init__(self):
        super().__init__(showLog=False, showDebug=False, showChat=False)
        self.sent_packets: list[str] = []
        self.is_client_connected = True
        self.areaId = 12345
        self.roomNumber = 9999
        self.strMapName = "battleon"
        self.username = "Tester"
        self.username_id = "1001"
        self.user_id = "1001"
        self.player.USER = "Tester"
        self.player.CHARID = 42
        self.player.LEVEL = 100
        self.player.GOLD = 500000
        self.player.CELL = "Enter"
        self.player.PAD = "Spawn"
        self.player.CURRENT_HP = 1500
        self.player.MAX_HP = 3000
        self.player.MANA = 80
        self.player.MAX_MP = 100

    def write_message(self, message):
        self.sent_packets.append(message)
        return None


class TestAllCSharpCommandsCovered(unittest.TestCase):
    def test_every_ibotcommand_class_is_registered(self):
        cs_files = sorted(glob.glob("ref/Commands/**/*.cs", recursive=True))
        self.assertGreater(len(cs_files), 100)
        missing = []
        for path in cs_files:
            with open(path, encoding="utf-8-sig") as f:
                src = f.read()
            for m in re.finditer(r"class\s+(\w+)\s*:\s*[^\{]*\bIBotCommand\b", src):
                cls_name = m.group(1)
                if cls_name not in COMMAND_REGISTRY:
                    missing.append((path, cls_name))
        self.assertEqual(missing, [], f"Unregistered IBotCommand classes: {missing}")

    def test_instantiate_all_registered_commands(self):
        for name, factory in COMMAND_REGISTRY.items():
            instance = factory({"$type": f"Grimoire.Botting.Commands.{name}, Grimoire"})
            self.assertIsNotNone(instance)
            _ = instance.to_string()


class TestRefGbotParsing(unittest.TestCase):
    def test_parse_all_ref_archmage_gbots(self):
        gbot_files = sorted(glob.glob("ref/Archmage/*.gbot"))
        self.assertEqual(len(gbot_files), 10)
        for path in gbot_files:
            cfg = parse_gbot(path)
            self.assertGreater(len(cfg.commands), 0, f"No commands in {path}")
            bot = create_bot_from_gbot(path, "user", "pass")
            self.assertEqual(len(bot.cmds), len(cfg.commands))
            self.assertEqual(bot.cmdDelay, cfg.bot_delay)
            self.assertEqual(bot.items_drop_whitelist, list(dict.fromkeys(cfg.drops)))


class TestStatementAndMiscCommands(unittest.TestCase):
    def setUp(self):
        self.bot = FakeBot()
        self.cmd = Command(self.bot)

    def test_variables_and_ints(self):
        self.bot.cmds = [
            cmd.SetVarCmd("target_map", "yulgar"),
            cmd.SetVarCmd("weapon_name", "{weapon}"),
            cmd.UpdateVarCmd("target_map", "nexus"),
            cmd.IntCmd("Set", "cycle", 3),
            cmd.IntCmd("Upper", "cycle"),
            cmd.Int2Cmd("next_cycle", "[cycle]+2"),
            cmd.VarEqualVarCmd("[target_map]", "nexus"),
            cmd.MessageCmd("var_ok"),
            cmd.IntIsCmd("next_cycle", "6"),
            cmd.MessageCmd("int_ok"),
            cmd.IntGreaterThanCmd("next_cycle", "6"),
            cmd.MessageCmd("gte_ok"),
            cmd.IntLessThanCmd("next_cycle", "6"),
            cmd.MessageCmd("lte_ok"),
            cmd.IntEqualIntCmd("cycle", "next_cycle"),
            cmd.MessageCmd("should_skip"),
            cmd.ClearTempCmd(),
        ]
        # Set equipped weapon
        wep = ItemInventory({"sName": "Necrotic Sword of Doom", "ItemID": 1, "sES": "Weapon", "bEquip": 1})
        self.bot.player.INVENTORY.append(wep)

        executed = []
        while self.bot.index < len(self.bot.cmds):
            c = self.bot.cmds[self.bot.index]
            if isinstance(c, cmd.MessageCmd):
                executed.append(c.msg)
            _run(c.execute(self.bot, self.cmd))
            self.bot.index += 1

        self.assertEqual(executed, ["var_ok", "int_ok", "gte_ok", "lte_ok"])
        self.assertEqual(self.bot.temp_vars, {})
        self.assertEqual(self.bot.temp_ints, {})

    def test_inventory_bank_temp_house_maxstack_statements(self):
        self.bot.player.INVENTORY.append(
            ItemInventory({"sName": "Gold Voucher 500k", "ItemID": 64935, "iQty": 10, "iStk": 10, "bEquip": 1, "sES": "co"})
        )
        self.bot.player.BANK.append(
            ItemInventory({"sName": "Bank Relic", "ItemID": 777, "iQty": 3})
        )
        self.bot.player.TEMPINVENTORY.append(
            ItemInventory({"sName": "Temp Essence", "ItemID": 888, "iQty": 5, "bTemp": 1})
        )
        self.bot.player.HOUSE.append(
            ItemInventory({"sName": "House Trophy", "ItemID": 999, "iQty": 1, "bHouse": 1})
        )
        self.bot.dropped_items = [{"item_id": "555", "item_name": "Drop Gem", "picked_up": False}]
        self.bot.items_list = ["Gold Voucher 500k"]

        checks = [
            (cmd.IsInInvCmd("64935", "10"), True),
            (cmd.NotInInvCmd("Gold Voucher 500k", "11"), True),
            (cmd.IsMaxStackCmd("Gold Voucher 500k"), True),
            (cmd.IsNotMaxStackCmd("Gold Voucher 500k"), False),
            (cmd.InBankOrInventCmd("Bank Relic", "3"), True),
            (cmd.NotInBankAndInventCmd("Missing Item", "1"), True),
            (cmd.NotInBankCmd("Missing", "1"), True),
            (cmd.InTempCmd("Temp Essence", "5"), True),
            (cmd.NotInTempCmd("Temp Essence", "6"), True),
            (cmd.InHouseCmd("House Trophy", "1"), True),
            (cmd.NotInHouseCmd("Other House", "1"), True),
            (cmd.ItemPickupableCmd("Drop Gem"), True),
            (cmd.ItemNotPickupableCmd("Other Drop"), True),
            (cmd.ListInInvCmd(), True),
            (cmd.IsItemEquipedCmd("Gold Voucher 500k"), True),
            (cmd.IsItemNotEquipedCmd("Nonexistent Item"), True),
        ]
        for c, expected in checks:
            self.bot.index = 0
            _run(c.execute(self.bot, self.cmd))
            did_pass = (self.bot.index == 0)
            self.assertEqual(did_pass, expected, f"Failed check for {c.__class__.__name__}")

    def test_player_monster_target_aura_statements(self):
        self.bot.player.addFaction(Faction({"FactionID": 1, "sName": "Spellcrafting", "iRep": 302500}))
        self.bot.player.addAura([{"nam": "Darkness", "isNew": True, "dur": 10}])
        self.bot.player.addAura([{"nam": "Darkness", "isNew": False, "dur": 10}])  # aura_val = 2

        mon = Monster({"MonMapID": 7, "MonID": 99, "intState": 1, "intHP": 450, "intHPMax": 1000})
        mon.mon_name = "Ultra Boss"
        mon.frame = "Enter"
        mon.addAura([{"nam": "Shield", "isNew": True, "dur": 5}])
        self.bot.monsters = [mon]
        self.bot.player.setLastTarget(mon)

        self.bot.player_in_area = [
            PlayerArea({"strUsername": "Tester", "strFrame": "Enter", "intHP": 500, "intHPMax": 1000}),
            PlayerArea({"strUsername": "Ally", "strFrame": "r2", "intHP": 300, "intHPMax": 1000}),
        ]
        self.bot.last_animation_msg = "boss prepares a counter attack!"

        checks = [
            (cmd.CellIsCmd("Enter"), True),
            (cmd.CellIsNotCmd("r2"), True),
            (cmd.IsInMapCmd("battleon-9999"), True),
            (cmd.IsNotInMapCmd("yulgar"), True),
            (cmd.FactionRankGreaterThanCmd("Spellcrafting", "10"), True),
            (cmd.FactionRankLessThanCmd("Spellcrafting", "10"), False),
            (cmd.GoldGreaterThanCmd("100000"), True),
            (cmd.GoldLessThanCmd("600000"), True),
            (cmd.LevelIsCmd("100"), True),
            (cmd.LevelGreaterThanCmd("90"), True),
            (cmd.LevelLessThanCmd("101"), True),
            (cmd.HealthGreaterThanCmd("40%"), True),
            (cmd.HealthLessThanCmd("60%"), True),
            (cmd.ManaGreaterThanCmd("50"), True),
            (cmd.ManaLessThanCmd("90"), True),
            (cmd.NameEqualsCmd("tester"), True),
            (cmd.HasTargetCmd(), True),
            (cmd.TargetHealthGreaterThanCmd("400", "false"), True),
            (cmd.TargetHealthLessThanCmd("500", "false"), True),
            (cmd.TargetHealthBetweenCmd("400,500", "false"), True),
            (cmd.MonsterInRoomCmd("Ultra Boss"), True),
            (cmd.MonsterNotInRoomCmd("Slime"), True),
            (cmd.MonstersGreaterThanCmd("0"), True),
            (cmd.MonstersLessThanCmd("2"), True),
            (cmd.MonsterHealthGreaterThanCmd("Ultra Boss", "400"), True),
            (cmd.MonsterHealthLessThanCmd("Ultra Boss", "500"), True),
            (cmd.PlayerAuraEqualsCmd("Darkness", "2"), True),
            (cmd.PlayerAuraGreaterThanCmd("Darkness", "1"), True),
            (cmd.TargetAuraEqualsCmd("Shield", "1"), True),
            (cmd.TargetAuraDurationCmd("Shield", "6000", target_id=7), True),
            (cmd.PlayerInRoomCmd("Ally"), True),
            (cmd.PlayerNotInRoomCmd("Stranger"), True),
            (cmd.PlayerIsInCellCmd("Ally", "r2"), True),
            (cmd.PlayerIsNotInCellCmd("Ally", "Enter"), True),
            (cmd.PlayerIsInMyCellCmd("Tester"), True),
            (cmd.PlayerIsNotInMyCellCmd("Ally"), True),
            (cmd.PlayersGreaterThanCmd("1"), True),
            (cmd.PlayersLessThanCmd("3"), True),
            (cmd.PlayerInMyCellGreaterThanCmd("0"), True),
            (cmd.PlayerInMyCellLessThanCmd("2"), True),
            (cmd.PlayerHpLessThanCmd("Ally", "50"), True),
            (cmd.PlayerHpGreaterThanCmd("Tester", "40"), True),
            (cmd.SpecialAnimsCmd("counter attack"), True),
        ]
        for c, expected in checks:
            self.bot.index = 0
            _run(c.execute(self.bot, self.cmd))
            did_pass = (self.bot.index == 0)
            self.assertEqual(did_pass, expected, f"Failed check for {c.__class__.__name__}")

    def test_packet_formatting_and_sell_and_bank_swap(self):
        self.bot.player.INVENTORY.append(ItemInventory({"sName": "Gold Voucher", "ItemID": 100, "CharItemID": 200, "iQty": 5}))
        self.bot.player.BANK.append(ItemInventory({"sName": "Bank Sword", "ItemID": 300, "CharItemID": 400, "iQty": 1}))

        # Packet placeholders
        self.bot.temp_vars["item"] = "1234"
        pkt_cmd = cmd.PacketCmd("%xt%zm%test%{ROOM_ID}%PLAYERNAME%[item]%{GETMAP}%--1%", delay=0)
        _run(pkt_cmd.execute(self.bot, self.cmd))
        self.assertEqual(self.bot.sent_packets[-1], "%xt%zm%test%12345%Tester%1234%battleon%-1%")

        # Sell negative (sell until 2 left => sells 3)
        sell_cmd = cmd.SellItemCmd("Gold Voucher", "-2")
        _run(sell_cmd.execute(self.bot, self.cmd))
        self.assertIn("%xt%zm%sellItem%12345%100%3%200%", self.bot.sent_packets[-1])

        # Bank swap
        swap_cmd = cmd.BankSwapCmd("Bank Sword", "Gold Voucher")
        _run(swap_cmd.execute(self.bot, self.cmd))
        self.assertTrue(any("%xt%zm%bankSwapInv%12345%100%200%300%400%" in p for p in self.bot.sent_packets))
        self.assertTrue(self.bot.player.isInInventory("Bank Sword")[0])
        self.assertTrue(self.bot.player.isInBank("Gold Voucher")[0])

    def test_load_bot_and_return_stack(self):
        sub_gbot = {
            "$type": "Grimoire.Botting.Configuration, Grimoire",
            "Commands": {
                "$values": [
                    {"$type": "Grimoire.Botting.Commands.Misc.CmdLog, Grimoire", "Text": "sub"},
                    {"$type": "Grimoire.Botting.Commands.Misc.CmdReturn, Grimoire"},
                ]
            },
            "Drops": {"$values": ["SubDrop"]},
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            sub_path = Path(tmpdir) / "sub.gbot"
            sub_path.write_text(json.dumps(sub_gbot), encoding="utf-8")

            self.bot.items_drop_whitelist = ["MainDrop"]
            self.bot.cmds = [
                cmd.LoadBotCmd(bot_file_path=str(sub_path), pass_drop_list=True),
                cmd.MessageCmd("after_return"),
            ]
            self.bot.index = 0
            _run(self.bot.cmds[0].execute(self.bot, self.cmd))
            self.assertEqual(self.bot.index, -1)
            self.assertEqual(len(self.bot.cmds), 2)
            self.assertIn("MainDrop", self.bot.items_drop_whitelist)
            self.assertIn("SubDrop", self.bot.items_drop_whitelist)

            # Execute CmdReturn
            _run(self.bot.cmds[1].execute(self.bot, self.cmd))
            self.assertEqual(self.bot.index, 0)
            self.assertEqual(len(self.bot.cmds), 2)
            self.assertIsInstance(self.bot.cmds[1], cmd.MessageCmd)

    def test_join_map_cmd_waits_and_jumps_cell(self):
        async def _scenario():
            join_cmd = cmd.JoinMapCmd("guardiantree-99999", cell="r12", pad="Left")

            async def _simulate_server():
                await asyncio.sleep(0.05)
                self.bot.areaId = 777
                self.bot.strMapName = "guardiantree"
                self.bot.player.CELL = "Enter"
                self.bot.player.PAD = "Spawn"
                self.bot.is_joining_map = False

            srv_task = asyncio.create_task(_simulate_server())
            await join_cmd.execute(self.bot, self.cmd)
            await srv_task

        _run(_scenario())
        self.assertEqual(self.bot.player.CELL, "r12")
        self.assertEqual(self.bot.player.PAD, "Left")
        self.assertTrue(any("%xt%zm%moveToCell%777%r12%Left%" in p for p in self.bot.sent_packets))

    def test_kill_and_short_hunt_use_hunt_attack_engine(self):
        from model.skill import Skill
        self.bot.player.SKILLS = [
            Skill({"ref": "aa", "typ": "aa", "tgt": "h", "mp": -15, "cd": 1500, "tgtMax": 1}),
            Skill({"ref": "a1", "typ": "m", "tgt": "h", "mp": 10, "cd": 6000, "tgtMax": 1}),
            Skill({"ref": "a2", "typ": "m", "tgt": "h", "mp": 10, "cd": 4000, "tgtMax": 1}),
        ]
        mon = Monster({"MonMapID": 1, "MonID": 10, "intState": 1, "intHP": 1000, "intHPMax": 1000})
        mon.mon_name = "Terrane"
        mon.frame = "r12"
        self.bot.monsters = [mon]
        self.bot.strMapName = "guardiantree"
        self.bot.player.CELL = "r12"
        self.bot.player.PAD = "Left"
        self.bot.gbot_skills = [
            {"text": "Skill 1", "index": 1, "is_label": False, "is_safe": False},
            {"text": "Skill 2", "index": 2, "is_label": False, "is_safe": False},
        ]

        # Test KillCmd kills using readiness scheduler (highest cooldown skill 1 first)
        async def _kill_scenario():
            async def _kill_mon_soon():
                await asyncio.sleep(0.15)
                mon.current_hp = 0
                mon.is_alive = False

            t = asyncio.create_task(_kill_mon_soon())
            await cmd.KillCmd("Terrane").execute(self.bot, self.cmd)
            await t

        _run(_kill_scenario())
        self.assertTrue(any("%xt%zm%gar%1%0%a1>m:1%wvz%" in p for p in self.bot.sent_packets))

        # Test ShortHuntCmd completes when item drops into inventory
        self.bot.sent_packets.clear()
        mon.current_hp = 1000
        mon.is_alive = True

        async def _short_hunt_scenario():
            async def _deliver_item():
                await asyncio.sleep(0.15)
                self.bot.player.TEMPINVENTORY.append(
                    ItemInventory({"sName": "Terrane Defeated", "ItemID": 9001, "iQty": 1, "bTemp": 1})
                )

            t = asyncio.create_task(_deliver_item())
            await cmd.ShortHuntCmd(
                map_name="guardiantree",
                cell="r12",
                pad="Left",
                monster="Terrane",
                item_name="Terrane Defeated",
                quantity="1",
                item_type=1,
            ).execute(self.bot, self.cmd)
            await t

        _run(_short_hunt_scenario())
        self.assertTrue(any("%xt%zm%gar%" in p for p in self.bot.sent_packets))


if __name__ == "__main__":
    unittest.main()
