import time
import discord
import asyncio

from core.state import series_breakdown, active_counters

from config.settings import (
    UPDATE_INTERVAL,
)

# ---------------------- команды: внешний долг ----------------------
def setup_debt_commands(bot):
    @bot.tree.command(name="usa_external", description="Часть внешнего долга США")
    async def usa_details(interaction):
        bd = series_breakdown()

        if bd is None:
            await interaction.response.send_message(
                "Недостаточно данных",
                ephemeral=True
            )
            return

        text = (
            "**Внешний долг США (иностранные держатели облигаций):**\n\n"
            f"Предыдущая дата: {bd['prev_date']}\n"
            f"Последняя дата: {bd['last_date']}\n"
            f"Объём: {bd['last_value']} млрд\n"
            f"Рост: {bd['abs_growth']} млрд\n"
            f"Процент: {bd['percent_growth']}%\n"
        )

        await interaction.response.send_message(text)

    # ---------------------- команды: общий долг ----------------------

    @bot.tree.command(name="usa", description="Общий госдолг США")
    async def debt_command(interaction: discord.Interaction):
        if len(active_counters) >= 2:
            await interaction.response.send_message(
                "Запущено 2 счётчика, затерпите немного.",
                ephemeral=True
            )
            return

        current_value = current_debt()
        if current_value is None:
            await interaction.response.send_message(
                "Недостаточно данных",
                ephemeral=True
            )
            return

        await interaction.response.send_message(
            f"Общий долг США: ${current_value:,}",
            ephemeral=False
        )

        sent_msg = await interaction.original_response()

        async def update_counter(msg: discord.Message):
            active_counters[msg.id] = True
            start = time.time()

            try:
                while True:
                    if time.time() - start > 13:
                        return

                    val = current_debt()
                    if val is None:
                        return

                    await msg.edit(content=f"Обратный счёт до краха США: ${val:,}")
                    await asyncio.sleep(UPDATE_INTERVAL)

            except Exception as e:
                print("Ошибка update_counter:", e)

            finally:
                active_counters.pop(msg.id, None)

        task = asyncio.create_task(update_counter(sent_msg))
        active_counters[sent_msg.id] = task

    # ============================================================ - уголь сша ↓ -------- долги сша ↑

    # ---------------------- команды: уголь ----------------------

    @bot.tree.command(name="usa_coal", description="Производство угля в США")
    async def coal_cmd(interaction):
        bd = breakdown("coal")

        if bd is None:
            await interaction.response.send_message("Недостаточно данных", ephemeral=True)
            return

        text = (
            "**Производство угля в США:**\n\n"
            f"Предыдущая дата: {bd['prev_date']}\n"
            f"Последняя дата: {bd['last_date']}\n"
            f"Объём: {bd['last_value']} тыс. тонн (shorts)\n"
            f"Рост: {bd['abs_growth']} тыс. тонн (shorts)\n"
            f"Процент: {bd['percent_growth']}%\n"
        )

        await interaction.response.send_message(text)