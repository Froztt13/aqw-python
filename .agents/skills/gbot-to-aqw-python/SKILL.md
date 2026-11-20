---
name: gbot-to-aqw-python
description: >-
  Converts Grimoire bot (.gbot) JSON files into aqw-python bot scripts.
  Use whenever the user asks to convert, translate, port, or migrate a .gbot file
  or Grimoire botting configuration into an aqw-python script (either command-list
  format under bot_cmds/ or scriptable async format under bot/).
---

# Grimoire (.gbot) to aqw-python Converter Skill

Guide and comprehensive mapping reference for converting Grimoire `.gbot` configurations (JSON) into Python bot scripts for `aqw-python`.

Reference C# command definitions are located in `ref/Commands/`.

---

## 1. Structure of a `.gbot` File

A `.gbot` file is a JSON document containing:
- `Commands.$values`: An ordered array of command objects. Each object has `$type` specifying the command class.
- `Quests.$values`: List of registered auto quests (`QuestID`).
- `Drops.$values`: Whitelist of item drop names automatically picked up.
- `Skills.$values`: Skill list definitions (indexes 1–4, skill names, safe values).
- `Server`: Target server configuration (e.g. `Twilly`, `Artix`, `Alteon`).
- `BotDelay`: Delay between commands in milliseconds (maps to `cmdDelay`).

---

## 2. Target Output Formats in `aqw-python`

### Format A: Command List (`bot_cmds/*.py`)
Standard procedural execution matching `bot_cmds/lr/1_revenant_spellscroll.py` and `bot_cmds/farm_stars_destroyed.py`:
- Initializes `b = Bot(roomNumber=..., itemsDropWhiteList=..., cmdDelay=..., showLog=True, ...)`
- Sets credentials: `b.set_login_info(username, password, server)`
- Populates command list: `b.add_cmds([...])`
- Executes bot: `asyncio.run(b.start_bot())`

### Format B: Scriptable Async (`bot/*.py`)
Modular coroutine execution matching `bot/LR/core_lr.py` and `bot/void_aura.py`:
- Exposes `async def main(cmd: Command):`
- Uses high-level asynchronous primitives: `await hunt_item(...)`, `await cmd.ensure_accept_quest(...)`, `await cmd.ensure_turn_in_quest(...)`
- Can be launched via `start.py` or directly via `if __name__ == "__main__": asyncio.run(bot.start_bot(main))`

---

## 3. Command Mapping Table (Grimoire `ref/Commands` -> `aqw-python`)

### A. Combat Commands (`ref/Commands/Combat/`)

| Grimoire Command (`$type`) | Key Grimoire Fields | `aqw-python` Command / Function |
| :--- | :--- | :--- |
| `CmdShortHunt` | `Map`, `Cell`, `Pad`, `Monster`, `ItemName`, `Quantity` | `*hunt_item_cmds(item_name, item_qty, map_name, cell=..., pad=..., monster_name=...)` or `await hunt_item(...)` |
| `CmdKill` | `Monster` | `cmd.KillCmd(monster_name)` |
| `CmdKillFor` | `Monster`, `ItemName`, `Quantity`, `ItemType` | `*hunt_item_cmds(item_name, qty, ...)` |
| `CmdAttack` | `Monster` | `cmd.KillCmd(monster_name)` or `*attack(monster_name)` |
| `CmdUseSkill` | `Index` (1-4) | `cmd.UseSkillCmd(index, monster_name)` |
| `CmdRest` | - | `cmd.SleepCmd(ms)` |

### B. Map Commands (`ref/Commands/Map/`)

| Grimoire Command (`$type`) | Key Grimoire Fields | `aqw-python` Command |
| :--- | :--- | :--- |
| `CmdJoin` | `Map`, `Cell`, `Pad` | `cmd.JoinMapCmd(map_name, room_number)`, followed by `cmd.JumpCmd(cell, pad)` |
| `CmdMoveToCell` | `Cell`, `Pad` | `cmd.JumpCmd(cell, pad)` |
| `CmdWalk` | `X`, `Y` | `cmd.WalkCmd(x, y)` |

### C. Quest Commands (`ref/Commands/Quest/`)

| Grimoire Command (`$type`) | Key Grimoire Fields | `aqw-python` Command |
| :--- | :--- | :--- |
| `CmdAcceptQuest` | `QuestID` | `cmd.AcceptQuestCmd(quest_id)` |
| `CmdCompleteQuest` | `QuestID`, `ItemId` | `cmd.TurnInQuestCmd(quest_id, item_id)` |
| `Quests` (Root JSON array) | `QuestID` | `cmd.RegisterQuestCmd(quest_id)` |

### D. Item Commands (`ref/Commands/Item/`)

