import time
import asyncio
import datetime
from config.settings import IDS
from core.state import history, punished_until, command_history

from config.settings import (
    SPAM_WINDOW,
    URL_REGEX,
    TIMEOUT_HOURS,
)

print(IDS["restrict_role"])
print(IDS["channel"])

def is_link(text):
    return bool(URL_REGEX.search(text))

def normalize_message(msg):
    if msg.attachments:
        return ("file", tuple(a.filename for a in msg.attachments))

    content = msg.content.strip()

    if content == "":
        return ("empty", "")

    if is_link(content):
        return ("link", content)

    if all(ord(c) > 1000 for c in content):
        return ("emoji", content)

    return ("text", content)

def count_similar(user_id, msg_type, msg_value):
    now = time.time()
    if user_id not in history:
        return 0

    return sum(
        1 for h in history[user_id]
        if h["type"] == msg_type
        and h["value"] == msg_value
        and now - h["timestamp"] <= SPAM_WINDOW
    )

async def send_warning(member, channel, reason):
    if member.bot:
        await channel.send(f"{member.mention}, осторожно, брат: {reason}")
    else:
        await channel.send(f"{member.mention}, успокойся животное: {reason}")

async def apply_role(member, channel):
    role = member.guild.get_role(IDS["restrict_role"])
    await member.add_roles(role)

    if member.bot:
        await channel.send(f"{member.mention} получил роль @Сорняк на 5 минут, остынь брат.")
    else:
        await channel.send(f"{member.mention} заслужил роль @Сорняк на 5 минут, приятного фотосинтеза")

    punished_until[member.id] = time.time() + 300

    await asyncio.sleep(300)
    await member.remove_roles(role)

async def remove_bot_timeout(member):
    await asyncio.sleep(60)                         # 1 минута
    try:
        await member.timeout(None)
    except:
        pass

async def apply_timeout(member, channel):
    await member.timeout(datetime.timedelta(hours=TIMEOUT_HOURS))

    if member.bot:
        asyncio.create_task(remove_bot_timeout(member))
        await channel.send(f"{member.mention}, тайм-аут на {TIMEOUT_HOURS} часов, брат."
                           f"\nКомментарий от бота: 'Cherchez la kozhanyy ublyudok'")
    else:
        await channel.send(f"{member.mention} тайм-аут на {TIMEOUT_HOURS} часов."
                           f"\nКомментарий от бота: 'Cherchez la femme'")

async def handle_antispam(message):
    member = message.author
    user_id = member.id
    channel = message.guild.get_channel(IDS["warning_channel"])

    msg_type, msg_value = normalize_message(message)

    now = time.time()           # чистка буфера
    history.setdefault(user_id, [])
    history[user_id] = [h for h in history[user_id] if now - h["timestamp"] <= SPAM_WINDOW]

    history[user_id].append({   # схрон сообщений
        "type": msg_type,
        "value": msg_value,
        "timestamp": now,
        "message": message
    })

    count = count_similar(user_id, msg_type, msg_value)

    # ЕСЛИ ПОЛЬЗОВАТЕЛЬ УЖЕ ПОЛУЧИЛ РОЛЬ → СЛЕДУЮЩЕЕ НАРУШЕНИЕ = ТАЙМ-АУТ
    if user_id in punished_until and now < punished_until[user_id]:
        await apply_timeout(member, channel)
        return

# ------------------------- параметры: сообщений ---------------------------------------

    if msg_type in ("file", "text"):
        if count == 3:
            await send_warning(member, channel, "повторяющийся действия: сообщения")
        elif count == 5:
            for h in history[user_id]:
                if h["type"] == msg_type and h["value"] == msg_value:
                    try:
                        await h["message"].delete()
                    except:
                        pass
            await apply_role(member, channel)
        return

# ------------------------- параметры: сыллок ---------------------------------------

    if msg_type == "link":
        if count == 2:
            try:
                await message.delete()
            except:
                pass
            await send_warning(member, channel, "повторяющийся действия: сыллки")
        elif count == 3:
            for h in history[user_id]:
                if h["type"] == "link" and h["value"] == msg_value:
                    try:
                        await h["message"].delete()
                    except:
                        pass
            await apply_role(member, channel)
        return

# ------------------------- параметры: команд ---------------------------------------

    if msg_type == "command":
        command_history.setdefault(user_id, [])
        command_history[user_id] = [t for t in command_history[user_id] if now - t <= SPAM_WINDOW]
        command_history[user_id].append(now)

        c = len(command_history[user_id])

        if c == 3:
            await send_warning(member, channel, "повторяющийся действия: команды")
        elif c == 5:
            # удалить все 5 команд
            for h in history[user_id]:
                if h["type"] == "command":
                    try:
                        await h["message"].delete()
                    except:
                        pass
            await apply_role(member, channel)
        elif c == 10:
            await apply_timeout(member, channel)

        return