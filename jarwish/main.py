import discord
from discord.ext import commands

from config.settings import TOKEN
from modules.antispam.handler import handle_antispam
from modules.debt.commands import setup_debt_commands
from modules.reactions.handler import handle_reactions
from modules.randomizer.presence import random_presence_task
from modules.sessions.handler import register_session_events
from core.tasks import start_background_tasks

intents = discord.Intents.all()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

setup_debt_commands(bot)
register_session_events(bot)


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    await handle_antispam(message)
    await handle_reactions(message)
    await bot.process_commands(message)

@bot.event
async def on_ready():
    print(f"Бот запущен как {bot.user}")
    start_background_tasks(bot)

bot.run(TOKEN)