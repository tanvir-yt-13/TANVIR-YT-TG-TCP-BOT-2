#!/usr/bin/env python3
"""Website worker adapter for this project's monolithic main.py."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOT_FILE = os.environ.get("BOT_FILE", os.path.join(HERE, "bot.txt"))
DATA_DIR = os.environ.get("BOT_DATA_DIR", HERE)
BOT_SLOT = os.environ.get("BOT_SLOT", "bot")
CONFIG_FILE = os.path.join(DATA_DIR, f"uid-pass-svr-{BOT_SLOT}.json")


def read_bot_file(path):
    data = {}
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                data[key.strip().lower()] = value.strip()
    return data


def main():
    cfg = read_bot_file(BOT_FILE)
    uid = cfg.get("uid", "").strip()
    password = cfg.get("password", "").strip()
    region = cfg.get("region", "BD").strip().upper()
    admin_uid = cfg.get("admin_uid", "3448218502").strip()
    if not admin_uid.isdigit() or set(admin_uid) == {"0"}:
        print("Missing or invalid Admin UID. Save a valid Admin UID in the website panel.", flush=True)
        raise SystemExit(2)
    if not uid.isdigit() or not password:
        print("Missing or invalid UID/password. Save valid credentials in the website panel.", flush=True)
        raise SystemExit(2)
    tmp = CONFIG_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"uid": uid, "pass": password, "region": region}, f, indent=2)
    os.replace(tmp, CONFIG_FILE)
    os.environ["BOT_CREDENTIALS_FILE"] = CONFIG_FILE
    os.environ["BOT_ADMIN_UID"] = admin_uid
    os.environ["BOT_ADMINS_FILE"] = os.path.join(DATA_DIR, f"admins-{BOT_SLOT}.json")
    os.environ["BOT_ADMIN_NAMES_FILE"] = os.path.join(DATA_DIR, f"admin_names-{BOT_SLOT}.json")
    os.environ["BOT_SPAM_TARGETS_FILE"] = os.path.join(DATA_DIR, f"spam_targets-{BOT_SLOT}.json")
    print("Starting the current TCP project from main.py...", flush=True)
    os.chdir(HERE)
    os.execv(sys.executable, [sys.executable, "-u", os.path.join(HERE, "main.py")])


if __name__ == "__main__":
    main()
