import datetime
import discord
from discord.ext import tasks
from config.settings import IDS

print(IDS["owner"])
print(IDS["guild"])

from modules.sessions.storage import active_sessions, save_sessions

@tasks.loop(seconds=30)
async def check_timers():
    now = datetime.datetime.now(datetime.timezone.utc)

    for guild_id in list(active_sessions.keys()):
        session = active_sessions[guild_id]

        if session.get("second_sent"):
            continue

        send_time = datetime.datetime.fromisoformat(session["send_second_at"])

        if now >= send_time:
            guild = bot.get_guild(int(IDS["guild"]))
            if not guild:
                continue

            thread = guild.get_thread(session["thread_id"])
            if not thread:
                continue

            await thread.send(file=discord.File("image2.png"))

            session["second_sent"] = True
            save_sessions()


async def handle_start(message):
    guild = message.guild
    guild_id = str(guild.id)

    # Получаем предыдущее сообщение
    previous_message = None
    async for msg in message.channel.history(limit=2):
        if msg.id != message.id:
            previous_message = msg
            break

    if not previous_message:
        return

    await message.delete()

    today = datetime.datetime.now().strftime("%d.%m.%Y")

    thread = await previous_message.create_thread(
        name=today,
        auto_archive_duration=1440
    )

    image_msg = await thread.send(file=discord.File("image1.png"))

    send_time = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=30)

    active_sessions[guild_id] = {
        "thread_id": thread.id,
        "image_msg_id": image_msg.id,
        "voice_channel_id": message.author.voice.channel.id,
        "send_second_at": send_time.isoformat(),
        "second_sent": False
    }

    save_sessions()

# -----------------------
# Завершение
# ------------------------

async def handle_end(message):
    guild = message.guild
    guild_id = str(guild.id)

    if guild_id not in active_sessions:
        return

    session = active_sessions[guild_id]

    if message.channel.id != session["thread_id"]:
        return

    await message.delete()

    voice_channel = guild.get_channel(session["voice_channel_id"])

    kicked_members = []

    for member in voice_channel.members:
        if member.id != IDS["owner"]:
            kicked_members.append(member.display_name)
            await member.move_to(None)

    thread = message.channel

    if kicked_members:
        await thread.send("Выгнаны:\n" + "\n".join(kicked_members))
    else:
        await thread.send("Никого не выгнали.")

    image_msg = await thread.fetch_message(session["image_msg_id"])
    await image_msg.reply("Сессия завершена.")

    del active_sessions[guild_id]
    save_sessions()