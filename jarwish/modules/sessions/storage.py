import json
import os
from config.settings import SESSIONS_FILE

active_sessions = {}

def load_sessions():
    global active_sessions
    if os.path.exists(SESSIONS_FILE):
        with open(SESSIONS_FILE, "r", encoding="utf-8") as f:
            active_sessions = json.load(f)
    else:
        active_sessions = {}

def save_sessions():
    with open(SESSIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(active_sessions, f, indent=4)