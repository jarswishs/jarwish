import asyncio
import discord
import random

async def random_presence_task(bot):
    await bot.wait_until_ready()

    statuses = [
        discord.Status.online,
        discord.Status.idle,
        discord.Status.dnd,
        discord.Status.invisible
    ]

    while not bot.is_closed():
        new_status = random.choice(statuses)

        await bot.change_presence(status=new_status)

        delay = random.randint(15 * 60, 90 * 60)                     # каждые 15–90 минут меняет статус
        await asyncio.sleep(delay)