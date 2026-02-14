import discord
import asyncio
import random

async def random_typing_task(bot):
    await bot.wait_until_ready()

    while True:
        try:
            channels = [
                ch for ch in bot.get_all_channels()
                if isinstance(ch, discord.TextChannel)
                and ch.permissions_for(ch.guild.me).send_messages
                and ch.permissions_for(ch.guild.me).read_messages
            ]

            if not channels:
                print("Нет доступных каналов для typing()")
                await asyncio.sleep(60)
                continue

            channel = random.choice(channels)

            try:
                async with channel.typing():
                    await asyncio.sleep(random.randint(15, 60)) # 15-60 сек пишет
            except Exception as e:
                print(f"Ошибка typing() в канале {channel.name}: {e}")

        except Exception as e:
            print("Ошибка в typing-задаче:", e)

        await asyncio.sleep(random.randint(60, 15 * 60))           # 1-15 мин ждёт