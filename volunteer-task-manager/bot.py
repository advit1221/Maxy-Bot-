"""
Volunteer Task Manager Discord Bot

Entrypoint that configures the bot, loads cogs, and starts the client.
Uses environment variable BOT_TOKEN from .env file (python-dotenv).
"""

from __future__ import annotations

import asyncio
import logging
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv


def create_bot() -> commands.Bot:
    """Create and configure a discord.py Bot with basic intents.

    Slash commands (app_commands) are used; we enable members intent only if
    needed. For this bot, default intents are sufficient.
    """
    intents = discord.Intents.default()
    bot = commands.Bot(command_prefix="!", intents=intents)
    return bot


async def load_cogs(bot: commands.Bot) -> None:
    """Load the task management cog."""
    await bot.load_extension("cogs.task_cog")


async def main() -> None:
    # Load environment variables from .env
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN is not set in environment/.env")

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    bot = create_bot()

    @bot.event
    async def on_ready():
        logging.getLogger("bot").info("Logged in as %s (ID: %s)", bot.user, bot.user.id)
        # Sync slash commands globally. Consider guild-specific sync for faster updates.
        try:
            synced = await bot.tree.sync()
            logging.getLogger("bot").info("Synced %d commands", len(synced))
        except Exception as exc:  # noqa: BLE001
            logging.getLogger("bot").exception("Failed to sync commands: %s", exc)

    await load_cogs(bot)
    await bot.start(token)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass

