# AQW Python Bot

A comprehensive automation toolkit and desktop control hub for **AdventureQuest Worlds (AQW)** supporting Grimlite-Li `.gbot` scripts, sequential command queues, async Python bot scripts, and multi-account ultra/dungeon coordination.

> **Notice**: This software is designed for educational purposes and to assist with repetitive in-game tasks. Users are responsible for ensuring compliance with AQW's terms of service.

## Features

- **Grimlite-Li `.gbot` Support**: Parse, inspect, and execute `.gbot` bot files via CLI (`run_gbot.py`) or the AQW Solo Bot Hub UI, backed by Grimoire-compatible commands (`commands/`) and conditional statements (`commands/statements/`).
- **AQW Bot Hub (Desktop GUI)**: PyWebView + Bottle web dashboard (`app/build_hub_app.py`) with multi-account management, live telemetry, and dedicated panels:
  - **AQW Solo Bot** (supports `bot/`, `bot_cmds/`, and `.gbot` with live sequential command highlighting)
  - **Slavery Bot**, **Temple Bot**, and **Maid Eclipse**
  - **Ultra Daily**, **Ultra Speaker**, **Ultra Gramiel**, and **Weekly Doom**
  - **Config Player** (`players.json` management)
- **Dual Scripting Modes**:
  - **Sequential Command Mode** (`bot_cmds/`) for ordered command lists and `.gbot` workflows
  - **Scriptable Async Mode** (`bot/`) with full `async/await` control via `core/command.py`
- **Quest, Combat, Inventory & Bank Automation**: Priority monster targeting (`templates/hunt.py`), skill rotations, quest accept/turn-in, buy/sell/equip, bank swaps, and map/cell navigation.

## System Requirements

- **Python 3.9 or higher** - [Download Python](https://www.python.org/downloads/)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Froztt13/aqw-python.git
   cd aqw-python
   ```
2. (Recommended) Create and activate a virtual environment, then install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate        # macOS / Linux
   # venv\Scripts\activate         # Windows

   pip install -r requirements.txt
   ```

## Usage

### 1. AQW Bot Hub (Desktop App)

Run the desktop hub directly from source:
```bash
python app/build_hub_app.py
```

Build standalone executables with PyInstaller:
```bash
# macOS (.app bundle in dist/AQW_Bot_Hub.app)
python app/build_hub_app.py build

# Windows (.exe in dist/AQW_Bot_Hub-Windows.exe)
python app/build_hub_app_win.py
```

### 2. Running Grimlite-Li `.gbot` Files (`run_gbot.py`)

Inspect a `.gbot` file without logging in:
```bash
python run_gbot.py path/to/bot.gbot --inspect
```

Run a `.gbot` file directly:
```bash
python run_gbot.py path/to/bot.gbot -u "username" -p "password" -s "Twilly" -r 9099
```

Optional flags:
- `--debug`: Enable debug logging
- `-r, --room`: Override private room number

You can also browse and run `.gbot` files inside **AQW Bot Hub -> AQW Solo Bot**, which displays the parsed command sequence on the right panel and highlights the active command while running.

### 3. Sequential Command Execution (`bot_cmds/`)

Ideal for ordered command sequences.

Run an existing sequential bot:
```bash
python -m bot_cmds.bot_tes
```

Example custom script in `bot_cmds/`:
```python
import asyncio
from core.bot import Bot
import commands as cmd
from templates.attack import attack_monster
from templates.general import un_bank_items

drop_whitelist = [
    "Unidentified 19",
    "Unidentified 13",
    "Tainted Gem",
    "Dark Crystal Shard",
    "Diamond of Nulgath",
    "Voucher of Nulgath",
    "Voucher of Nulgath (non-mem)",
    "Random Weapon of Nulgath",
    "Gem of Nulgath",
    "Relic of Chaos",
]

b = Bot(
    roomNumber=9099,
    itemsDropWhiteList=drop_whitelist,
    cmdDelay=1000,
    showLog=True,
    showDebug=False,
    showChat=True,
)
b.set_login_info("username", "password", "server")

b.add_cmds([
    *un_bank_items(items=drop_whitelist),
    cmd.RegisterQuestCmd(2857),
    cmd.JoinMapCmd("escherion"),
    cmd.JumpCmd("Boss", "Left"),
    cmd.LabelCmd("ATK"),
    *attack_monster(monster_name="Staff of Inversion,Escherion"),
    cmd.ToLabelCmd("ATK"),
    cmd.StopBotCmd(),
])

asyncio.run(b.start_bot())
```

### 4. Scriptable Async Mode (`bot/` & `start.py`)

For complex automation with full `async/await` control via `Command` in `core/command.py`.

Run interactively with `start.py`:
```bash
python start.py
```
Then enter your credentials and module path (e.g., `bot.nulgath.larvae`).

Example async routine:
```python
from core.bot import Bot
from core.command import Command

bot = Bot(isScriptable=True)
cmd = Command(bot)

async def main(cmd: Command):
    await cmd.join_map("escherion")
    await cmd.jump_cell("Boss", "Left")

    skills = [0, 1, 2, 0, 3, 4]
    skill_index = 0
    while cmd.is_player_alive():
        await cmd.use_skill(skills[skill_index], "Staff of Inversion,Escherion")
        skill_index = (skill_index + 1) % len(skills)
        await cmd.sleep(100)
```

## Project Structure

- `app/`: Desktop hub packagers (`build_hub_app.py`, `build_hub_app_win.py`, `build_slavery_app.py`) and `web_dashboard/` UI
- `bot/`: Scriptable async bots (including `ultra/`, `archmage/`, `dragon_of_time/`, `nulgath/`, `slavery/`, `templeshrine/`)
- `bot_cmds/`: Sequential command-list bots
- `commands/`: Built-in and Grimoire-compatible commands, plus `commands/statements/`
- `core/`: Core bot engine (`bot.py`, `command.py`, `player.py`, `utils.py`)
- `gbot/`: Grimlite-Li `.gbot` parser and bot builder (`loader.py`)
- `handlers/`: Server packet handlers
- `model/`: Game data models (items, monsters, quests, auras, skills, enhancements)
- `templates/`: Reusable combat and farming templates (`hunt.py`, `attack.py`, `general.py`)
- `tests/`: Unit tests
- `run_gbot.py`: CLI entrypoint for `.gbot` files
- `start.py`: Interactive CLI entrypoint for `bot/` modules

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Documentation

For detailed API documentation and method references for `Command`:

- **Documentation Website**: [https://froztt13.github.io/aqw-python/](https://froztt13.github.io/aqw-python/)
