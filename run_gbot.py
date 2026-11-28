import argparse
import asyncio
import getpass
from gbot import create_bot_from_gbot, parse_gbot


def main():
    parser = argparse.ArgumentParser(description="Run a Grimlite-Li .gbot file on aqw-python")
    parser.add_argument("gbot_path", help="Path to the .gbot file")
    parser.add_argument("-u", "--username", help="AQW username")
    parser.add_argument("-p", "--password", help="AQW password")
    parser.add_argument("-s", "--server", help="Server name (overrides .gbot Server)")
    parser.add_argument("-r", "--room", type=int, default=None, help="Private room number")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    parser.add_argument("--inspect", action="store_true", help="Print parsed .gbot summary and exit")
    args = parser.parse_args()

    cfg = parse_gbot(args.gbot_path)
    if args.inspect:
        print(f"File: {args.gbot_path}")
        print(f"Author: {cfg.author or '-'}")
        print(f"Server: {cfg.server_name or '-'}")
        print(f"BotDelay: {cfg.bot_delay}ms | Drops: {len(cfg.drops)} | Quests: {len(cfg.quests)} | Skills: {len(cfg.skills)}")
        print(f"Commands ({len(cfg.commands)}):")
        for idx, c in enumerate(cfg.commands):
            print(f"  [{idx}] {c.to_string()}")
        return

    username = args.username or input("Username: ")
    password = args.password or getpass.getpass("Password: ")
    server = args.server or cfg.server_name or input("Server: ")

    bot = create_bot_from_gbot(
        args.gbot_path,
        username=username,
        password=password,
        server=server,
        room_number=args.room,
        showDebug=args.debug,
    )
    try:
        asyncio.run(bot.start_bot())
    except KeyboardInterrupt:
        print("\nBot stopped by user.")


if __name__ == "__main__":
    main()
