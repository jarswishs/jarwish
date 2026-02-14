# фоновые задачи
from modules.debt.sync import weekly_update
from modules.randomizer.presence import random_presence_task
from modules.randomizer.typing import random_typing_task

def start_background_tasks(bot):
    bot.loop.create_task(check_timers(bot))
    bot.loop.create_task(weekly_update(bot))
    bot.loop.create_task(random_typing_task(bot))
    bot.loop.create_task(random_presence_task(bot))