import asyncio
import datetime

from config.settings import (
    JSON_FILE,
    FRED_URL,
    FRED_API_KEY,
    CHECK_INTERVAL_DAY,
)

def load_points():
    try:
        with open(JSON_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("JSON должен быть словарём")
            return data
    except:
        return {"total": [], "external": []}

def save_points(data):
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# ---------------------- запрос и ошибки FRED ----------------------

async def get_last_fred_points(series_id: str, n: int):
    url = FRED_URL.format(sid=series_id, key=FRED_API_KEY)

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as r:
                if r.status != 200:
                    print("HTTP ошибка FRED:", r.status)
                    return None

                data = await r.json()
                obs = data.get("observations")
                if not obs:
                    print("Ошибка FRED: пустой список")
                    return None

                result = []
                for item in obs[-n:]:
                    raw_value = item.get("value")
                    if raw_value in ("", None, ".", "NaN"):
                        continue

                    try:
                        value = float(raw_value)
                    except ValueError:
                        continue

                    result.append({
                        "date": item.get("date"),
                        "value": max(0.0, value)
                    })

                return result

    except Exception as e:
        print("Ошибка запроса FRED:", e)
        return None

#----------------------- счёт дважды ------------------------

async def sync_series(series_id: str, key: str):
    fred_points = await get_last_fred_points(series_id, 4)
    if not fred_points:
        print(f"FRED не вернул точки для {key}")
        return

    data = load_points()
    local = data.get(key, [])

    local_dates = {p["date"] for p in local}
    new_points = [p for p in fred_points if p["date"] not in local_dates]

    if not new_points:
        print(f"Новых точек нет для {key}")
        return

    updated = sorted(local + new_points, key=lambda x: x["date"])
    data[key] = updated
    save_points(data)

    print(f"Добавлено {len(new_points)} точек для {key}")

# ---------------------- обновление точек ----------------------

async def weekly_update():
    await bot.wait_until_ready()

    while True:
        await sync_series(FRED_TOTAL, "total")         # общий долг
        await sync_series(FRED_EXTERNAL, "external")   # внешний долг
        await sync_series(FRED_COAL, "coal")           # уголь
        await asyncio.sleep(CHECK_INTERVAL_DAY)             # перепроверка при ошибке

# ---------------------- расчёт общего долга ----------------------

def current_debt() -> Optional[int]:
    points = load_points().get("total", [])

    if not points:
        return None

    points = sorted(points, key=lambda p: p["date"])  # Сортировка по дате

    if len(points) == 1:                              # Если одна точка, возвращаем значение
        value: float = float(points[-1]["value"])
        return int(value * 1_000_000_000)

    rates: List[float] = []                           # Считаем скорости роста между точками

    for i in range(len(points) - 1):
        d0 = datetime.datetime.fromisoformat(points[i]["date"])
        d1 = datetime.datetime.fromisoformat(points[i + 1]["date"])

        sec: float = (d1 - d0).total_seconds()
        if sec <= 0:
            continue

        v0: float = float(points[i]["value"])
        v1: float = float(points[i + 1]["value"])

        dv: float = v1 - v0
        rates.append(dv / sec)

    if not rates:
        last_val: float = float(points[-1]["value"])
        return int(last_val * 1_000_000_000)

    avg_rate: float = sum(rates) / len(rates)

    last_date = datetime.datetime.fromisoformat(points[-1]["date"])
    sec_since: float = (datetime.datetime.now() - last_date).total_seconds()

    last_val: float = float(points[-1]["value"])
    current_val: float = last_val + avg_rate * max(0.0, sec_since)

    return int(max(0.0, current_val) * 1_000_000_000)

# ---------------------- часть внешнего долга сша ----------------------

def breakdown(key: str):
    points = load_points().get(key, [])
    points = sorted(points, key=lambda p: p["date"])

    if len(points) < 2:
        return None

    last = points[-1]
    prev = points[-2]

    if prev["value"] == 0:
        return None

    abs_growth = last["value"] - prev["value"]
    percent_growth = (abs_growth / prev["value"]) * 100

    return {
        "last_date": last["date"],
        "prev_date": prev["date"],
        "last_value": last["value"],
        "prev_value": prev["value"],
        "abs_growth": round(abs_growth, 2),
        "percent_growth": round(percent_growth, 2)
    }

def series_breakdown():
    return breakdown("external")

def coal_breakdown():
    return breakdown("coal")