| Grimoire Command (`$type`) | Key Grimoire Fields | `aqw-python` Command |
| :--- | :--- | :--- |
| `CmdBankTransfer` | Transfer direction | `cmd.BankToInvCmd(item_name)` / `cmd.InvToBankCmd(item_name)` |
| `CmdEquip` | `ItemName` | `cmd.EquipItemCmd(item_name)` |
| `CmdBuy` | `ShopId`, `ItemName`, `Qty` | `cmd.BuyItemCmd(item_name, shop_id, qty)` |
| `CmdSell` | `ItemName` | `cmd.SellItemCmd(item_name)` |
| `CmdMapItem` | `ItemId` | `cmd.GetMapItemCmd(item_id)` |
| `CmdGetDrop` | `ItemName` | Added to `itemsDropWhiteList` or `cmd.add_drop(item)` |

### E. Flow Control & Misc (`ref/Commands/Misc/`)

| Grimoire Command (`$type`) | Key Grimoire Fields | `aqw-python` Command |
| :--- | :--- | :--- |
| `CmdLabel` | `Name` | `cmd.LabelCmd(label_name)` |
| `CmdGotoLabel` | `Label` | `cmd.ToLabelCmd(label_name)` |
| `CmdDelay` | `Delay` (ms) | `cmd.SleepCmd(ms)` |
| `CmdStop` | - | `cmd.StopBotCmd(msg)` |
| `CmdIndex` | `Type`, `Index` | `cmd.UpIndexCmd()`, `cmd.DownIndexCmd()`, `cmd.ToIndexCmd(index)` |
| `CmdClientMessage` / `CmdLog` | `Message` | `cmd.MessageCmd(msg)` |
| `CmdProvoke` / `CmdToggleProvoke` | - | `cmd.StartAggroCmd()`, `cmd.StopAggroCmd()` |

### F. Statements / Conditionals (`ref/Commands/Misc/Statements/`)

In Grimoire, statement commands check a condition. If the condition is **FALSE**, Grimoire skips the single command directly following it (`instance.Index++`). In `aqw-python`, statement commands (`IsInInvCmd`, `IsInBankCmd`, etc.) implement the identical skip logic (`if False: bot.index += 1`).

| Grimoire Statement (`$type`) | `Value1` / `Value2` | `aqw-python` Equivalent |
| :--- | :--- | :--- |
| `CmdInInventory` | Item, Qty | `cmd.IsInInvCmd(itemName=item, itemQty=qty, operator=">=")` |
| `CmdNotInInventory` | Item, Qty | `cmd.IsInInvCmd(itemName=item, itemQty=qty, operator="<")` |
| `CmdInBank` | Item | `cmd.IsInBankCmd(itemName=item)` |
| `CmdInTemp` | Item, Qty | `cmd.IsInInvCmd(itemName=item, itemQty=qty, operator=">=", isTemp=True)` |
| `CmdMapIs` | Map | `cmd.IsInMapCmd(map_name)` |
| `CmdMapIsNot` | Map | `cmd.IsNotInMapCmd(map_name)` |
| `CmdQuestInProgress` | QuestID | `cmd.QuestInProgressCmd(quest_id)` |
| `CmdQuestNotInProgress` | QuestID | `cmd.QuestNotInProgressCmd(quest_id)` |
| `CmdQuestCompleted` | QuestID | `cmd.CanTurnInQuestCmd(quest_id)` |
| `CmdQuestNotCompleted` | QuestID | `cmd.CannotTurnInQuestCmd(quest_id)` |
| `CmdEquipped` | Item | `cmd.IsItemEquipedCmd(item_name)` |
| `CmdNotEquipped` | Item | `cmd.IsItemNotEquipedCmd(item_name)` |

---

## 4. Conversion Procedure

When converting a `.gbot` file:
1. **Read & Parse JSON**: Read the uploaded or specified `.gbot` file.
2. **Extract Metadata**:
   - `Drops.$values` &rarr; `itemsDropWhiteList` list.
   - `Quests.$values` &rarr; auto-register with `cmd.RegisterQuestCmd(quest_id)`.
   - `BotDelay` &rarr; `cmdDelay`.
3. **Analyze Hunting & Tasks**:
   - Consecutive `CmdShortHunt` calls map cleanly to `*hunt_item_cmds(...)` blocks.
   - If farming for a final reward item (e.g. from quest or drops), wrap the hunting tasks in a `LabelCmd` and check `IsInInvCmd(target_item, target_qty, ">=")` with `StopBotCmd()`.
   - Add loop continuation: `cmd.ToLabelCmd(label_farming)`.
4. **Un-bank Pre-flight**:
   - Use `*un_bank_items(white_list_items)` at the start so items already banked are retrieved.
5. **Generate Output**:
   - Save to `bot_cmds/<bot_name>.py` (or provide both `bot_cmds/` and `bot/`).
   - Run `python3 -m py_compile <path>` to verify syntax.
