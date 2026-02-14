import os
import re
from dotenv import load_dotenv

load_dotenv()

# Discord / bot config / antispam
IDS = {
    "channel": 1425194715254489118,
    "guild": 921645945333104720,
    "restrict_role": 939995536944152637,
    "warning_channel": 940942661265805433,
    "owner": 794001173334065162
}
# точки расчёта прогноза фреда
POINTS = 4
UPDATE_INTERVAL = 0.8
CHECK_INTERVAL_DAY = 24*3600
CHECK_INTERVAL_WEEK = 7*24*3600

# спам оккон 5 минут и тайм-аут
SPAM_WINDOW = 300
TIMEOUT_HOURS = 666

# создание ветки по запросу
TRIGGER_START = "Машина, исполни волю"
TRIGGER_END = "отбой"

# FRED / external data
TOKEN = os.getenv("DISCORD_TOKEN")
FRED_API_KEY = os.getenv("FRED_API_KEY")
JSON_FILE = "../data/debt_data.json"
FRED_EXTERNAL = "FDHBFRBN"
FRED_TOTAL = "GFDEBTN"

# анти-спам
ignored_bot_prefixes = [
    "[АНТИСПАМ]",
    "[ПРЕДУПРЕЖДЕНИЕ]",
    "[СИСТЕМА]"
]

# анти-спам - повторяющмйся сыллки
URL_REGEX = re.compile(
    r"(https?://|www\.|ftp://|discord\.gg/|t\.me/|[a-zA-Z0-9-]+\.[a-zA-Z]{2,})"
)

# FRED / series_id
FRED_URL = (
    "https://api.stlouisfed.org/fred/series/observations"
    "?series_id={sid}&api_key={key}&file_type=json"
)