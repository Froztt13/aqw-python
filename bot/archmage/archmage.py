from core.command import Command
from bot.archmage import core_archmage

async def main(cmd: Command):
    # Main complete Archmage progression
    print("Starting Archmage progression...")
    await core_archmage.thaumaturgy(cmd, 1)
    await core_archmage.book_of_magus(cmd, 1)
    await core_archmage.book_of_fire(cmd, 1)
    await core_archmage.book_of_ice(cmd, 1)
    await core_archmage.book_of_aether(cmd, 1)
    await core_archmage.book_of_arcana(cmd, 1)
