async def handle_reactions(message):
    if message.author.bot:
        return
    await message.add_reaction("💊")