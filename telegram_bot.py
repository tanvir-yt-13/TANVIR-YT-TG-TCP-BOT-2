#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TANBIR YT — Telegram front-end for the TCP bot project.

Run:  python telegram_bot.py

Environment variables (all optional; the token is already set below)
  BOT_TOKEN        Telegram bot token (overrides the one in this file)
  ADMIN_IDS        comma separated Telegram IDs (default 7198873848)
  DATA_DIR         where json/txt data is kept (default: project folder)
  BOT_NAME         name shown as "Bot Name" in the welcome message
  OWNER_USERNAME   default TANBIR_OWNER
  DEFAULT_REGION   default BD
  MAX_TOTAL_BOTS   cap for NON-admin bots running at once (default 30)
"""
import asyncio
import csv
import hashlib
import hmac
import html
import io
import json
import logging
import os
import re
import signal
import secrets
import subprocess
import sys
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs
from pathlib import Path

from telegram import (InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton,
                      ReplyKeyboardMarkup, Update)
from telegram.constants import ParseMode
from telegram.error import BadRequest, Forbidden, RetryAfter, TelegramError
from telegram.ext import (Application, ApplicationHandlerStop, CallbackQueryHandler, CommandHandler,
                          ContextTypes, Defaults, MessageHandler, TypeHandler, filters)

HERE = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("DATA_DIR") or HERE)
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR = DATA_DIR / "tg_logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_PATH = HERE / "media" / "online.mp4"      # sent together with the BOT ONLINE message

TOKEN = os.environ.get("BOT_TOKEN", "").strip() or "9147904188:AAEjJUjGNf92IN_GmhKv19Vux0m0QgNAUSU"
ENV_ADMINS = {int(x) for x in re.findall(r"\d+", os.environ.get("ADMIN_IDS", "7198873848"))}
BOT_NAME = os.environ.get("BOT_NAME", "TANBIR YT TCP BOT")
OWNER_USERNAME = os.environ.get("OWNER_USERNAME", "TANBIR_OWNER").lstrip("@")
OWNER_URL = f"https://t.me/{OWNER_USERNAME}"
SUPPORT_URL = "https://t.me/TANBIR_YT1"
DEFAULT_REGION = os.environ.get("DEFAULT_REGION", "BD").upper()
MAX_TOTAL_BOTS = int(os.environ.get("MAX_TOTAL_BOTS", "0"))        # 0 = no limit
START_CHECK = os.environ.get("START_CHECK", "on").lower()      # "off" = old behaviour: no login verification
RESTART_EVERY = 2 * 60 * 60          # all bots auto-restart every 2 hours
MEMBER_CACHE_TTL = 3                 # membership is re-checked on (almost) every command, so leaving a channel is noticed

# ── anti-spam (admins are exempt) ──
FLOOD_LIMIT = 20                     # more than 20 messages/clicks ...
FLOOD_WINDOW = 60                    # ... inside 60 seconds  -> mute
FLOOD_MUTE = 30 * 60                 # 30 minutes
REPEAT_LIMIT = 5                     # the SAME message/command/button 5 times ...
REPEAT_WINDOW = 15                   # ... inside 15 seconds  -> mute
REPEAT_MUTE = 60 * 60                # 1 hour

# Channels used the first time the bot runs. After that they are managed from Admin Panel > CHANNELS.
# The bot must be an ADMIN of every channel, otherwise Telegram will not let it read the members.
DEFAULT_CHANNELS = [
    ("https://t.me/TANBIR_YT1", "@TANBIR_YT1"),
    ("https://t.me/TANBIR_YT2", "@TANBIR_YT2"),
    ("https://t.me/Tanvir_Yt5", "@Tanvir_Yt5"),
    ("https://t.me/TANBIR_YT3", "@TANBIR_YT3"),
]

REGIONS = ["BD", "IND", "ID", "SG", "ME", "BR", "US", "SAC", "NA", "TH", "VN", "PK"]
LINE = "▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬"
BORDER = "◈━━━━━━━━━━━━━━━━◈"       # premium frame drawn above and below every bot message

logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("tgbot")

# ───────────────────────────── emoji system (editable from Admin Panel) ─────────────────────────────
# Keys without "b_" are used inside message text. Keys with "b_" are shown on buttons.
EMOJI_DEFAULT = {
    # message emojis
    "ok": "✅", "party": "🎉", "user": "👤", "id": "🆔", "link": "🔗", "spark": "✨",
    "vip": "👑", "gem": "💎", "fire": "🔥", "heart": "💖", "apple": "🍎", "bot": "🤖",
    "load": "⏳", "warn": "⚠️", "stop": "🛑", "ban": "🚫", "tag": "🏷", "restart": "♻️",
    "cancel": "❌", "edit": "📝", "stats": "📊", "guild": "🏰", "region": "🌍", "online": "🟢",
    "lock": "🔒", "mute": "🔇", "timer": "⏱", "rocket": "🚀", "chan": "📡", "power": "⚡", "bc": "📣", "clock": "🕒", "settings": "⚙️",
    # button emojis (keyboard buttons)
    "b_join": "", "b_verify": "",
    "b_tcp": "🤖", "b_add": "➕", "b_guild": "🏰", "b_contact": "☎️", "b_support": "📢", "b_admin": "👑",
    "b_stop": "🛑", "b_cancel": "❌", "b_newbot": "➕", "b_owner": "👑",
    "b_welcome": "📝", "b_preview": "👁", "b_ban": "🚫", "b_unban": "✅",
    "b_addadmin": "➕", "b_rmadmin": "➖", "b_bots": "🤖", "b_stats": "📊",
    "b_emoji": "🎨", "b_reset": "↩️", "b_channels": "📡", "b_chadd": "➕", "b_chdel": "🗑",
    "b_power": "⚡", "b_back": "⬅️", "b_broadcast": "📣", "b_wvideo": "🎬", "b_error": "🐞", "b_muted": "🔇", "b_unmute": "🔊", "b_panel": "🖥", "b_panelpw": "🔑", "b_fails": "📋", "b_backup": "💾", "b_restore": "📥", "b_botusers": "👥", "b_on": "▶️", "b_off": "⏹", "b_settings": "⚙️",
}


def _cfg(name):
    return store.d.get("emoji", {}).get(name, {}) if "store" in globals() else {}


def _fb(name):
    cfg = _cfg(name)
    return cfg["fb"] if "fb" in cfg else EMOJI_DEFAULT.get(name, "")


def E(name):
    """Emoji for message text. Premium (custom) emoji when the admin has set one."""
    fb = html.escape(_fb(name))
    cid = str(_cfg(name).get("id", "")).strip()
    if cid.isdigit() and fb:
        return f'<tg-emoji emoji-id="{cid}">{fb}</tg-emoji>'
    return fb


def emoji_template():
    lines = []
    for k in EMOJI_DEFAULT:
        e = E(k)
        lines.append(f"{k} {e}" if e else k)
    return "\n".join(lines)


def apply_emoji_edit(msg):
    """Reads an edited emoji_template() message and saves every emoji (premium ids included)."""
    text = msg.text or ""
    raw = text.encode("utf-16-le")
    ents = [e for e in (msg.entities or []) if e.type == "custom_emoji"]
    cfg = store.d.setdefault("emoji", {})
    changed, cur = 0, 0
    for line in text.split("\n"):
        n = len(line.encode("utf-16-le")) // 2
        m = re.match(r"\s*([a-z_]+)\s*(.*)$", line)
        if m and m.group(1) in EMOJI_DEFAULT:
            key, rest = m.group(1), m.group(2).strip()
            ent = next((e for e in ents if cur <= e.offset < cur + n), None)
            if ent:
                fb = raw[ent.offset * 2:(ent.offset + ent.length) * 2].decode("utf-16-le")
                cfg[key] = {"id": str(ent.custom_emoji_id), "fb": fb}
                changed += 1
            elif rest:
                cfg[key] = {"id": "", "fb": rest}
                changed += 1
        cur += n + 1
    store.save()
    save_emoji()
    return changed


def strip_custom_emoji(text):
    return re.sub(r"<tg-emoji[^>]*>(.*?)</tg-emoji>", r"\1", text, flags=re.S)


# ───────────────────────────── bold text + safe send helpers ─────────────────────────────
_SKIP = re.compile(r"(<pre>.*?</pre>|<code>.*?</code>|<tg-emoji[^>]*>.*?</tg-emoji>)", re.S)


def wrap_bold(text):
    """Telegram has no font-size option for bots, so every system message is sent in bold."""
    out = []
    for part in _SKIP.split(text):
        if _SKIP.fullmatch(part) or not part.strip():
            out.append(part)
        else:
            out.append(f"<b>{part}</b>")
    return "".join(out)


def strip_icons(markup):
    """Same keyboard without custom-emoji icons (fallback if Telegram refuses them)."""
    if isinstance(markup, InlineKeyboardMarkup):
        return InlineKeyboardMarkup([[InlineKeyboardButton(b.text, url=b.url, callback_data=b.callback_data)
                                      for b in row] for row in markup.inline_keyboard])
    if isinstance(markup, ReplyKeyboardMarkup):
        return ReplyKeyboardMarkup([[KeyboardButton(b.text) for b in row] for row in markup.keyboard],
                                   resize_keyboard=True)
    return markup


def _attempts(text, markup, bold):
    t = wrap_bold(f"{BORDER}\n{text}\n{BORDER}") if bold else text
    plain = strip_custom_emoji(t)
    out = [(t, markup), (plain, markup), (plain, strip_icons(markup) if markup else None)]
    if markup:
        out.append((plain, None))                 # last resort: text only, never lose the reply
    return tuple(out)


async def tsend(bot, chat_id, text, markup=None, bold=True):
    if isinstance(chat_id, int) and chat_id < 0:      # never write in groups / channels
        return None
    last = None
    for tx, mk in _attempts(text, markup, bold):
        for _flood in range(3):
            try:
                return await bot.send_message(chat_id, tx, reply_markup=mk)
            except RetryAfter as e:
                await asyncio.sleep(float(getattr(e, "retry_after", 1)) + 0.5)
            except Forbidden:
                raise
            except TelegramError as e:
                log.warning("send_message attempt failed: %s: %s", type(e).__name__, e)
                last = e
                break
    if last:
        raise last


async def tedit(msg, text, markup=None, bold=True):
    if msg is None or (isinstance(getattr(msg, "chat_id", 0), int) and msg.chat_id < 0):
        return msg
    last = None
    for tx, mk in _attempts(text, markup, bold):
        for _flood in range(3):
            try:
                return await msg.edit_text(tx, reply_markup=mk)
            except RetryAfter as e:
                await asyncio.sleep(float(getattr(e, "retry_after", 1)) + 0.5)
            except Forbidden:
                raise
            except TelegramError as e:
                if "not modified" in str(e).lower():
                    return msg
                log.warning("edit_text attempt failed: %s: %s", type(e).__name__, e)
                last = e
                break
    if last:
        raise last


async def tdelete(msg):
    try:
        if msg is not None:
            await msg.delete()
    except TelegramError:
        pass


def _video_sig(path=None):
    try:
        st = (path or VIDEO_PATH).stat()
        return f"{st.st_size}-{int(st.st_mtime)}"
    except OSError:
        return None


async def tvideo(bot, chat_id, caption, markup=None, bold=True, file_id=None, kind="video"):
    """Sends a video (or GIF) with an optional caption.
    file_id=None -> the bundled media/online.mp4 (uploaded once, then the cached Telegram file_id is used).
    Returns the sent message, or None when the video is missing / cannot be sent."""
    if isinstance(chat_id, int) and chat_id < 0:
        return None
    src, upload, sig = file_id, None, None
    if not src:
        if not VIDEO_PATH.exists():
            return None
        upload, sig = VIDEO_PATH, _video_sig()
        cached = store.d.get("video") or {}
        src = cached.get("id") if cached.get("sig") == sig else None
        kind = "video"
    attempts = _attempts(caption, markup, bold) if caption else ((None, markup), (None, strip_icons(markup) if markup else None))
    for tx, mk in attempts:
        for _flood in range(3):
            try:
                if src and kind == "animation":
                    m = await bot.send_animation(chat_id, src, caption=tx, reply_markup=mk)
                elif src:
                    m = await bot.send_video(chat_id, src, caption=tx, reply_markup=mk, supports_streaming=True)
                else:
                    with open(upload, "rb") as fh:
                        m = await bot.send_video(chat_id, fh, caption=tx, reply_markup=mk,
                                                 supports_streaming=True, width=1024, height=576, duration=15,
                                                 read_timeout=120, write_timeout=120, connect_timeout=30)
                if upload is not None:
                    try:
                        store.d["video"] = {"sig": sig, "id": m.video.file_id}
                        store.save()
                    except Exception:
                        pass
                return m
            except RetryAfter as e:
                await asyncio.sleep(float(getattr(e, "retry_after", 1)) + 0.5)
            except BadRequest:
                if src and upload is not None:      # stale cached file_id -> upload the file again
                    src = None
                    continue
                break
            except TelegramError:
                log.exception("video send failed")
                return None
    return None


SPINNER = ["◜", "◠", "◝", "◞", "◡", "◟"]
LOAD_STAGES = [(20, "Initializing"), (45, "Connecting to server"), (75, "Verifying details"), (101, "Almost done")]


def _loading_pct(elapsed, min_seconds):
    """Smooth fake progress: reaches ~90 % when the minimum time is over, then crawls towards 99 %."""
    if elapsed < min_seconds:
        return int(90 * elapsed / max(min_seconds, 0.1))
    return min(99, int(90 + 9 * (1 - 2.718281828 ** (-(elapsed - min_seconds) / 20))))


def loading_text(label, pct, frame, done=False):
    filled = max(0, min(10, round(pct / 10)))
    bar = "▰" * filled + "▱" * (10 - filled)
    if done:
        status = f"{E('ok')} Completed"
        head = E("spark")
    else:
        stage = next(t for lim, t in LOAD_STAGES if pct < lim)
        status = f"{SPINNER[frame % len(SPINNER)]} {stage}{'.' * (frame % 3 + 1)}"
        head = E("load")
    return f"{head} {html.escape(label)}\n{LINE}\n{bar}  {pct}%\n{status}"


async def run_with_loading(bot, chat_id, label, coro, min_seconds=2.0):
    """Shows an animated loading card (progress bar, percentage, spinner, stage text) while `coro` runs.
    Returns (message, result). Edits at most about once per 1.2 s so Telegram flood limits are never hit."""
    msg = await tsend(bot, chat_id, loading_text(label, 0, 0))
    task = asyncio.ensure_future(coro)
    started = time.time()
    frame = 0
    try:
        while True:
            elapsed = time.time() - started
            if (task.done() and elapsed >= min_seconds) or elapsed > 150:
                break
            if task.done():
                await asyncio.sleep(min(1.2, max(0.2, min_seconds - elapsed)))
            else:
                await asyncio.wait({task}, timeout=1.2)
            if task.done() and time.time() - started >= min_seconds:
                break
            frame += 1
            try:
                await tedit(msg, loading_text(label, _loading_pct(time.time() - started, min_seconds), frame))
            except TelegramError:
                pass
        result = await task
        try:
            await tedit(msg, loading_text(label, 100, frame + 1, done=True))
        except TelegramError:
            pass
    except BaseException:
        task.cancel()
        raise
    return msg, result


# ───────────────────────────── persistent storage ─────────────────────────────
DEFAULT_WELCOME = (
    "<b>◈━━━━━━━━━━━━━━━━◈</b>\n"
    "<b>{ok} NEW MEMBER JOINED {ok}\n"
    "{party} Welcome to Our Family!\n"
    "{user} Name:</b> {name}\n"
    "<b>{id} User ID:</b> <code>{user_id}</code>\n"
    "<b>{link} Username:</b> {username}\n"
    "<b>{tag} Bot Name:</b> {bot_name}\n"
    "<b>{spark} Thank you for joining our bot!\n\n"
    "{spark} Stay Connected &amp; Keep Supporting Us!\n\n"
    "{vip} BOT OWNER\n"
    "{gem} Owner:</b> {owner}\n"
    "<b>{fire} POWERED BY TANBIR YT\n\n"
    "{heart} WELCOME {apple}</b>\n"
    "<b>◈━━━━━━━━━━━━━━━━◈</b>"
)


def _default_welcome_html():
    out = DEFAULT_WELCOME
    for k in EMOJI_DEFAULT:
        out = out.replace("{%s}" % k, E(k))
    return out


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.d = {"users": {}, "banned": [], "admins": [], "verified": [], "welcome": None,
                  "bots": {}, "emoji": {}, "mutes": {}, "video": {}, "bot_on": True, "menu_buttons": {},
                  "channels": [{"url": u, "chat": c} for u, c in DEFAULT_CHANNELS]}
        try:
            self.d.update(json.loads(self.path.read_text("utf-8")))
        except FileNotFoundError:
            pass
        except Exception:
            log.exception("could not read %s (starting fresh)", self.path)

    dirty = False

    def save(self):
        self.dirty = False
        try:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.d, ensure_ascii=False, indent=1), "utf-8")
            os.replace(tmp, self.path)
        except OSError:
            log.exception("could not save data file")


store = Store(DATA_DIR / "tg_data.json")

EMOJI_FILE = DATA_DIR / "emoji_settings.json"       # your premium emoji choices (kept in a separate file)
EMOJI_SEED = HERE / "emoji_settings.json"           # copy shipped with the project, used on a fresh server


def save_emoji():
    """Writes the emoji choices to emoji_settings.json (and to the project copy as well)."""
    data = {"_note": "Premium emoji settings made in the bot: Admin Keyboard > EMOJI SETTINGS. "
                     "Keep this file next to telegram_bot.py. Back it up with the BACKUP button.",
            "emoji": store.d.get("emoji", {})}
    for path in {EMOJI_FILE, EMOJI_SEED}:
        try:
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), "utf-8")
            os.replace(tmp, path)
        except OSError:
            log.warning("could not write %s", path)


def load_emoji_settings():
    for path in (EMOJI_FILE, EMOJI_SEED):
        try:
            d = json.loads(path.read_text("utf-8"))
            if isinstance(d, dict) and isinstance(d.get("emoji"), dict):
                store.d["emoji"] = d["emoji"]
                return True
        except FileNotFoundError:
            continue
        except Exception:
            log.exception("could not read %s", path)
    return False


if load_emoji_settings():
    if not EMOJI_FILE.exists():
        save_emoji()
elif store.d.get("emoji"):
    save_emoji()                                      # older versions kept the emojis inside tg_data.json


def is_admin(uid):
    return uid in ENV_ADMINS or uid in store.d["admins"]


def is_banned(uid):
    return uid in store.d["banned"] and not is_admin(uid)


def register_user(u):
    """Every user who enters the bot is saved (profile data only - never game passwords)."""
    now = int(time.time())
    rec = store.d["users"].get(str(u.id))
    name, uname = u.full_name, u.username or ""
    lang, prem = getattr(u, "language_code", None) or "", bool(getattr(u, "is_premium", False))
    if rec is None:
        store.d["users"][str(u.id)] = {"first_seen": now, "last_seen": now, "name": name, "username": uname,
                                       "lang": lang, "premium": prem}
        store.save()
    else:
        changed = (rec.get("name"), rec.get("username"), rec.get("lang"), rec.get("premium")) != (name, uname, lang, prem)
        rec.update(name=name, username=uname, lang=lang, premium=prem, last_seen=now)
        if changed:
            store.save()
        else:
            store.dirty = True                    # last_seen is written to disk by the maintenance loop


def render_welcome(user):
    """Fills the placeholders. Many spellings work: {first} {last} {name} {id} {user_id} {username}
    {mention} {chatname} {botname} {owner} ..."""
    tpl = store.d.get("welcome") or _default_welcome_html()
    full = getattr(user, "full_name", None) or "User"
    first = getattr(user, "first_name", None) or full.split(" ")[0]
    last = getattr(user, "last_name", None) or ""
    uname = getattr(user, "username", None)
    at = ("@" + uname) if uname else "N/A"
    esc = html.escape
    vals = {}

    def put(names, value):
        for n in names.split():
            vals[n] = value

    put("first first_name firstname", esc(first))
    put("last last_name lastname", esc(last))
    put("name fullname full_name full", esc(full))
    put("id user_id userid uid", str(user.id))
    put("username user_name usertag", at if not uname else "@" + esc(uname))
    put("mention", f'<a href="tg://user?id={user.id}">{esc(first)}</a>')
    put("chatname chat_name chat group groupname botname bot_name bot", esc(BOT_NAME))
    put("owner owner_username ownername", "@" + esc(OWNER_USERNAME))

    def sub(m):
        key = m.group(2).lower()
        if key not in vals:
            return m.group(0)
        v = vals[key]
        if m.group(1):                       # template wrote "@{username}" -> never produce "@@name"
            return v if v.startswith("@") or v == "N/A" else "@" + v
        return v

    return re.sub(r"(@?)\{(\w+)\}", sub, tpl)


async def send_welcome(bot, chat_id, user, markup=None):
    """Welcome message + the welcome video (default / custom / none, managed from the Admin Panel)."""
    text = render_welcome(user)
    cfg = store.d.get("welcome_video") or {"mode": "default"}
    mode = cfg.get("mode", "default")
    if mode != "none":
        plain_len = len(html.unescape(re.sub(r"<[^>]+>", "", text)))
        cap = text if plain_len <= 1000 else ""      # Telegram caption limit is 1024 characters
        m = await tvideo(bot, chat_id, cap, markup if cap else None, bold=False,
                         file_id=cfg.get("id") if mode == "custom" else None, kind=cfg.get("kind", "video"))
        if m is not None:
            if not cap:
                await tsend(bot, chat_id, text, markup, bold=False)
            return
    await tsend(bot, chat_id, text, markup, bold=False)


# ───────────────────────────── buttons (with premium emoji icons) ─────────────────────────────
def btn_label(text, key):
    """Returns (label, custom_emoji_id or None). With a premium emoji set, the icon is shown
    before the text; otherwise the normal emoji (if any) is put in front of the text."""
    cid = str(_cfg(key).get("id", "")).strip()
    if cid.isdigit():
        return text, cid
    fb = _fb(key)
    return (f"{fb} {text}".strip() if fb else text), None


# Button colours (Telegram Bot API 9.4): success = green, primary = blue, danger = red.
BUTTON_STYLE = {
    # main menu
    "b_tcp": "success", "b_add": "success", "b_guild": "primary", "b_contact": "primary", "b_support": "danger", "b_admin": "primary",
    # admin keyboard
    "b_welcome": "primary", "b_preview": "primary", "b_channels": "success", "b_emoji": "primary",
    "b_ban": "danger", "b_unban": "success", "b_addadmin": "success", "b_rmadmin": "danger",
    "b_botusers": "primary", "b_muted": "danger", "b_stats": "success", "b_panel": "success",
    "b_panelpw": "primary", "b_broadcast": "success", "b_wvideo": "primary", "b_error": "danger",
    "b_reset": "danger", "b_back": "primary", "b_settings": "primary", "b_bots": "primary", "b_fails": "danger", "b_backup": "success", "b_restore": "primary",
    # inline buttons
    "b_join": "success", "b_verify": "primary", "b_stop": "danger", "b_cancel": "danger", "b_newbot": "success",
    "b_owner": "primary", "b_on": "success", "b_off": "danger", "b_unmute": "success",
    "b_chadd": "success", "b_chdel": "danger",
}


def _btn_kwargs(key, style=None):
    kw = {}
    st = style or BUTTON_STYLE.get(key)
    if st:
        kw["style"] = st
    return kw


def _split_kw(kw):
    """style / icon_custom_emoji_id are Bot API 9.4 fields. Sending them through api_kwargs works on
    EVERY python-telegram-bot version (older versions raise TypeError when they are normal arguments)."""
    return {"api_kwargs": dict(kw)} if kw else {}


def ib(text, data, key, style=None):
    label, cid = btn_label(text, key)
    kw = _btn_kwargs(key, style)
    if cid:
        kw["icon_custom_emoji_id"] = cid
    return InlineKeyboardButton(label, callback_data=data, **_split_kw(kw))


def ub(text, url, key, style=None):
    label, cid = btn_label(text, key)
    kw = _btn_kwargs(key, style)
    if cid:
        kw["icon_custom_emoji_id"] = cid
    return InlineKeyboardButton(label, url=url, **_split_kw(kw))


def kb(text, key, style=None):
    label, cid = btn_label(text, key)
    kw = _btn_kwargs(key, style)
    if cid:
        kw["icon_custom_emoji_id"] = cid
    return KeyboardButton(label, **_split_kw(kw))


MENU_ACTIONS = {"TCP BOT": "tcp", "ADD FRIEND": "add", "GUILD JOIN": "guild", "CONTACT ADMIN": "contact",
                "SUPPORT CHANNEL": "support", "ADMIN PANEL": "admin"}


def menu_key(text):
    return MENU_ACTIONS.get(re.sub(r"[^A-Z ]", "", text.upper()).strip())


def menu_kb(uid):
    rows = [[kb("TCP BOT", "b_tcp"), kb("ADD FRIEND", "b_add")],
            [kb("GUILD JOIN", "b_guild"), kb("CONTACT ADMIN", "b_contact")]]
    rows.append([kb("SUPPORT CHANNEL", "b_support")] + ([kb("ADMIN PANEL", "b_admin")] if is_admin(uid) else []))
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)


def region_kb():
    rows, row = [], []
    for r in REGIONS:
        row.append(InlineKeyboardButton(r, callback_data=f"reg:{r}", **_split_kw({"style": "primary"})))
        if len(row) == 4:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([ib("CANCEL", "cancel", "b_cancel")])
    return InlineKeyboardMarkup(rows)


# ───────────────────────────── force-join channels (managed from Admin Panel) ─────────────────────────────
_member_ok = {}          # uid -> timestamp of last successful full check
_missing = {}            # uid -> how many channels the user has not joined
_channel_errors = {}     # chat -> last error text (shown in Admin Panel > Stats)


def channels():
    out = []
    for c in store.d.get("channels", []):
        if isinstance(c, dict) and c.get("url") and c.get("chat") is not None:
            out.append((c["url"], c["chat"]))
    return out


def channel_label(url, chat):
    return str(chat) if isinstance(chat, str) else f"Private {chat}"


def parse_public(text):
    """@username or https://t.me/username -> ((url, '@username'), None) or (None, error)."""
    link = re.search(r"(?:https?://)?t\.me/([A-Za-z][A-Za-z0-9_]{3,})", text)
    name = re.search(r"(?<![\w/])@([A-Za-z][A-Za-z0-9_]{3,})", text)
    uname = link.group(1) if link else (name.group(1) if name else None)
    if not uname or uname.lower() == "joinchat":
        return None, "Send a public channel link like https://t.me/YourChannel or an @username."
    return (f"https://t.me/{uname}", "@" + uname), None


def parse_private_link(text):
    m = re.search(r"(?:https?://)?t\.me/((?:\+|joinchat/)[A-Za-z0-9_\-]+)", text)
    if not m:
        return None, "Send the private channel INVITE link, for example https://t.me/+AbCdEfGh"
    return f"https://t.me/{m.group(1)}", None


def parse_chat_id(text):
    t = text.strip()
    if re.fullmatch(r"-100\d{5,}", t):
        return int(t), None
    if re.fullmatch(r"\d{6,}", t):
        return int("-100" + t), None
    return None, "Send the channel ID, for example -1001234567890"


async def check_channels(bot, uid, force=False):
    """Returns True if the user has joined every channel."""
    chans = channels()
    if not chans:
        return True
    if not force and time.time() - _member_ok.get(uid, 0) < MEMBER_CACHE_TTL:
        return True
    all_joined, miss = True, 0
    for url, chat in chans:
        try:
            m = await bot.get_chat_member(chat, uid)
            joined = m.status in ("member", "administrator", "creator") or \
                (m.status == "restricted" and getattr(m, "is_member", False))
            if not joined:
                all_joined = False
                miss += 1
            _channel_errors.pop(str(chat), None)
        except RetryAfter as e:
            await asyncio.sleep(float(getattr(e, "retry_after", 1)) + 0.5)
        except TelegramError as e:
            # Usually: the bot is not an admin of that channel. Skipped so users are not stuck.
            _channel_errors[str(chat)] = f"{chat}: {e}"
            log.warning("cannot check %s: %s", chat, e)
    _missing[uid] = miss
    if all_joined:
        _member_ok[uid] = time.time()
    else:
        _member_ok.pop(uid, None)
    return all_joined


def join_markup():
    btns = [ub("JOIN", url, "b_join") for url, _chat in channels()]
    rows = [btns[i:i + 2] for i in range(0, len(btns), 2)]      # two JOIN buttons per row
    rows.append([ib("VERIFY", "verify", "b_verify")])
    return InlineKeyboardMarkup(rows)


async def send_join_prompt(bot, chat_id, uid=None):
    if uid is not None and uid in store.d["verified"]:       # was verified before, but left a channel
        text = (f"{E('lock')} ACCESS PAUSED\n{LINE}\n"
                f"{E('warn')} You left a required channel.\n"
                f"{E('spark')} Join all channels again, then press VERIFY to continue.")
    else:
        text = (f"{E('vip')} PREMIUM ACCESS REQUIRED\n{LINE}\n"
                f"{E('lock')} Join all our official channels to unlock the bot.\n\n"
                f"{E('spark')} Press JOIN on every channel, then tap VERIFY.")
    await tsend(bot, chat_id, text, join_markup())


# ───────────────────────────── anti-spam: warnings + mutes ─────────────────────────────
_events = {}      # uid -> deque of timestamps (any message / button press)
_repeat = {}      # uid -> {"key": str, "t": [timestamps]}
_warned = {}      # (uid, kind) -> timestamp of the last warning


def fmt_duration(sec):
    sec = int(max(sec, 0))
    if sec >= 3600 and sec % 3600 == 0:
        h = sec // 3600
        return f"{h} hour" + ("s" if h != 1 else "")
    m = max(1, (sec + 59) // 60)
    return f"{m} minute" + ("s" if m != 1 else "")


def mute_left(uid):
    until = store.d["mutes"].get(str(uid))
    return max(0, until - time.time()) if until else 0


async def release_mute(bot, uid):
    """Mute time is over: unmute, switch the user's bots back on and send a nice 'mute lifted' message."""
    store.d["mutes"].pop(str(uid), None)
    store.save()
    n = 0 if is_banned(uid) else await resume_user_bots(uid, ("mute",))
    extra = f"\n{E('online')} Your {n} bot(s) are running again." if n else ""
    try:
        await tsend(bot, uid,
                    f"{E('ok')} YOUR MUTE HAS BEEN LIFTED {E('spark')}\n{LINE}\n"
                    f"{E('party')} Good news! Your mute time is over.\n"
                    f"{E('bot')} You can use the bot again, everything is unlocked.{extra}\n{LINE}\n"
                    f"{E('warn')} Please avoid spamming so you are not muted again.\n"
                    f"{E('fire')} Powered by TANBIR YT",
                    menu_kb(uid))
    except TelegramError:
        pass


async def do_mute(bot, uid, seconds, reason):
    store.d["mutes"][str(uid)] = time.time() + seconds
    store.save()
    _events.pop(uid, None)
    _repeat.pop(uid, None)
    n = await pause_user_bots(uid, "mute")
    extra = f"\n{E('stop')} Your {n} running bot(s) were switched OFF. They start again automatically when the mute ends." if n else ""
    try:
        await tsend(bot, uid,
                    f"{E('mute')} YOU HAVE BEEN MUTED\n{LINE}\n"
                    f"{E('warn')} Reason: {reason}\n"
                    f"{E('timer')} Duration: {fmt_duration(seconds)}\n"
                    f"{E('ok')} You will be unmuted automatically. Until then the bot will not reply to you.{extra}")
    except TelegramError:
        pass


async def warn_once(bot, uid, kind, text):
    now = time.time()
    if now - _warned.get((uid, kind), 0) < 20:
        return
    _warned[(uid, kind)] = now
    try:
        await tsend(bot, uid, text)
    except TelegramError:
        pass


async def guard(update, ctx):
    """Runs before every other handler: private-chat only, mute check, flood + repeat detection."""
    u, chat = update.effective_user, update.effective_chat
    if u is None or chat is None:
        return
    if chat.type != "private":
        raise ApplicationHandlerStop              # the bot never talks in groups / channels
    if is_admin(u.id):
        return
    q = update.callback_query
    if str(u.id) in store.d["mutes"] and mute_left(u.id) <= 0:
        await release_mute(ctx.bot, u.id)
    left = mute_left(u.id)
    if left > 0:
        if q:
            try:
                await q.answer(f"You are muted. {fmt_duration(left)} left.", show_alert=True)
            except TelegramError:
                pass
        raise ApplicationHandlerStop
    if q:
        key = "cb:" + (q.data or "")
    elif update.message:
        m = update.message
        key = "msg:" + (m.text or m.caption or str(m.content_type if hasattr(m, "content_type") else "other"))
    else:
        return
    now = time.time()
    dq = _events.setdefault(u.id, deque())
    dq.append(now)
    while dq and now - dq[0] > FLOOD_WINDOW:
        dq.popleft()
    rp = _repeat.setdefault(u.id, {"key": None, "t": []})
    if rp["key"] == key:
        rp["t"] = [x for x in rp["t"] if now - x <= REPEAT_WINDOW] + [now]
    else:
        rp["key"], rp["t"] = key, [now]
    if len(rp["t"]) >= REPEAT_LIMIT:
        await do_mute(ctx.bot, u.id, REPEAT_MUTE, f"repeating the same action {REPEAT_LIMIT} times in a row")
        raise ApplicationHandlerStop
    if len(dq) > FLOOD_LIMIT:
        await do_mute(ctx.bot, u.id, FLOOD_MUTE, f"sending more than {FLOOD_LIMIT} messages in a short time")
        raise ApplicationHandlerStop
    if len(rp["t"]) == REPEAT_LIMIT - 2:
        await warn_once(ctx.bot, u.id, "repeat",
                        f"{E('warn')} WARNING\n{LINE}\n"
                        f"Please stop repeating the same action!\n"
                        f"{E('timer')} Doing it {REPEAT_LIMIT} times in a row = {fmt_duration(REPEAT_MUTE)} mute.")
    elif len(dq) == FLOOD_LIMIT - 5:
        await warn_once(ctx.bot, u.id, "flood",
                        f"{E('warn')} WARNING\n{LINE}\n"
                        f"You are sending messages too fast. Slow down!\n"
                        f"{E('timer')} More than {FLOOD_LIMIT} messages in a short time = {fmt_duration(FLOOD_MUTE)} mute.")


# ───────────────────────────── game bot process manager ─────────────────────────────
RUN = {}                 # slot -> {"proc", "owner", "uid", "region", "started", "chat", "info"}
_starting = set()        # slots that are being started right now (blocks double clicks)
_launch_sem = asyncio.Semaphore(12)


def slot_name(owner, uid):
    return f"tg{owner}_{uid}"


def slot_files(slot):
    return {
        "txt": DATA_DIR / f"{slot}.txt",
        "cred": DATA_DIR / f"uid-pass-svr-{slot}.json",
        "admins": DATA_DIR / f"admins-{slot}.json",
        "names": DATA_DIR / f"admin_names-{slot}.json",
        "spam": DATA_DIR / f"spam_targets-{slot}.json",
        "mode": DATA_DIR / f"platform_mode_{slot}.txt",
        "log": LOG_DIR / f"{slot}.log",
    }


def _rm(*paths):
    for p in paths:
        try:
            Path(p).unlink()
        except OSError:
            pass


def clear_temp_data(slot):
    f = slot_files(slot)
    _rm(f["spam"], f["names"], f["mode"], f["log"])


def wipe_slot(slot):
    _rm(*slot_files(slot).values())


def alive(slot):
    r = RUN.get(slot)
    return bool(r) and r["proc"].poll() is None


def owner_name(uid):
    rec = store.d["users"].get(str(uid), {})
    if rec.get("username"):
        return "@" + rec["username"]
    return rec.get("name") or str(uid)


def paused_of(owner):
    return [s for s, i in store.d["bots"].items() if i.get("paused") and i.get("owner") == owner]


def fmt_uptime(sec):
    sec = int(max(sec, 0))
    h, m = sec // 3600, (sec % 3600) // 60
    return f"{h}h {m}m" if h else f"{m}m"


def bots_of(owner):
    return [s for s, r in RUN.items() if r["owner"] == owner and alive(s)]


def _spawn(slot):
    f = slot_files(slot)
    env = dict(os.environ, HASIB_WEB="1", PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8",
               BOT_FILE=str(f["txt"]), BOT_MODE_FILE=str(f["mode"]), BOT_SLOT=slot,
               BOT_DATA_DIR=str(DATA_DIR))
    env.pop("PORT", None)
    env.pop("BOT_TOKEN", None)          # the game bot never needs the Telegram token
    logf = open(f["log"], "w", encoding="utf-8")
    kw = {"start_new_session": True} if os.name == "posix" else {}
    try:
        return subprocess.Popen([sys.executable, "-u", str(HERE / "bot_runner.py")], cwd=str(HERE),
                                env=env, stdout=logf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, **kw)
    finally:
        logf.close()                    # the child keeps its own copy of the handle


async def _kill(proc):
    if proc.poll() is not None:
        return
    try:
        if os.name == "posix":
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        else:
            proc.terminate()
    except Exception:
        proc.terminate()
    for _ in range(40):
        if proc.poll() is not None:
            return
        await asyncio.sleep(0.2)
    try:
        if os.name == "posix":
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        else:
            proc.kill()
    except Exception:
        pass


ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
FAIL_MARKERS = ("Login failed", "UID/Password", "Missing or invalid")
LOGIN_OK_MARKERS = ("GetLoginData OK", "LOGIN SUCCESSFUL", "BOT ONLINE", "Bot UID :")


def read_log(slot):
    try:
        return ANSI_RE.sub("", slot_files(slot)["log"].read_text("utf-8", "replace"))
    except Exception:
        return ""


def log_tail(slot, n=6):
    lines = [ln for ln in read_log(slot).splitlines() if ln.strip()]
    return "\n".join(lines[-n:])


def parse_banner(text):
    info = {}
    for key, rx in (("uid", r"UID\s*:\s*(\d+)"), ("name", r"NAME\s*:\s*(.*?)\s*│"),
                    ("region", r"REGION\s*:\s*(\S+)"), ("clan", r"CLAN ID\s*:\s*(\S+)")):
        m = re.search(rx, text)
        if m:
            info[key] = m.group(1).strip()
    return info


async def get_guild_name(uid, clan):
    if clan in (None, "", "None", "0"):
        return "No Guild"
    try:
        import aiohttp
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as s:
            async with s.get(f"https://nirob-x-info.vercel.app/info?uid={uid}", ssl=False) as r:
                if r.status == 200:
                    d = await r.json(content_type=None)
                    n = (d.get("clanBasicInfo") or {}).get("clanName")
                    if n:
                        return str(n)
    except Exception:
        pass
    return "N/A"


def online_text(info):
    h = html.escape
    return (f"{E('online')} BOT ACTIVATED SUCCESSFULLY {E('spark')}\n{LINE}\n"
            f"{E('tag')} Bot Name ➜ {h(str(info.get('name', 'N/A')))}\n"
            f"{E('id')} Bot UID ➜ <code>{h(str(info.get('uid', 'N/A')))}</code>\n"
            f"{E('region')} Region ➜ {h(str(info.get('region', 'N/A')))}\n"
            f"{E('guild')} Guild Name ➜ {h(str(info.get('guild_name', 'N/A')))}\n"
            f"{E('guild')} Guild ID ➜ <code>{h(str(info.get('clan', 'None')))}</code>\n"
            f"{E('vip')} Admin UID ➜ <code>{h(str(info.get('admin_uid', '')))}</code>\n{LINE}\n"
            f"{E('rocket')} Your premium bot is LIVE and ready!\n"
            f"{E('restart')} Auto refresh every 2 hours • always online\n"
            f"{E('fire')} Powered by TANBIR YT")


def diagnose(text):
    """Short human reason for a failed start, taken from the game bot's log."""
    m = re.search(r"No module named '([^']+)'", text)
    if m:
        return f"Missing Python library on the server: {m.group(1)}. Run: pip install -r requirements.txt"
    if "UID/Password" in text:
        return "The game rejected the UID / password."
    if "Login failed" in text:
        return "Login failed: wrong details or region, or the game server refused the login."
    if "Missing or invalid" in text:
        return "The saved UID / password / admin UID was invalid."
    if "Traceback" in text:
        last = [ln for ln in text.splitlines() if ln.strip()]
        return "The game bot crashed: " + (last[-1][:160] if last else "unknown error")
    if "LOGIN SUCCESSFUL" in text:
        return "Logged in, but the game / chat server did not answer in time."
    return "No response from the game in time (check the server's internet connection)."


def save_failure(slot, password, reason):
    """Keeps the last failed start for the admin. Passwords are masked."""
    try:
        body = read_log(slot)
        if password:
            body = body.replace(password, "***")
        lines = [ln for ln in body.splitlines() if ln.strip()][-40:]
        (LOG_DIR / "last_failure.log").write_text(
            f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {slot}\nREASON: {reason}\n\n" + "\n".join(lines), "utf-8")
    except Exception:
        log.exception("could not save the failure log")


def fail_text(reason=None):
    """Friendly 'lock' message shown when the bot could not start. Normal users never see technical errors;
    admins also get a one-line reason."""
    extra = f"\n{E('warn')} Admin info: {html.escape(reason)}" if reason else ""
    return (f"{E('lock')} BOT COULD NOT START {E('lock')}\n{LINE}\n"
            f"{E('warn')} We could not log in to your account.\n\n"
            f"{E('stop')} Please check:\n"
            f"{E('id')} UID and password are correct\n"
            f"{E('region')} The region matches your account\n"
            f"{E('ban')} The account is not banned or locked\n{LINE}\n"
            f"{E('spark')} Fix the details and press TCP BOT to try again.{extra}")


def record_failure(user, game_uid, region, reason):
    """Failed bot starts are kept in a list (Admin Keyboard > FAILED STARTS) instead of messaging the admin."""
    fails = store.d.setdefault("fails", [])
    fails.append({"t": int(time.time()), "tg": user.id, "name": user.full_name, "username": user.username or "",
                  "uid": str(game_uid), "region": region, "reason": str(reason)[:300]})
    del fails[:-100]
    store.save()


def stop_markup(slot):
    return InlineKeyboardMarkup([[ib("STOP", f"stop:{slot}", "b_stop")]])


async def send_online(bot, chat_id, info, slot, replace=None):
    """BOT ONLINE card: the video with the details as caption (text only if the video fails)."""
    text, markup = online_text(info), stop_markup(slot)
    cfg = store.d.get("online_video") or {"mode": "default"}
    mode = cfg.get("mode", "default")
    m = None
    if mode != "none":
        m = await tvideo(bot, chat_id, text, markup, file_id=cfg.get("id") if mode == "custom" else None,
                         kind=cfg.get("kind", "video"))
    if m is not None:
        await tdelete(replace)
    elif replace is not None:
        await tedit(replace, text, markup)
    else:
        await tsend(bot, chat_id, text, markup)


async def start_bot(owner, chat_id, uid, password, region, admin_uid=None):
    """Writes the slot file, launches the game bot and waits for its BOT ONLINE banner.
    Returns (True, info_dict) or (False, short_reason). Technical details only go to the server log."""
    slot = slot_name(owner, uid)
    async with _launch_sem:
        if alive(slot):
            await stop_bot(slot)
        f = slot_files(slot)
        f["txt"].write_text(
            f"# written by telegram_bot.py\nuid={uid}\npassword={password}\nadmin_uid={admin_uid or uid}\n"
            f"nick={BOT_NAME}\nregion={region}\nautostart=1\n", "utf-8")
        try:
            os.chmod(f["txt"], 0o600)
        except OSError:
            pass
        proc = _spawn(slot)
        RUN[slot] = {"proc": proc, "owner": owner, "uid": uid, "region": region,
                     "started": time.time(), "chat": chat_id, "info": {}}
        store.d["bots"][slot] = {"owner": owner, "uid": uid, "region": region, "chat": chat_id}
        store.save()
        ok, login_ok, deadline = False, False, time.time() + 150
        if START_CHECK == "off":                       # old behaviour: just make sure the process stays alive
            await asyncio.sleep(9)
            ok = proc.poll() is None
            deadline = 0
        while time.time() < deadline:
            await asyncio.sleep(1.5)
            text = read_log(slot)
            if re.search(r"Status\s*:\s*.*RUNNING", text):
                ok = True
                break
            if not login_ok and any(k in text for k in LOGIN_OK_MARKERS):
                login_ok = True                       # logged in: allow time for the chat server connection
                deadline = max(deadline, time.time() + 120)
            # main.py retries a failed login every ~10 s (network hiccups are common), so only give up
            # when the process died, the saved details are invalid, or the login failed 3 times in a row.
            if (proc.poll() is not None or "Missing or invalid" in text
                    or (not login_ok and text.count("Login failed") >= 3)):
                break
        if not ok and login_ok and proc.poll() is None:
            ok = True                                 # account is online; the TCP connection is still settling
        if not ok:
            reason = diagnose(read_log(slot))
            log.warning("bot %s failed to start: %s\n%s", slot, reason, log_tail(slot, 8))
            save_failure(slot, password, reason)
            await _kill(proc)
            RUN.pop(slot, None)
            store.d["bots"].pop(slot, None)
            store.save()
            wipe_slot(slot)
            return False, reason
        info = parse_banner(read_log(slot))
        info.setdefault("uid", uid)
        info.setdefault("region", region)
        info["admin_uid"] = admin_uid or uid
        info["guild_name"] = await get_guild_name(info["uid"], info.get("clan"))
        RUN[slot]["info"] = info
        return True, info


_tasks = set()


def spawn_task(coro):
    t = asyncio.ensure_future(coro)
    _tasks.add(t)
    t.add_done_callback(_tasks.discard)
    return t


async def fill_info(slot):
    """After a resume/ON, waits for the BOT ONLINE banner and stores the bot details."""
    for _ in range(60):
        await asyncio.sleep(2)
        r = RUN.get(slot)
        if not r or r["proc"].poll() is not None:
            return
        text = read_log(slot)
        if re.search(r"Status\s*:\s*.*RUNNING", text):
            info = parse_banner(text)
            info.setdefault("uid", r["uid"])
            info.setdefault("region", r["region"])
            try:
                m = re.search(r"admin_uid=(\d+)", slot_files(slot)["txt"].read_text("utf-8"))
                info["admin_uid"] = m.group(1) if m else r["uid"]
            except Exception:
                info["admin_uid"] = r["uid"]
            info["guild_name"] = await get_guild_name(info["uid"], info.get("clan"))
            r["info"] = info
            return


async def pause_bot(slot, reason="admin"):
    """Stops the process but keeps the account details so the bot can be turned ON again.
    reason: admin (manual OFF) | mute | ban"""
    r = RUN.pop(slot, None)
    if r:
        await _kill(r["proc"])
    info = store.d["bots"].get(slot)
    if info is None and r:
        info = {"owner": r["owner"], "uid": r["uid"], "region": r["region"], "chat": r["chat"]}
    if info is None:
        return False
    info["paused"] = True
    info["pause_reason"] = reason
    store.d["bots"][slot] = info
    store.save()
    clear_temp_data(slot)
    return True


async def unpause_bot(slot):
    info = store.d["bots"].get(slot)
    if not info or not slot_files(slot)["txt"].exists():
        return False
    info.pop("paused", None)
    info.pop("pause_reason", None)
    store.save()
    RUN[slot] = {"proc": _spawn(slot), "owner": info["owner"], "uid": info["uid"],
                 "region": info.get("region", DEFAULT_REGION), "started": time.time(),
                 "chat": info.get("chat", info["owner"]), "info": {}, "fails": 0}
    spawn_task(fill_info(slot))
    return True


async def pause_user_bots(uid, reason):
    n = 0
    for slot in bots_of(uid):
        if await pause_bot(slot, reason):
            n += 1
    return n


async def resume_user_bots(uid, reasons):
    """Turns a user's bots back on after a mute / ban ended (bots an admin switched OFF stay off)."""
    n = 0
    for slot, info in list(store.d["bots"].items()):
        if info.get("owner") == uid and info.get("paused") and info.get("pause_reason") in reasons:
            if await unpause_bot(slot):
                n += 1
    return n


async def stop_bot(slot):
    r = RUN.pop(slot, None)
    if r:
        await _kill(r["proc"])
    store.d["bots"].pop(slot, None)
    store.save()
    wipe_slot(slot)          # credentials are deleted as soon as the bot is stopped


async def restart_bot(slot):
    r = RUN.get(slot)
    if not r:
        return
    await _kill(r["proc"])
    clear_temp_data(slot)                       # the "extra data" wiped every 2 hours
    if not slot_files(slot)["txt"].exists():
        RUN.pop(slot, None)
        return
    r["proc"] = _spawn(slot)
    r["started"] = time.time()


async def resume_saved_bots():
    for slot, info in list(store.d["bots"].items()):
        if info.get("paused") and slot_files(slot)["txt"].exists():
            continue                                  # turned OFF by an admin, stays off
        if slot_files(slot)["txt"].exists():
            RUN[slot] = {"proc": _spawn(slot), "owner": info["owner"], "uid": info["uid"],
                         "region": info.get("region", DEFAULT_REGION), "started": time.time(),
                         "chat": info.get("chat", info["owner"]), "info": {}, "fails": 0}
            spawn_task(fill_info(slot))
            log.info("resumed %s", slot)
        else:
            store.d["bots"].pop(slot, None)
    store.save()


async def maintenance_loop(app):
    """Every 30 s: notice dead bots, unmute users, prune memory.
    Every 2 h: restart all bots and clear their temporary data (bots stay online)."""
    last_restart = time.time()
    while True:
        await asyncio.sleep(30)
        try:
            if store.dirty:
                store.save()
            for slot, r in list(RUN.items()):
                if r["proc"].poll() is not None:
                    now_ = time.time()
                    fails = r.get("fails", 0) + 1 if now_ - r["started"] < 600 else 1
                    if fails <= 5 and slot_files(slot)["txt"].exists():
                        log.warning("bot %s exited (try %d/5), restarting it:\n%s", slot, fails, log_tail(slot, 4))
                        r["fails"], r["proc"], r["started"] = fails, _spawn(slot), now_
                        continue
                    log.warning("bot %s exited for good:\n%s", slot, log_tail(slot, 6))
                    RUN.pop(slot, None)
                    store.d["bots"].pop(slot, None)
                    store.save()
                    wipe_slot(slot)
                    try:
                        await tsend(app.bot, r["chat"],
                                    f"{E('warn')} YOUR BOT WENT OFFLINE\n{LINE}\n"
                                    f"The session ended (account details changed, ban or network problem).\n"
                                    f"{E('spark')} Press TCP BOT to start it again.")
                    except TelegramError:
                        pass
            now = time.time()
            for uid_s, until in list(store.d["mutes"].items()):
                if until <= now:
                    await release_mute(app.bot, int(uid_s))
            for uid in [u for u, dq in _events.items() if not dq or now - dq[-1] > 600]:
                _events.pop(uid, None)
                _repeat.pop(uid, None)
            for k in [k for k, t in _warned.items() if now - t > 600]:
                _warned.pop(k, None)
            if now - last_restart >= RESTART_EVERY:
                last_restart = now
                for slot in list(RUN):
                    await restart_bot(slot)
                    r = RUN.get(slot)
                    if r:
                        try:
                            await tsend(app.bot, r["chat"],
                                        f"{E('restart')} AUTO REFRESH DONE\n{LINE}\n"
                                        f"{E('ok')} Your bot was restarted, data cleared, and it is online.")
                        except TelegramError:
                            pass
        except Exception:
            log.exception("maintenance loop error")


# ───────────────────────────── add friend ─────────────────────────────
def _encrypt_ids(target_uid):
    from byte import Encrypt_ID                      # lazy: needs pycryptodome
    return Encrypt_ID(target_uid)


GAME_API = "https://clientbp.ppmainecoonghj.com"
REGION_API = {"IND": "https://clientbp.freefireind.in", "BR": "https://client.us.freefiremobile.com",
              "NA": "https://client.us.freefiremobile.com", "US": "https://client.us.freefiremobile.com"}


def friend_bases(region, server_url=None):
    """Use the server returned by the OB56 login first, then the region server."""
    out = []
    for b in ((server_url or "").rstrip("/"), REGION_API.get((region or "").upper()), GAME_API):
        if b and b not in out:
            out.append(b)
    return out


def _varint(n):
    n = int(n)
    if n < 0:
        raise ValueError("protobuf varint must be non-negative")
    out = bytearray()
    while n > 0x7F:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    out.append(n)
    return bytes(out)


def _pb_ints(fields):
    out = bytearray()
    for field, value in fields:
        out.extend(_varint((int(field) << 3) | 0))
        out.extend(_varint(value))
    return bytes(out)


def _ob56_encrypt(raw, key, iv):
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad
    return AES.new(bytes(key), AES.MODE_CBC, bytes(iv)).encrypt(pad(raw, AES.block_size))


def _game_headers(token, base):
    from urllib.parse import urlparse
    host = urlparse(base).netloc
    return {"Host": host, "Authorization": f"Bearer {token}",
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*", "Accept-Encoding": "gzip, deflate", "Connection": "Keep-Alive",
            "X-Unity-Version": "2018.4.12f1", "X-GA": "v1 1", "X-GA-SV": str(int(time.time())),
            "ReleaseVersion": "OB56", "Content-Type": "application/x-www-form-urlencoded"}


async def send_friend_request(target_uid, token, bases=None, own_uid=None, key=None, iv=None):
    """Send exactly one friend request using the logged-in account UID."""
    import aiohttp
    try:
        from login_engine import AES_KEY, AES_IV
        if not own_uid:
            return False, "missing-own-uid"
        body = _ob56_encrypt(_pb_ints([(1, int(own_uid)), (2, int(target_uid)), (4, 1)]),
                             key or AES_KEY, iv or AES_IV)
    except Exception as e:
        log.warning("friend request packet build failed: %s", e)
        return False, "error"
    last = "error"
    for base in (bases or [GAME_API]):
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(f"{base}/RequestAddingFriend", headers=_game_headers(token, base),
                                        data=body, ssl=False, timeout=aiohttp.ClientTimeout(total=20)) as response:
                    if response.status in (200, 201):
                        return True, f"HTTP {response.status}"
                    last = f"HTTP {response.status}"
        except Exception as e:
            log.warning("friend request via %s failed: %s", base, e)
            last = "network-error"
    return False, last


def explain_join_failure(status, body=""):
    b = (body or "").upper()
    table = (("ALREADY", "This account is already in a guild."), ("FULL", "That guild is full."),
             ("NOT_FOUND", "That Guild ID was not found."), ("TIME", "A guild cooldown is active."),
             ("PENDING", "A join request is already pending."))
    for key_, msg in table:
        if key_ in b:
            return msg
    if status == 429:
        return "Too many requests. Please wait and try again."
    if status in (401, 403):
        return "The game refused this account session. Please log in again."
    return f"Game API returned HTTP {status or 'unknown'}. Please check the account and Guild ID."


async def join_clan_request(jwt_token, clan_id, region, server_url=None, key=None, iv=None):
    """OB56 RequestJoinClan: protobuf fields 1=clan id, 2=join action."""
    import aiohttp
    from login_engine import AES_KEY, AES_IV
    bases = friend_bases(region, server_url)
    last_status, last_body = None, ""
    body = _ob56_encrypt(_pb_ints([(1, int(clan_id)), (2, 1)]), key or AES_KEY, iv or AES_IV)
    for base in bases:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(f"{base}/RequestJoinClan", headers=_game_headers(jwt_token, base),
                                        data=body, ssl=False, timeout=aiohttp.ClientTimeout(total=20)) as response:
                    last_status = response.status
                    last_body = (await response.text())[:300]
                    if response.status in (200, 201):
                        return True, None
                    log.info("RequestJoinClan via %s -> %s %r", base, response.status, last_body[:120])
        except Exception as e:
            log.warning("guild request via %s failed: %s", base, e)
    return False, explain_join_failure(last_status, last_body)


_guild_sem = asyncio.Semaphore(3)
_guild_last = {}


async def guild_join_job(guest_uid, password, clan_id, region):
    async with _guild_sem:
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        import login_engine
        res = await asyncio.wait_for(login_engine.do_login(guest_uid, password, region), 80)
        if not res:
            return False, "We could not log in to the guest account. Check the UID, password and region."
        return await join_clan_request(res["token"], clan_id, region, res.get("server_url"),
                                        res.get("key"), res.get("iv"))


_add_sem = asyncio.Semaphore(3)
_add_last = {}


async def add_friend_job(guest_uid, password, target_uid, region):
    async with _add_sem:
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        import login_engine
        res = await asyncio.wait_for(login_engine.do_login(guest_uid, password, region), 80)
        if not res:
            return False, "login"
        return await send_friend_request(target_uid, res["token"], friend_bases(region, res.get("server_url")),
                                         res.get("bot_uid"), res.get("key"), res.get("iv"))


# ───────────────────────────── gate / start / menu ─────────────────────────────
async def gate(update, ctx):
    u = update.effective_user
    if is_banned(u.id):
        await tsend(ctx.bot, update.effective_chat.id,
                    f"{E('ban')} ACCESS DENIED\n{LINE}\nYou are banned from this bot.")
        return False
    register_user(u)
    if is_admin(u.id):
        return True
    if not bot_is_on():
        await bot_off_notice(ctx.bot, update.effective_chat.id)
        return False
    if not await check_channels(ctx.bot, u.id):
        await send_join_prompt(ctx.bot, update.effective_chat.id, u.id)
        return False
    return True


async def _start_check(ctx, u):
    return True if is_admin(u.id) else await check_channels(ctx.bot, u.id)


async def cmd_start(update, ctx):
    ctx.user_data.pop("flow", None)
    u = update.effective_user
    chat_id = update.effective_chat.id
    if is_banned(u.id):
        await tsend(ctx.bot, chat_id, f"{E('ban')} ACCESS DENIED\n{LINE}\nYou are banned from this bot.")
        return
    register_user(u)
    if not bot_is_on() and not is_admin(u.id):
        await bot_off_notice(ctx.bot, chat_id)
        await tsend(ctx.bot, chat_id, f"{E('spark')} Use the buttons below to reach the admin.", menu_kb(u.id))
        return
    msg, joined = await run_with_loading(ctx.bot, chat_id, "STARTING BOT", _start_check(ctx, u), 2.5)
    await tdelete(msg)
    if not joined:
        await send_join_prompt(ctx.bot, chat_id, u.id)
        return
    await finish_verification(ctx, u, chat_id)


async def finish_verification(ctx, u, chat_id):
    first = u.id not in store.d["verified"]
    if first:
        store.d["verified"].append(u.id)
        store.d["users"].setdefault(str(u.id), {})["verified_at"] = int(time.time())
        store.save()
        try:
            await send_welcome(ctx.bot, chat_id, u, menu_kb(u.id))
        except TelegramError:
            log.exception("welcome message failed, sending the menu only")
            await tsend(ctx.bot, chat_id, f"{E('ok')} VERIFIED! Choose an option from the menu below.", menu_kb(u.id))
    else:
        await tsend(ctx.bot, chat_id,
                    f"{E('bot')} {html.escape(BOT_NAME)}\n{LINE}\n"
                    f"{E('spark')} Welcome back! Choose an option from the menu below.\n"
                    f"{E('fire')} Powered by TANBIR YT",
                    menu_kb(u.id))


async def cmd_cancel(update, ctx):
    ctx.user_data.pop("flow", None)
    await tsend(ctx.bot, update.effective_chat.id, f"{E('cancel')} Cancelled.", menu_kb(update.effective_user.id))


async def cmd_emojiid(update, ctx):
    """Admin helper: send premium emojis with this command to get their custom emoji ids."""
    if not is_admin(update.effective_user.id):
        return
    m = update.message
    ents = [e for e in (m.entities or []) if e.type == "custom_emoji"]
    if not ents:
        await tsend(ctx.bot, m.chat_id, "Send /emojiid together with premium emojis in one message.")
        return
    await tsend(ctx.bot, m.chat_id, "\n".join(f"<code>{e.custom_emoji_id}</code>" for e in ents))


# ───────────────────────────── menu actions ─────────────────────────────
async def act_tcp(update, ctx):
    uid = update.effective_user.id
    chat_id = update.effective_chat.id
    mine = bots_of(uid)
    if paused_of(uid) and not mine and not is_admin(uid):
        await tsend(ctx.bot, chat_id,
                    f"{E('stop')} YOUR BOT IS OFF\n{LINE}\n{E('lock')} An admin turned your bot off.\n"
                    f"{E('spark')} Contact the admin to turn it on again.",
                    InlineKeyboardMarkup([[ub("CONTACT OWNER", OWNER_URL, "b_contact")]]))
        return
    if mine:
        for slot in mine:
            r = RUN[slot]
            info = r.get("info") or {"uid": r["uid"], "region": r["region"], "admin_uid": r["uid"]}
            await send_online(ctx.bot, chat_id, info, slot)
        if is_admin(uid):
            await tsend(ctx.bot, chat_id, f"{E('spark')} Want to run another bot?",
                        InlineKeyboardMarkup([[ib("NEW BOT", "newbot", "b_newbot")]]))
        else:
            await tsend(ctx.bot, chat_id,
                        f"{E('warn')} Only ONE bot per user. Press STOP on your running bot to start a new one.")
        return
    await ask_region(ctx, chat_id)


async def ask_region(ctx, chat_id):
    ctx.user_data["flow"] = {"t": "tcp", "s": "region"}
    await tsend(ctx.bot, chat_id, f"{E('region')} SELECT YOUR REGION\n{LINE}", region_kb())


async def act_add(update, ctx):
    ctx.user_data["flow"] = {"t": "add", "s": "region"}
    await tsend(ctx.bot, update.effective_chat.id,
                f"{E('region')} ADD FRIEND - SELECT YOUR REGION\n{LINE}", region_kb())


async def act_guild(update, ctx):
    ctx.user_data["flow"] = {"t": "guild", "s": "region"}
    await tsend(ctx.bot, update.effective_chat.id,
                f"{E('guild')} GUILD JOIN - SELECT YOUR REGION\n{LINE}", region_kb())


async def act_contact(update, ctx):
    await tsend(ctx.bot, update.effective_chat.id, f"{E('vip')} CONTACT THE ADMIN\n{LINE}",
                InlineKeyboardMarkup([[ub("CONTACT OWNER", OWNER_URL, "b_contact")]]))


async def act_support(update, ctx):
    await tsend(ctx.bot, update.effective_chat.id, f"{E('spark')} OUR SUPPORT CHANNEL\n{LINE}",
                InlineKeyboardMarkup([[ub("SUPPORT CHANNEL", SUPPORT_URL, "b_support")],
                                      [ub("OWNER", OWNER_URL, "b_owner")]]))


ADMIN_ITEMS = [   # (button text, emoji key, action)
    ("WELCOME EDIT", "b_welcome", "wel"), ("PREVIEW", "b_preview", "prev"),
    ("CHANNELS", "b_channels", "chan"), ("EMOJI SETTINGS", "b_emoji", "emoji"),
    ("BAN USER", "b_ban", "ban"), ("UNBAN USER", "b_unban", "unban"),
    ("ADD ADMIN", "b_addadmin", "addadm"), ("REMOVE ADMIN", "b_rmadmin", "rmadm"),
    ("BOT USERS", "b_botusers", "bots"), ("MUTED USERS", "b_muted", "muted"), ("STATS", "b_stats", "stats"),
    ("FAILED STARTS", "b_fails", "fails"), ("BACKUP", "b_backup", "backup"), ("RESTORE", "b_restore", "restore"),
    ("MENU BUTTONS", "b_settings", "menubuttons"),
    ("BROADCAST", "b_broadcast", "bc"), ("VIDEO SETTINGS", "b_wvideo", "wvid"),
]
ADMIN_KEYS = {re.sub(r"[^A-Z ]", "", t).strip(): a for t, _k, a in ADMIN_ITEMS}
ADMIN_KEYS.update({"TURN BOT ON": "power", "TURN BOT OFF": "power", "BACK": "back", "WELCOME VIDEO": "wvid"})


def admin_key(text):
    return ADMIN_KEYS.get(re.sub(r"[^A-Z ]", "", text.upper()).strip())


def bot_is_on():
    return bool(store.d.get("bot_on", True))


def admin_reply_kb():
    btns = [kb(t, k) for t, k, _a in ADMIN_ITEMS]
    btns.append(kb("TURN BOT OFF", "b_power", "danger") if bot_is_on() else kb("TURN BOT ON", "b_power", "success"))
    rows = [btns[i:i + 2] for i in range(0, len(btns), 2)]
    rows.append([kb("BACK", "b_back")])
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)


MAIN_MENU_LABELS = {
    "tcp": "TCP BOT",
    "add": "ADD FRIEND",
    "guild": "GUILD JOIN",
    "contact": "CONTACT ADMIN",
    "support": "SUPPORT CHANNEL",
}

def menu_button_enabled(action):
    return bool(store.d.get("menu_buttons", {}).get(action, True))


MENU_BUTTON_ICON = {"tcp": "b_tcp", "add": "b_add", "guild": "b_guild", "contact": "b_contact", "support": "b_support"}


def menu_buttons_kb():
    """One coloured button per main-menu feature: green = ON, red = OFF."""
    rows = []
    for action, label in MAIN_MENU_LABELS.items():
        on = menu_button_enabled(action)
        mark = "🟢 ON" if on else "🔴 OFF"
        rows.append([ib(f"{label}  •  {mark}", f"adm:menutoggle:{action}", MENU_BUTTON_ICON[action],
                        "success" if on else "danger")])
    rows.append([ib("BACK TO ADMIN PANEL", "adm:menuback", "b_back")])
    return InlineKeyboardMarkup(rows)


async def act_admin(update, ctx):
    if not is_admin(update.effective_user.id):
        return
    status = f"{E('online')} ON" if bot_is_on() else f"{E('stop')} OFF"
    await tsend(ctx.bot, update.effective_chat.id,
                f"{E('vip')} ADMIN PANEL\n{LINE}\n{E('power')} Bot status ➜ {status}\n"
                f"{E('spark')} Choose an option from the keyboard below.", admin_reply_kb())


def support_markup():
    return InlineKeyboardMarkup([[ub("CONTACT ADMIN", OWNER_URL, "b_contact"),
                                  ub("SUPPORT CHANNEL", SUPPORT_URL, "b_support")]])


def feature_off_text():
    return (f"{E('stop')} FEATURE TEMPORARILY OFF\n{LINE}\n"
            f"{E('lock')} This menu is currently turned off.\n"
            f"{E('clock')} Please wait until the admin turns it back ON.\n{LINE}\n"
            f"{E('spark')} You can use it again as soon as it is enabled.")


async def bot_off_notice(bot, chat_id):
    await tsend(bot, chat_id,
                f"{E('stop')} BOT IS TEMPORARILY OFF\n{LINE}\n"
                f"{E('lock')} This feature is unavailable right now.\n"
                f"{E('clock')} Please wait until the admin turns the bot back ON.\n{LINE}\n"
                f"{E('b_contact')} CONTACT ADMIN and {E('b_support')} SUPPORT CHANNEL still work.",
                support_markup())


OFF_ALLOWED = ("contact", "support")       # still answered while the bot is switched OFF (admins: everything)
ACTIONS = {"tcp": act_tcp, "add": act_add, "guild": act_guild, "contact": act_contact, "support": act_support, "admin": act_admin}


# ───────────────────────────── text router + flows ─────────────────────────────
async def on_text(update, ctx):
    m = update.message
    if not m or not m.text:
        return
    text = m.text.strip()
    act = menu_key(text)
    u = update.effective_user
    # Bot OFF: normal users still get CONTACT ADMIN / SUPPORT CHANNEL. Admins are never limited.
    if act in OFF_ALLOWED and not bot_is_on() and not is_admin(u.id) and not is_banned(u.id):
        register_user(u)
        ctx.user_data.pop("flow", None)
        await ACTIONS[act](update, ctx)
        return
    if not await gate(update, ctx):
        return
    if act:
        ctx.user_data.pop("flow", None)
        if not menu_button_enabled(act) and not is_admin(u.id):
            await tsend(ctx.bot, m.chat_id, feature_off_text(), support_markup())
            return
        await ACTIONS[act](update, ctx)
        return
    if is_admin(update.effective_user.id):
        aact = admin_key(text)
        if aact:
            ctx.user_data.pop("flow", None)
            await admin_action(ctx, aact, m.chat_id, update.effective_user)
            return
    flow = ctx.user_data.get("flow")
    if not flow:
        await tsend(ctx.bot, m.chat_id, f"{E('spark')} Choose an option from the menu below.",
                    menu_kb(update.effective_user.id))
        return
    if flow["t"] == "tcp":
        await flow_tcp(update, ctx, flow, text)
    elif flow["t"] == "add":
        await flow_add(update, ctx, flow, text)
    elif flow["t"] == "guild":
        await flow_guild(update, ctx, flow, text)
    elif flow["t"].startswith("adm_"):
        await flow_admin(update, ctx, flow, text)


def valid_uid(s):
    return s.isdigit() and 6 <= len(s) <= 14 and set(s) != {"0"}


def valid_password(s):
    return 4 <= len(s) <= 128 and "\n" not in s and "\r" not in s and "\x00" not in s


async def flow_tcp(update, ctx, flow, text):
    m, chat_id, uid = update.message, update.effective_chat.id, update.effective_user.id
    if flow["s"] == "region":
        await tsend(ctx.bot, chat_id, "Select a region using the buttons above.")
    elif flow["s"] == "uid":
        if not valid_uid(text):
            await tsend(ctx.bot, chat_id, f"{E('warn')} UID must be numbers only. Try again:")
            return
        flow.update(uid=text, s="pw")
        await tsend(ctx.bot, chat_id, f"{E('lock')} NOW ENTER THE GUEST ACCOUNT PASSWORD:")
    elif flow["s"] == "pw":
        await tdelete(m)                                # remove the password from the chat
        if not valid_password(text):
            await tsend(ctx.bot, chat_id, f"{E('warn')} That password is not valid. Enter it again:")
            return
        flow.update(pw=text, s="admin")
        await tsend(ctx.bot, chat_id,
                    f"{E('vip')} NOW ENTER THE ADMIN UID:\n(the game UID that will control this bot in-game)")
    elif flow["s"] == "admin":
        if not valid_uid(text):
            await tsend(ctx.bot, chat_id, f"{E('warn')} Admin UID must be numbers only. Try again:")
            return
        ctx.user_data.pop("flow", None)
        if not is_admin(uid):
            if bots_of(uid) or paused_of(uid):
                await tsend(ctx.bot, chat_id, f"{E('warn')} You already have a bot.")
                return
            total = sum(1 for r in RUN.values() if not is_admin(r["owner"]) and r["proc"].poll() is None)
            if MAX_TOTAL_BOTS and total >= MAX_TOTAL_BOTS:
                await tsend(ctx.bot, chat_id, f"{E('warn')} Server is full right now. Try again later.")
                return
        slot = slot_name(uid, flow["uid"])
        if slot in _starting:
            await tsend(ctx.bot, chat_id, f"{E('load')} Your bot is already starting, please wait...")
            return
        _starting.add(slot)
        try:
            msg, (ok, info) = await run_with_loading(
                ctx.bot, chat_id, "LOGGING IN & STARTING BOT",
                start_bot(uid, chat_id, flow["uid"], flow["pw"], flow["region"], text), 3.0)
        finally:
            _starting.discard(slot)
        if ok:
            await send_online(ctx.bot, chat_id, info, slot, replace=msg)
        else:
            await tedit(msg, fail_text(str(info) if is_admin(uid) else None))
            record_failure(update.effective_user, flow["uid"], flow["region"], info)


async def flow_add(update, ctx, flow, text):
    m, chat_id, uid = update.message, update.effective_chat.id, update.effective_user.id
    if flow["s"] == "region":
        await tsend(ctx.bot, chat_id, "Select a region using the buttons above.")
    elif flow["s"] == "uid":
        if not valid_uid(text):
            await tsend(ctx.bot, chat_id, f"{E('warn')} UID must be numbers only. Try again:")
            return
        flow.update(guest=text, s="pw")
        await tsend(ctx.bot, chat_id, f"{E('lock')} ENTER THE GUEST ACCOUNT PASSWORD:")
    elif flow["s"] == "pw":
        await tdelete(m)
        if not valid_password(text):
            await tsend(ctx.bot, chat_id, f"{E('warn')} That password is not valid. Enter it again:")
            return
        flow.update(pw=text, s="target")
        await tsend(ctx.bot, chat_id, f"{E('user')} ENTER THE UID YOU WANT TO SEND A FRIEND REQUEST TO:")
    elif flow["s"] == "target":
        if not valid_uid(text):
            await tsend(ctx.bot, chat_id, f"{E('warn')} UID must be numbers only. Try again:")
            return
        ctx.user_data.pop("flow", None)
        wait = 20 - (time.time() - _add_last.get(uid, 0))
        if wait > 0 and not is_admin(uid):
            await tsend(ctx.bot, chat_id, f"{E('timer')} Please wait {int(wait)} seconds and try again.")
            return
        _add_last[uid] = time.time()
        region = flow.get("region", DEFAULT_REGION)
        try:
            msg, (ok, info) = await run_with_loading(
                ctx.bot, chat_id, "SENDING FRIEND REQUEST",
                add_friend_job(flow["guest"], flow["pw"], text, region), 3.0)
        except asyncio.TimeoutError:
            await tsend(ctx.bot, chat_id, f"{E('timer')} REQUEST TIMED OUT\n{LINE}\nPlease try again in a moment.")
            return
        except Exception:
            log.exception("add friend failed")
            await tsend(ctx.bot, chat_id, f"{E('warn')} REQUEST FAILED\n{LINE}\nSomething went wrong. Please try again.")
            return
        flow.clear()
        if ok:
            await tedit(msg, f"{E('ok')} FRIEND REQUEST SENT {E('spark')}\n{LINE}\n"
                             f"{E('id')} Target UID ➜ <code>{html.escape(text)}</code>\n"
                             f"{E('heart')} Thank you for using TANBIR YT")
        elif info == "login":
            await tedit(msg, f"{E('lock')} LOGIN FAILED\n{LINE}\n{E('warn')} Please check the guest UID and password, then try again.")
        else:
            await tedit(msg, f"{E('warn')} REQUEST NOT SENT\n{LINE}\nPlease try again in a moment.")


def channels_panel():
    chans = channels()
    lines = [f"{E('chan')} FORCE-JOIN CHANNELS\n{LINE}"]
    if chans:
        for i, (url, chat) in enumerate(chans, 1):
            lines.append(f"{i}. {html.escape(channel_label(url, chat))}")
        lines.append(f"{LINE}\nUsers must join ALL of these to use the bot.")
    else:
        lines.append("No channels set. Everyone can use the bot without joining.")
    rows = [[ib(f"REMOVE {channel_label(url, chat)}"[:60], f"adm:chdel:{i}", "b_chdel")]
            for i, (url, chat) in enumerate(chans)]
    rows.append([ib("ADD PUBLIC CHANNEL", "adm:chpub", "b_chadd")])
    rows.append([ib("ADD PRIVATE CHANNEL", "adm:chpriv", "b_chadd")])
    return "\n".join(lines), InlineKeyboardMarkup(rows)


async def add_channel(ctx, chat_id, url, chat):
    """Saves a force-join channel, tells the admin, and shows the updated list."""
    if any(str(c) == str(chat) for _u, c in channels()):
        await tsend(ctx.bot, chat_id, f"{E('warn')} That channel is already in the list.")
        return
    store.d["channels"].append({"url": url, "chat": chat})
    store.save()
    _member_ok.clear()                           # everyone must re-check against the new list
    note = ""
    try:
        await ctx.bot.get_chat(chat)
    except TelegramError:
        note = f"\n{E('warn')} The bot cannot see this channel yet. Make the bot an ADMIN there."
    await tsend(ctx.bot, chat_id, f"{E('ok')} CHANNEL ADDED{note}")
    text_, mk = channels_panel()
    await tsend(ctx.bot, chat_id, text_, mk)


async def flow_guild(update, ctx, flow, text):
    m, chat_id, uid = update.message, update.effective_chat.id, update.effective_user.id
    if flow["s"] == "region":
        await tsend(ctx.bot, chat_id, "Select a region using the buttons above.")
    elif flow["s"] == "uid":
        if not valid_uid(text):
            await tsend(ctx.bot, chat_id, f"{E('warn')} UID must be numbers only. Try again:")
            return
        flow.update(guest=text, s="pw")
        await tsend(ctx.bot, chat_id, f"{E('lock')} ENTER THE GUEST ACCOUNT PASSWORD:")
    elif flow["s"] == "pw":
        await tdelete(m)
        if not valid_password(text):
            await tsend(ctx.bot, chat_id, f"{E('warn')} That password is not valid. Enter it again:")
            return
        flow.update(pw=text, s="clan")
        await tsend(ctx.bot, chat_id, f"{E('guild')} ENTER THE GUILD ID YOU WANT TO JOIN:")
    elif flow["s"] == "clan":
        if not (text.isdigit() and 3 <= len(text) <= 15 and set(text) != {"0"}):
            await tsend(ctx.bot, chat_id, f"{E('warn')} The Guild ID must be numbers only. Try again:")
            return
        ctx.user_data.pop("flow", None)
        wait = 20 - (time.time() - _guild_last.get(uid, 0))
        if wait > 0 and not is_admin(uid):
            await tsend(ctx.bot, chat_id, f"{E('timer')} Please wait {int(wait)} seconds and try again.")
            return
        _guild_last[uid] = time.time()
        try:
            msg, (ok, reason) = await run_with_loading(
                ctx.bot, chat_id, "SENDING GUILD JOIN REQUEST",
                guild_join_job(flow["guest"], flow["pw"], text, flow["region"]), 3.0)
        except asyncio.TimeoutError:
            await tsend(ctx.bot, chat_id, f"{E('timer')} REQUEST TIMED OUT\n{LINE}\nThe game did not answer in time. Please try again.")
            return
        except Exception:
            log.exception("guild join failed")
            await tsend(ctx.bot, chat_id, f"{E('warn')} GUILD JOIN FAILED\n{LINE}\nSomething went wrong. Please try again.")
            return
        if ok:
            await tedit(msg, f"{E('ok')} GUILD REQUEST SENT {E('spark')}\n{LINE}\n"
                             f"{E('guild')} Guild ID ➜ <code>{html.escape(text)}</code>\n"
                             f"{E('id')} Account UID ➜ <code>{html.escape(flow['guest'])}</code>\n"
                             f"{E('region')} Region ➜ {html.escape(flow['region'])}\n{LINE}\n"
                             f"{E('rocket')} Your join request was delivered. Wait for the guild leader to accept it.\n"
                             f"{E('heart')} Thank you for using TANBIR YT")
        else:
            await tedit(msg, f"{E('lock')} GUILD JOIN FAILED\n{LINE}\n"
                             f"{E('guild')} Guild ID ➜ <code>{html.escape(text)}</code>\n"
                             f"{E('warn')} Reason ➜ {html.escape(str(reason))}\n{LINE}\n"
                             f"{E('spark')} Fix it and try again from GUILD JOIN.")


async def flow_admin(update, ctx, flow, text):
    m, chat_id, uid = update.message, update.effective_chat.id, update.effective_user.id
    if not is_admin(uid):
        ctx.user_data.pop("flow", None)
        return
    t = flow["t"]
    if t == "adm_bc":
        await capture_broadcast(ctx, update)
        return
    if t == "adm_wvid":
        await tsend(ctx.bot, chat_id, f"{E('warn')} Please send a VIDEO or GIF file. (/cancel to stop)")
        return
    if t == "adm_chpub":
        parsed, err = parse_public(text)
        if err:
            await tsend(ctx.bot, chat_id, f"{E('warn')} {html.escape(err)}\n(/cancel to stop)")
            return
        ctx.user_data.pop("flow", None)
        await add_channel(ctx, chat_id, parsed[0], parsed[1])
        return
    if t == "adm_chpriv":
        if flow.get("s", "link") == "link":
            url, err = parse_private_link(text)
            if err:
                await tsend(ctx.bot, chat_id, f"{E('warn')} {html.escape(err)}\n(/cancel to stop)")
                return
            flow.update(url=url, s="id")
            await tsend(ctx.bot, chat_id,
                        f"{E('ok')} Link saved.\n{LINE}\n{E('id')} NOW SEND THE CHANNEL ID\n"
                        f"Example: <code>-1001234567890</code>")
            return
        cid, err = parse_chat_id(text)
        if err:
            await tsend(ctx.bot, chat_id, f"{E('warn')} {html.escape(err)}\n(/cancel to stop)")
            return
        ctx.user_data.pop("flow", None)
        await add_channel(ctx, chat_id, flow["url"], cid)
        return
    if t == "adm_emoji":
        n = apply_emoji_edit(m)
        if not n:
            await tsend(ctx.bot, chat_id, f"{E('warn')} No emoji lines found. Copy the template, change the "
                                          f"emojis and send it again. (/cancel to stop)")
            return
        ctx.user_data.pop("flow", None)
        await tsend(ctx.bot, chat_id, f"{E('ok')} {n} EMOJIS SAVED. Preview:")
        await tsend(ctx.bot, chat_id, emoji_template(), admin_reply_kb())
        return
    if t == "adm_wel":
        ctx.user_data.pop("flow", None)
        store.d["welcome"] = m.text_html            # keeps bold/links and premium emoji
        store.save()
        try:
            await tsend(ctx.bot, chat_id, f"{E('ok')} WELCOME MESSAGE SAVED. Preview:")
            await send_welcome(ctx.bot, chat_id, update.effective_user)
        except TelegramError as e:
            store.d["welcome"] = None
            store.save()
            await tsend(ctx.bot, chat_id, f"{E('stop')} That message cannot be sent, default restored: "
                                          f"<code>{html.escape(str(e))}</code>")
        return
    ids = re.findall(r"\d+", text)
    if not ids:
        await tsend(ctx.bot, chat_id, "Send a valid Telegram User ID (numbers only):")
        return
    target = int(ids[0])
    ctx.user_data.pop("flow", None)
    d = store.d
    if t == "adm_ban":
        if is_admin(target):
            await tsend(ctx.bot, chat_id, "An admin cannot be banned.")
            return
        if target not in d["banned"]:
            d["banned"].append(target)
        n = await pause_user_bots(target, "ban")
        store.save()
        await tsend(ctx.bot, chat_id, f"{E('ban')} <code>{target}</code> is banned"
                                      f"{f' ({n} running bot(s) switched OFF, kept for later)' if n else ''}.")
    elif t == "adm_unban":
        if target in d["banned"]:
            d["banned"].remove(target)
        d["mutes"].pop(str(target), None)            # unban also lifts a spam mute
        store.save()
        n = await resume_user_bots(target, ("ban", "mute"))
        await tsend(ctx.bot, chat_id, f"{E('ok')} <code>{target}</code> is unbanned and unmuted"
                                      f"{f' ({n} bot(s) started again)' if n else ''}.")
        if n:
            try:
                await tsend(ctx.bot, target, f"{E('online')} YOUR BOT IS ON AGAIN\n{LINE}\n"
                                             f"{E('ok')} Your ban was lifted and your {n} bot(s) are running again.")
            except TelegramError:
                pass
    elif t == "adm_addadm":
        if target not in d["admins"]:
            d["admins"].append(target)
        store.save()
        await tsend(ctx.bot, chat_id, f"{E('ok')} <code>{target}</code> is now an admin.")
    elif t == "adm_rmadm":
        if target in ENV_ADMINS:
            await tsend(ctx.bot, chat_id, "The main (ENV) admin cannot be removed.")
            return
        if target in d["admins"]:
            d["admins"].remove(target)
        store.save()
        await tsend(ctx.bot, chat_id, f"{E('ok')} <code>{target}</code> was removed from admins.")


# ───────────────────────────── callbacks ─────────────────────────────
async def on_callback(update, ctx):
    q = update.callback_query
    data = q.data or ""
    u = update.effective_user
    if update.effective_chat is not None and update.effective_chat.type != "private":
        await q.answer()                      # the bot never talks in groups / channels
        return
    chat_id = q.message.chat_id if q.message else u.id

    if is_banned(u.id):
        await q.answer("You are banned.", show_alert=True)
        return
    if not bot_is_on() and not is_admin(u.id):
        await q.answer("The bot is turned OFF right now. Try again later.", show_alert=True)
        return

    if data == "verify":
        joined = True if is_admin(u.id) else await check_channels(ctx.bot, u.id, force=True)
        if not joined:
            await q.answer("Verification failed - join all channels first!", show_alert=True)
            if q.message:
                try:
                    await tedit(q.message,
                                f"{E('lock')} VERIFICATION FAILED\n{LINE}\n"
                                f"{E('stop')} You have not joined all the required channels.\n"
                                f"{E('warn')} Channels still missing: {_missing.get(u.id, 0)}\n{LINE}\n"
                                f"{E('spark')} Join every channel, then press VERIFY again.",
                                join_markup())
                except TelegramError:
                    pass
            return
        await q.answer("Verified!")
        register_user(u)
        if q.message:
            await tdelete(q.message)
        try:
            msg, _ = await run_with_loading(ctx.bot, chat_id, "VERIFYING", asyncio.sleep(0.1), 2.0)
            await tdelete(msg)
        except TelegramError:
            pass
        await finish_verification(ctx, u, chat_id)
        return

    # everything below needs a verified user
    if not is_admin(u.id) and not await check_channels(ctx.bot, u.id):
        await q.answer("Join all channels first.", show_alert=True)
        await send_join_prompt(ctx.bot, chat_id, u.id)
        return

    if data == "cancel":
        ctx.user_data.pop("flow", None)
        ctx.user_data.pop("bc", None)
        await q.answer("Cancelled")
        await tdelete(q.message)
    elif data.startswith("reg:"):
        flow = ctx.user_data.get("flow")
        if not flow or flow.get("t") not in ("tcp", "add", "guild"):
            await q.answer("Press the menu button again.", show_alert=True)
            return
        region = data[4:]
        if region not in REGIONS:
            await q.answer()
            return
        flow.update(region=region, s="uid")
        store.d["users"].setdefault(str(u.id), {})["region"] = region
        store.save()
        await q.answer(region)
        if flow.get("t") in ("add", "guild"):
            await tedit(q.message, f"{E('ok')} Region ➜ {region}\n{LINE}\n{E('user')} ENTER THE GUEST ACCOUNT UID:")
        else:
            await tedit(q.message, f"{E('ok')} Region ➜ {region}\n{LINE}\n{E('id')} ENTER UID:")
    elif data == "newbot":
        if not is_admin(u.id):
            await q.answer()
            return
        await q.answer()
        await ask_region(ctx, chat_id)
    elif data.startswith("stop:"):
        slot = data[5:]
        r = RUN.get(slot)
        if not r or (r["owner"] != u.id and not is_admin(u.id)):
            await q.answer("Bot not found.", show_alert=True)
            return
        await stop_bot(slot)
        await q.answer("Bot stopped.", show_alert=True)
        await tsend(ctx.bot, chat_id,
                    f"{E('stop')} BOT STOPPED\n{LINE}\n{E('lock')} Your saved password was deleted.\n"
                    f"{E('spark')} Press TCP BOT to start again anytime.")
    elif data.startswith("adm:"):
        if not is_admin(u.id):
            await q.answer("Admin only", show_alert=True)
            return
        await admin_callback(q, ctx, data[4:], chat_id, u)
    else:
        await q.answer()


ADMIN_PROMPTS = {
    "ban": ("adm_ban", "Send the Telegram User ID to BAN:"),
    "unban": ("adm_unban", "Send the Telegram User ID to UNBAN:"),
    "addadm": ("adm_addadm", "Send the Telegram User ID to make ADMIN:"),
    "rmadm": ("adm_rmadm", "Send the Telegram User ID to REMOVE from admins:"),
}


async def admin_callback(q, ctx, act, chat_id, u):
    await q.answer()
    await admin_action(ctx, act, chat_id, u)


async def admin_action(ctx, act, chat_id, u):
    if act == "menubuttons":
        await tsend(ctx.bot, chat_id,
                    f"{E('settings')} MAIN MENU BUTTON CONTROL\n{LINE}\n"
                    f"{E('spark')} Tap a button to switch that feature ON or OFF.\n"
                    f"{E('lock')} OFF features stay visible, but users get a notice instead.\n"
                    f"{E('b_contact')} CONTACT ADMIN and {E('b_support')} SUPPORT CHANNEL always work "
                    f"while the whole bot is OFF.",
                    menu_buttons_kb())
    elif act.startswith("menutoggle:"):
        target = act.split(":", 1)[1]
        if target not in MAIN_MENU_LABELS:
            return
        settings = store.d.setdefault("menu_buttons", {})
        settings[target] = not menu_button_enabled(target)
        store.save()
        state = "ON 🟢" if settings[target] else "OFF 🔴"
        await tsend(ctx.bot, chat_id,
                    f"{E('ok')} MENU BUTTON UPDATED\n{LINE}\n"
                    f"{E('settings')} {html.escape(MAIN_MENU_LABELS[target])} ➜ {state}",
                    menu_buttons_kb())
    elif act == "menuback":
        await tsend(ctx.bot, chat_id, f"{E('vip')} ADMIN PANEL\n{LINE}\n{E('spark')} Choose an option below.",
                    admin_reply_kb())
    elif act == "back":
        ctx.user_data.pop("flow", None)
        await tsend(ctx.bot, chat_id, f"{E('bot')} MAIN MENU\n{LINE}\n{E('spark')} Choose an option below.",
                    menu_kb(u.id))
    elif act == "power":
        store.d["bot_on"] = not bot_is_on()
        store.save()
        # every user is told automatically, both when the bot goes OFF and when it comes back ON
        spawn_task(notify_all(ctx.bot, status_text(bot_is_on()), markup=None if bot_is_on() else support_markup()))
        if bot_is_on():
            txt = (f"{E('online')} BOT IS NOW ON\n{LINE}\n{E('ok')} Everyone can use the bot again.\n"
                   f"{E('bc')} All users are being notified automatically.")
        else:
            txt = (f"{E('stop')} BOT IS NOW OFF\n{LINE}\n"
                   f"{E('lock')} Users cannot use the bot until you turn it ON.\n"
                   f"{E('b_contact')} CONTACT ADMIN and {E('b_support')} SUPPORT CHANNEL still work for users.\n"
                   f"{E('vip')} Admins have no limits. Running game bots stay online.\n"
                   f"{E('bc')} All users are being notified automatically.")
        await tsend(ctx.bot, chat_id, txt, admin_reply_kb())
    elif act == "wvid":
        names = {"default": "Default video", "custom": "Your custom video", "none": "No video"}
        w = names[(store.d.get("welcome_video") or {}).get("mode", "default")]
        o = names[(store.d.get("online_video") or {}).get("mode", "default")]
        await tsend(ctx.bot, chat_id,
                    f"{E('edit')} VIDEO SETTINGS\n{LINE}\n"
                    f"{E('party')} Welcome message video ➜ {w}\n"
                    f"{E('online')} Bot online video ➜ {o}\n{LINE}\n"
                    f"{E('spark')} The welcome video goes with the welcome message.\n"
                    f"The bot online video goes with the BOT ACTIVATED card.",
                    InlineKeyboardMarkup([
                        [ib("WELCOME: SET NEW", "adm:wvset", "b_chadd")],
                        [ib("WELCOME: REMOVE", "adm:wvdel", "b_chdel"), ib("WELCOME: DEFAULT", "adm:wvdef", "b_reset", "primary")],
                        [ib("ONLINE: SET NEW", "adm:ovset", "b_chadd")],
                        [ib("ONLINE: REMOVE", "adm:ovdel", "b_chdel"), ib("ONLINE: DEFAULT", "adm:ovdef", "b_reset", "primary")]]))
    elif act in ("wvset", "ovset"):
        which = "welcome" if act == "wvset" else "online"
        ctx.user_data["flow"] = {"t": "adm_wvid", "which": which}
        await tsend(ctx.bot, chat_id,
                    f"{E('edit')} SEND THE VIDEO (or GIF) for the {'WELCOME message' if which == 'welcome' else 'BOT ONLINE card'}.\n(/cancel to stop)")
    elif act in ("wvdel", "ovdel", "wvdef", "ovdef"):
        key = "welcome_video" if act.startswith("wv") else "online_video"
        store.d[key] = {"mode": "none" if act.endswith("del") else "default"}
        store.save()
        what = "Welcome video" if key == "welcome_video" else "Bot online video"
        await tsend(ctx.bot, chat_id, f"{E('ok')} {what} " + ("removed. It is sent without a video." if act.endswith("del")
                                                              else "is back to the default one."))
    elif act == "bc":
        ctx.user_data["flow"] = {"t": "adm_bc"}
        await tsend(ctx.bot, chat_id,
                    f"{E('bc')} BROADCAST\n{LINE}\n"
                    f"Send the message you want to deliver to ALL bot users.\n"
                    f"{E('spark')} Text, links, photo, video, voice, audio, file, sticker - anything works.\n"
                    f"(/cancel to stop)")
    elif act == "bcgo":
        pending = ctx.user_data.pop("bc", None)
        ctx.user_data.pop("flow", None)
        if not pending:
            await tsend(ctx.bot, chat_id, f"{E('warn')} Nothing to send. Press BROADCAST again.")
            return
        spawn_task(run_broadcast(ctx.bot, chat_id, pending[0], pending[1]))
    elif act.startswith(("boff:", "bon:", "bdel:")):
        kind, slot = act.split(":", 1)
        info = store.d["bots"].get(slot) or ({"owner": RUN[slot]["owner"]} if slot in RUN else None)
        if not info:
            await tsend(ctx.bot, chat_id, f"{E('warn')} Bot not found (list changed). Open BOT USERS again.")
            return
        who = owner_name(info["owner"])
        if kind == "boff":
            await pause_bot(slot)
            await tsend(ctx.bot, chat_id, f"{E('stop')} {html.escape(who)}'s bot is now OFF.")
            note = f"{E('stop')} YOUR BOT WAS TURNED OFF\n{LINE}\n{E('lock')} An admin turned your bot off."
        elif kind == "bon":
            ok = await unpause_bot(slot)
            if not ok:
                await tsend(ctx.bot, chat_id, f"{E('warn')} Could not turn it on (saved details missing).")
                return
            await tsend(ctx.bot, chat_id, f"{E('online')} {html.escape(who)}'s bot is now ON.")
            note = f"{E('online')} YOUR BOT IS ON AGAIN\n{LINE}\n{E('ok')} An admin turned your bot on."
        else:
            await stop_bot(slot)
            await tsend(ctx.bot, chat_id, f"{E('ok')} {html.escape(who)}'s bot was deleted (saved password wiped).")
            note = f"{E('stop')} YOUR BOT WAS REMOVED\n{LINE}\n{E('lock')} An admin removed your bot."
        try:
            await tsend(ctx.bot, int(info["owner"]), note)
        except (TelegramError, ValueError):
            pass
    elif act == "backup":
        store.save()
        save_emoji()
        sent = 0
        for path, name in ((EMOJI_FILE, "emoji_settings.json"), (store.path, "tg_data.json")):
            try:
                await ctx.bot.send_document(chat_id, document=Path(path).read_bytes(), filename=name,
                                            caption=f"{name} - keep it in the project folder next to telegram_bot.py")
                sent += 1
            except (OSError, TelegramError):
                log.exception("backup of %s failed", name)
        await tsend(ctx.bot, chat_id,
                    f"{E('ok')} BACKUP SENT ({sent} files)\n{LINE}\n"
                    f"{E('spark')} emoji_settings.json = your premium emojis\n"
                    f"{E('user')} tg_data.json = all users, channels, welcome message\n"
                    f"{E('lock')} Put them next to telegram_bot.py on a new server (or use RESTORE).")
    elif act == "restore":
        ctx.user_data["flow"] = {"t": "adm_restore"}
        await tsend(ctx.bot, chat_id,
                    f"{E('edit')} RESTORE\n{LINE}\nSend the file <code>emoji_settings.json</code> or <code>tg_data.json</code> "
                    f"you downloaded with BACKUP.\n(/cancel to stop)")
    elif act == "fails":
        await show_failures(ctx, chat_id)
    elif act == "fclear":
        store.d["fails"] = []
        store.save()
        await tsend(ctx.bot, chat_id, f"{E('ok')} The failed-starts list was cleared.")
    elif act == "muted":
        await show_muted(ctx, chat_id)
    elif act.startswith("unm:") or act == "unmall":
        targets = [int(act[4:])] if act.startswith("unm:") else \
            [int(k) for k, t_ in store.d["mutes"].items() if t_ > time.time()]
        for target in targets:
            if str(target) in store.d["mutes"]:
                await release_mute(ctx.bot, target)         # also switches their bots back on + tells them
        await tsend(ctx.bot, chat_id, f"{E('ok')} {len(targets)} user(s) unmuted.")
        await show_muted(ctx, chat_id)
    elif act in ADMIN_PROMPTS:
        t, prompt = ADMIN_PROMPTS[act]
        ctx.user_data["flow"] = {"t": t}
        await tsend(ctx.bot, chat_id, f"{E('id')} {prompt}\n(/cancel to stop)")
    elif act == "chan":
        ctx.user_data.pop("flow", None)
        text, mk = channels_panel()
        await tsend(ctx.bot, chat_id, text, mk)
    elif act == "chpub":
        ctx.user_data["flow"] = {"t": "adm_chpub"}
        await tsend(ctx.bot, chat_id,
                    f"{E('chan')} ADD PUBLIC CHANNEL\n{LINE}\n"
                    "Send the channel link or @username:\n<code>https://t.me/YourChannel</code>\n\n"
                    "The bot must be an ADMIN in the channel.\n(/cancel to stop)")
    elif act == "chpriv":
        ctx.user_data["flow"] = {"t": "adm_chpriv", "s": "link"}
        await tsend(ctx.bot, chat_id,
                    f"{E('lock')} ADD PRIVATE CHANNEL\n{LINE}\n"
                    "Step 1: send the channel INVITE link:\n<code>https://t.me/+AbCdEfGh</code>\n\n"
                    "Step 2: I will ask for the channel ID.\nThe bot must be an ADMIN in the channel.\n(/cancel to stop)")
    elif act.startswith("chdel:"):
        try:
            idx = int(act.split(":", 1)[1])
            removed = store.d["channels"].pop(idx)
        except (ValueError, IndexError):
            await tsend(ctx.bot, chat_id, f"{E('warn')} Channel not found (the list changed). Open CHANNELS again.")
            return
        store.save()
        _member_ok.clear()
        _channel_errors.pop(str(removed.get("chat")), None)
        await tsend(ctx.bot, chat_id, f"{E('ok')} CHANNEL REMOVED")
        text, mk = channels_panel()
        await tsend(ctx.bot, chat_id, text, mk)
    elif act == "wel":
        ctx.user_data["flow"] = {"t": "adm_wel"}
        await tsend(ctx.bot, chat_id,
                    f"{E('edit')} SEND THE NEW WELCOME MESSAGE (premium emoji, bold and links are kept).\n\n"
                    "Placeholders you can use:\n<code>{first} {last} {name} {id} {username} {mention} {chatname} {botname} {owner}</code>\n"
                    "(/cancel to stop)")
    elif act == "emoji":
        ctx.user_data["flow"] = {"t": "adm_emoji"}
        await tsend(ctx.bot, chat_id,
                    f"{E('edit')} EMOJI SETTINGS\n\n"
                    "Copy the message below, replace the emoji on each line with your premium emoji, "
                    "then send the whole message back. It is applied everywhere automatically.\n\n"
                    "Lines starting with b_ are BUTTON emojis (shown as an icon before the button text). "
                    "The other lines are used inside message text.\n"
                    "Do not change the names (ok, fire, b_stop ...). Lines you leave as they are stay the same.\n"
                    "(/cancel to stop)")
        await tsend(ctx.bot, chat_id, emoji_template(),
                    InlineKeyboardMarkup([[ib("RESET DEFAULT", "adm:emojireset", "b_reset", "primary")]]), bold=False)
    elif act == "emojireset":
        store.d["emoji"] = {}
        store.save()
        save_emoji()
        ctx.user_data.pop("flow", None)
        await tsend(ctx.bot, chat_id, f"{E('ok')} All emojis are back to default.")
    elif act == "prev":
        await send_welcome(ctx.bot, chat_id, u)
    elif act == "stats":
        d = store.d
        running = sum(1 for s in RUN if alive(s))
        muted = sum(1 for t in d["mutes"].values() if t > time.time())
        errs = "\n".join(f"• {html.escape(v)}" for v in _channel_errors.values())
        await tsend(ctx.bot, chat_id,
                    f"{E('stats')} STATS\n{LINE}\nUsers: {len(d['users'])}\nVerified: {len(d['verified'])}\n"
                    f"Bot status: {'ON' if bot_is_on() else 'OFF'}\n"
                    f"Banned: {len(d['banned'])}\nMuted now: {muted}\n"
                    f"Admins: {len(ENV_ADMINS | set(d['admins']))}\nChannels: {len(channels())}\n"
                    f"Running bots: {running}"
                    + (f"\n\n{E('warn')} CHANNEL CHECK PROBLEMS (make the bot an admin there):\n{errs}" if errs else ""),
                    InlineKeyboardMarkup([[ib("BOT USERS", "adm:bots", "b_botusers")]]))
    elif act == "bots":
        await show_bot_users(ctx, chat_id)



def status_text(online):
    if online:
        return (f"{E('online')} BOT IS NOW ONLINE\n{LINE}\n{E('ok')} All features are available again.\n"
                f"{E('rocket')} Press /start to continue.")
    return (f"{E('stop')} FEATURE TEMPORARILY OFF\n{LINE}\n"
            f"{E('lock')} The bot is currently turned off.\n"
            f"{E('clock')} Please wait until the admin turns it back ON.\n{LINE}\n"
            f"{E('spark')} You will get a message here as soon as it is back online.\n"
            f"{E('b_contact')} CONTACT ADMIN and {E('b_support')} SUPPORT CHANNEL still work.")


async def notify_all(bot, text, limit_seconds=600, markup=None):
    """Sends a status message to every (not banned) user, ~25 per second."""
    targets = [int(k) for k in store.d["users"] if int(k) not in store.d["banned"]]

    async def one(uid):
        try:
            await tsend(bot, uid, text, markup)
        except TelegramError:
            pass

    started = time.time()
    for i in range(0, len(targets), 25):
        if time.time() - started > limit_seconds:
            break
        await asyncio.gather(*(one(u) for u in targets[i:i + 25]))
        await asyncio.sleep(1.0)


async def show_failures(ctx, chat_id):
    fails = store.d.get("fails", [])
    if not fails:
        await tsend(ctx.bot, chat_id, f"{E('ok')} FAILED STARTS\n{LINE}\n{E('ok')} No bot has failed to start.")
        return
    now = time.time()
    last_day = sum(1 for f in fails if now - f["t"] < 86400)
    lines = [f"{E('warn')} FAILED STARTS: {len(fails)}\n{LINE}\n{E('timer')} Last 24 hours: {last_day}\n{LINE}"]
    for n, f in enumerate(reversed(fails[-12:]), 1):
        who = ("@" + f["username"]) if f.get("username") else f.get("name", "")
        lines.append(f"{n}. {html.escape(who)} • <code>{f['tg']}</code>\n   {E('id')} Game UID <code>{html.escape(f['uid'])}</code> • "
                     f"{html.escape(f['region'])} • {fmt_duration(now - f['t'])} ago\n   {E('warn')} {html.escape(f['reason'])}")
    if len(fails) > 12:
        lines.append(f"... and {len(fails) - 12} older.")
    await tsend(ctx.bot, chat_id, "\n".join(lines),
                InlineKeyboardMarkup([[ib("CLEAR LIST", "adm:fclear", "b_chdel")]]))


async def show_muted(ctx, chat_id):
    """Everyone who is muted right now, with an UNMUTE button for each."""
    now = time.time()
    active = sorted(((int(k), t_) for k, t_ in store.d["mutes"].items() if t_ > now), key=lambda x: x[1])[:40]
    if not active:
        await tsend(ctx.bot, chat_id, f"{E('mute')} MUTED USERS\n{LINE}\n{E('ok')} Nobody is muted right now.")
        return
    lines = [f"{E('mute')} MUTED USERS: {len(active)}\n{LINE}"]
    rows = []
    for n, (uid, until) in enumerate(active, 1):
        who = owner_name(uid)
        lines.append(f"{n}. {html.escape(who)} • <code>{uid}</code>\n   {E('timer')} {fmt_duration(until - now)} left")
        rows.append([ib(f"UNMUTE {who}"[:40], f"adm:unm:{uid}", "b_unmute")])
    rows.append([ib("UNMUTE ALL", "adm:unmall", "b_unmute")])
    await tsend(ctx.bot, chat_id, "\n".join(lines), InlineKeyboardMarkup(rows))


async def show_bot_users(ctx, chat_id):
    """Who started a bot, with ON / OFF / DELETE buttons for each."""
    lines = [f"{E('bot')} BOT USERS\n{LINE}"]
    rows, n = [], 0
    for slot, r in list(RUN.items()):
        if not alive(slot) or n >= 30:
            continue
        n += 1
        who = owner_name(r["owner"])
        lines.append(f"{n}. {html.escape(who)}\n   {E('id')} UID <code>{r['uid']}</code> • {r['region']} • "
                     f"{E('online')} ON • {fmt_uptime(time.time() - r['started'])}")
        rows.append([ib(f"OFF {who}"[:40], f"adm:boff:{slot}", "b_off"), ib("DELETE", f"adm:bdel:{slot}", "b_stop")])
    for slot, i in list(store.d["bots"].items()):
        if not i.get("paused") or n >= 30:
            continue
        n += 1
        who = owner_name(i["owner"])
        lines.append(f"{n}. {html.escape(who)}\n   {E('id')} UID <code>{i['uid']}</code> • "
                     f"{i.get('region', '')} • {E('stop')} OFF ({i.get('pause_reason', 'admin')})")
        rows.append([ib(f"ON {who}"[:40], f"adm:bon:{slot}", "b_on"), ib("DELETE", f"adm:bdel:{slot}", "b_stop")])
    if not rows:
        await tsend(ctx.bot, chat_id, f"{E('bot')} BOT USERS\n{LINE}\nNo user has started a bot yet.")
        return
    await tsend(ctx.bot, chat_id, "\n".join(lines), InlineKeyboardMarkup(rows))


async def capture_broadcast(ctx, update):
    """Remembers the admin's message and asks for confirmation before sending it to everyone."""
    m = update.message
    ctx.user_data["bc"] = (m.chat_id, m.message_id)
    ctx.user_data["flow"] = {"t": "adm_bc", "s": "confirm"}
    total = sum(1 for k in store.d["users"] if int(k) not in store.d["banned"])
    await tsend(ctx.bot, m.chat_id,
                f"{E('bc')} BROADCAST READY\n{LINE}\n"
                f"{E('user')} Recipients: {total} users\n"
                f"{E('spark')} Your message above will be copied exactly as it is.",
                InlineKeyboardMarkup([[ib("SEND NOW", "adm:bcgo", "b_broadcast", "success"), ib("CANCEL", "cancel", "b_cancel")]]))


async def run_broadcast(bot, admin_chat, from_chat, msg_id):
    targets = [int(k) for k in store.d["users"] if int(k) not in store.d["banned"]]
    total, sent, blocked, failed = len(targets), 0, 0, 0
    prog = await tsend(bot, admin_chat, f"{E('bc')} BROADCAST STARTED\n{LINE}\n0 / {total}")
    for i, uid in enumerate(targets, 1):
        for _ in range(3):
            try:
                await bot.copy_message(uid, from_chat, msg_id)
                sent += 1
                break
            except RetryAfter as e:
                await asyncio.sleep(float(getattr(e, "retry_after", 1)) + 0.5)
            except Forbidden:
                blocked += 1
                break
            except TelegramError:
                failed += 1
                break
        await asyncio.sleep(0.05)                      # ~20 messages per second, under Telegram's limit
        if i % 40 == 0:
            try:
                await tedit(prog, f"{E('bc')} BROADCAST RUNNING\n{LINE}\n{i} / {total}")
            except TelegramError:
                pass
    report = (f"{E('ok')} BROADCAST FINISHED\n{LINE}\n"
              f"{E('ok')} Delivered: {sent}\n{E('ban')} Blocked the bot: {blocked}\n{E('warn')} Failed: {failed}")
    try:
        await tedit(prog, report)
    except TelegramError:
        await tsend(bot, admin_chat, report)


# ───────────────────────────── local web admin panel ─────────────────────────────
PANEL_HOST = os.environ.get("PANEL_HOST", "127.0.0.1")          # 127.0.0.1 = only this computer / server
PANEL_PORT = int(os.environ.get("PANEL_PORT", "8765"))
DEFAULT_PANEL_HASH = "pbkdf2$200000$abfa3e75f249d026$bc872c5a72dd522267c07701058347519e42cf69229d0e6ccf2b2fb4f0f2eab7"
_sessions = {}          # cookie token -> expiry
_login_fail = {}        # ip -> [timestamps of failed logins]
_panel_server = None


def make_pw_hash(pw, salt=None, iters=200_000):
    salt = salt or secrets.token_hex(8)
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), iters).hex()
    return f"pbkdf2${iters}${salt}${dk}"


def check_panel_password(pw):
    env = os.environ.get("PANEL_PASSWORD")
    if env:
        return hmac.compare_digest(pw.encode(), env.encode())
    try:
        _, iters, salt, good = (store.d.get("panel_pw") or DEFAULT_PANEL_HASH).split("$")
        dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), int(iters)).hex()
        return hmac.compare_digest(dk, good)
    except Exception:
        return False


def panel_rows():
    """One dict per user. Only profile / status data - game passwords are never included."""
    now = time.time()
    bots = {}
    for slot, i in list(store.d["bots"].items()):
        state = ("OFF (" + i.get("pause_reason", "admin") + ")") if i.get("paused") else ("ON" if alive(slot) else "starting")
        bots.setdefault(i.get("owner"), []).append(f"{i.get('uid')} {i.get('region', '')} {state}")
    rows = []
    for uid_s, rec in list(store.d["users"].items()):
        try:
            uid = int(uid_s)
        except ValueError:
            continue
        until = store.d["mutes"].get(uid_s, 0)
        rows.append({
            "id": uid, "name": rec.get("name", ""), "username": rec.get("username", ""),
            "language": rec.get("lang", ""), "premium": bool(rec.get("premium")),
            "region": rec.get("region", ""),
            "first_seen": rec.get("first_seen", 0), "last_seen": rec.get("last_seen", 0),
            "verified": uid in store.d["verified"], "banned": uid in store.d["banned"],
            "muted_min_left": int((until - now) / 60) + 1 if until > now else 0,
            "admin": is_admin(uid), "bots": "; ".join(bots.get(uid, [])),
        })
    rows.sort(key=lambda r: r["first_seen"], reverse=True)
    return rows


def _ts(t):
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(t)) if t else "-"


PANEL_CSS = """
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,Segoe UI,Roboto,sans-serif;background:#0f1220;color:#e8eaf6}
.wrap{max-width:1200px;margin:0 auto;padding:18px}h1{font-size:22px;margin:0 0 4px}.sub{color:#8f96b8;margin-bottom:16px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:16px}
.card{background:#181c33;border:1px solid #262b4d;border-radius:12px;padding:12px}.card b{display:block;font-size:24px}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}input,button,a.btn{background:#181c33;color:#e8eaf6;border:1px solid #2d335c;
border-radius:10px;padding:9px 12px;font:inherit;text-decoration:none}input{flex:1;min-width:200px}button,a.btn{cursor:pointer}
button:hover,a.btn:hover{background:#222850}.tw{overflow-x:auto;border:1px solid #262b4d;border-radius:12px}
table{border-collapse:collapse;width:100%;min-width:900px}th,td{padding:8px 10px;border-bottom:1px solid #20254a;text-align:left;white-space:nowrap}
th{background:#181c33;position:sticky;top:0}.y{color:#5be49b}.n{color:#8f96b8}.r{color:#ff7b8b}
.login{max-width:340px;margin:12vh auto;background:#181c33;border:1px solid #262b4d;border-radius:14px;padding:22px}
.login input{width:100%;margin:10px 0}.err{color:#ff7b8b;margin-top:8px}
"""


def panel_page(title, body):
    return (f"<!doctype html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<title>{html.escape(title)}</title><style>{PANEL_CSS}</style></head><body>{body}</body></html>")


def panel_login_html(error=""):
    err = f"<div class=err>{html.escape(error)}</div>" if error else ""
    return panel_page("Login", f"<form class=login method=post action=/login><h1>TANBIR YT PANEL</h1>"
                               f"<div class=sub>Enter the panel password</div>"
                               f"<input type=password name=password autofocus placeholder=Password>"
                               f"<button style='width:100%'>LOGIN</button>{err}</form>")


def panel_dashboard_html():
    rows = panel_rows()
    d = store.d
    cards = [("Users", len(rows)), ("Verified", len(d["verified"])), ("Banned", len(d["banned"])),
             ("Muted now", sum(1 for r in rows if r["muted_min_left"])),
             ("Running bots", sum(1 for s in list(RUN) if alive(s))), ("Bot status", "ON" if bot_is_on() else "OFF")]
    cards_html = "".join(f"<div class=card>{html.escape(k)}<b>{html.escape(str(v))}</b></div>" for k, v in cards)
    yes, no = "<span class=y>yes</span>", "<span class=n>-</span>"
    body_rows = []
    for r in rows[:3000]:
        search = html.escape(f"{r['id']} {r['name']} @{r['username']} {r['region']} {r['bots']}".lower(), quote=True)
        body_rows.append(
            f'<tr data-s="{search}"><td>{r["id"]}</td><td>{html.escape(r["name"])}</td>'
            f'<td>{("@" + html.escape(r["username"])) if r["username"] else "-"}</td><td>{html.escape(r["language"]) or "-"}</td>'
            f'<td>{yes if r["premium"] else no}</td><td>{html.escape(r["region"]) or "-"}</td>'
            f'<td>{_ts(r["first_seen"])}</td><td>{_ts(r["last_seen"])}</td><td>{yes if r["verified"] else no}</td>'
            f'<td>{"<span class=r>banned</span>" if r["banned"] else no}</td>'
            f'<td>{(str(r["muted_min_left"]) + " min") if r["muted_min_left"] else "-"}</td>'
            f'<td>{yes if r["admin"] else no}</td><td>{html.escape(r["bots"]) or "-"}</td></tr>')
    note = (f"<div class=sub>Showing the newest 3000 of {len(rows)} users. Download the export for everyone.</div>"
            if len(rows) > 3000 else "")
    head = "".join(f"<th>{h}</th>" for h in ["ID", "Name", "Username", "Lang", "Premium", "Region", "First seen",
                                             "Last seen", "Verified", "Banned", "Muted", "Admin", "Bots (game UID / state)"])
    script = ("document.getElementById('q').addEventListener('input',function(e){var v=e.target.value.toLowerCase();"
              "document.querySelectorAll('tbody tr').forEach(function(r){r.style.display=r.dataset.s.indexOf(v)>-1?'':'none'})})")
    return panel_page("TANBIR YT Panel",
                      f"<div class=wrap><h1>TANBIR YT PANEL</h1>"
                      f"<div class=sub>Every user who entered the bot. Game passwords are never stored here.</div>"
                      f"<div class=cards>{cards_html}</div>"
                      f"<div class=bar><input id=q placeholder='Search name, @username, ID, game UID ...'>"
                      f"<a class=btn href=/export.csv>Download CSV</a><a class=btn href=/export.json>Download JSON</a>"
                      f"<form method=post action=/logout style=margin:0><button>Logout</button></form></div>{note}"
                      f"<div class=tw><table><thead><tr>{head}</tr></thead><tbody>{''.join(body_rows)}</tbody></table></div></div>"
                      f"<script>{script}</script>")


SEC_HEADERS = {"X-Frame-Options": "DENY", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
               "Cache-Control": "no-store",
               "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
                                          "form-action 'self'; base-uri 'none'; frame-ancestors 'none'"}


class PanelHandler(BaseHTTPRequestHandler):
    server_version = "TCPPanel"
    sys_version = ""

    def log_message(self, *args):
        pass

    def _send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        for k, v in {**SEC_HEADERS, **(extra or {})}.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _redirect(self, where, extra=None):
        self.send_response(303)
        self.send_header("Location", where)
        for k, v in {**SEC_HEADERS, **(extra or {})}.items():
            self.send_header(k, v)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _cookie(self):
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == "tcp_panel":
                return v
        return ""

    def _authed(self):
        tok = self._cookie()
        exp = _sessions.get(tok)
        if exp and exp > time.time():
            return True
        _sessions.pop(tok, None)
        return False

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/login":
            return self._send(200, panel_login_html())
        if not self._authed():
            return self._redirect("/login")
        try:
            if path == "/":
                return self._send(200, panel_dashboard_html())
            if path == "/export.json":
                return self._send(200, json.dumps(panel_rows(), ensure_ascii=False, indent=1),
                                  "application/json; charset=utf-8",
                                  {"Content-Disposition": "attachment; filename=users.json"})
            if path == "/export.csv":
                rows = panel_rows()
                buf = io.StringIO()
                w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()) if rows else ["id"])
                w.writeheader()
                for r in rows:         # a leading = + - @ could run as a formula in Excel, so it is neutralised
                    w.writerow({k: ("'" + v if isinstance(v, str) and v[:1] in ("=", "+", "-", "@") else v)
                                for k, v in r.items()})
                return self._send(200, "\ufeff" + buf.getvalue(), "text/csv; charset=utf-8",
                                  {"Content-Disposition": "attachment; filename=users.csv"})
        except Exception:
            log.exception("panel error")
            return self._send(500, panel_page("Error", "<div class=wrap>Something went wrong.</div>"))
        self._send(404, panel_page("Not found", "<div class=wrap>Not found.</div>"))

    def do_POST(self):
        path = self.path.split("?")[0]
        try:
            n = min(int(self.headers.get("Content-Length") or 0), 4096)
        except ValueError:
            n = 0
        form = parse_qs(self.rfile.read(n).decode("utf-8", "replace")) if n else {}
        if path == "/logout":
            _sessions.pop(self._cookie(), None)
            return self._redirect("/login", {"Set-Cookie": "tcp_panel=; Max-Age=0; Path=/; HttpOnly; SameSite=Strict"})
        if path == "/login":
            ip = self.client_address[0]
            now = time.time()
            fails = [t_ for t_ in _login_fail.get(ip, []) if now - t_ < 600]
            if len(fails) >= 5:
                return self._send(429, panel_login_html("Too many wrong passwords. Try again in 10 minutes."))
            if check_panel_password((form.get("password") or [""])[0]):
                _login_fail.pop(ip, None)
                tok = secrets.token_urlsafe(32)
                _sessions[tok] = now + 12 * 3600
                return self._redirect("/", {"Set-Cookie": f"tcp_panel={tok}; Max-Age=43200; Path=/; HttpOnly; SameSite=Strict"})
            fails.append(now)
            _login_fail[ip] = fails
            time.sleep(1)                                   # slows down password guessing
            return self._send(401, panel_login_html("Wrong password."))
        self._send(404, panel_page("Not found", "<div class=wrap>Not found.</div>"))


def panel_running():
    return _panel_server is not None


def panel_url():
    host = "127.0.0.1" if PANEL_HOST in ("0.0.0.0", "::") else PANEL_HOST
    return f"http://{host}:{PANEL_PORT}"


def panel_start():
    global _panel_server
    if _panel_server is not None:
        return True, None
    try:
        srv = ThreadingHTTPServer((PANEL_HOST, PANEL_PORT), PanelHandler)
    except OSError as e:
        return False, e
    threading.Thread(target=srv.serve_forever, daemon=True, name="panel").start()
    _panel_server = srv
    log.info("local panel started on %s", panel_url())
    return True, None


def panel_stop():
    global _panel_server
    srv, _panel_server = _panel_server, None
    if srv is not None:
        srv.shutdown()
        srv.server_close()
    _sessions.clear()


# ───────────────────────────── app wiring ─────────────────────────────
async def post_init(app):
    await resume_saved_bots()
    app.bot_data["maint"] = asyncio.create_task(maintenance_loop(app))
    me = await app.bot.get_me()
    log.info("Telegram bot @%s started", me.username)
    if store.d.get("panel_on"):
        ok, err = panel_start()
        if not ok:
            log.warning("could not start the local panel: %s", err)
    if bot_is_on():
        recent = time.time() - store.d.get("last_online_ts", 0) < 30      # only stops a crash-loop from spamming
        store.d["last_online_ts"] = time.time()
        store.save()
        if not recent:
            spawn_task(notify_all(app.bot, status_text(True)))


async def post_shutdown(app):
    if panel_running():
        await asyncio.to_thread(panel_stop)
    for slot in list(RUN):
        await _kill(RUN[slot]["proc"])


RESTORE_KEYS = ("welcome", "welcome_video", "channels", "emoji")


async def restore_backup(ctx, update):
    m = update.message
    doc = m.document
    if not doc or not (doc.file_name or "").lower().endswith(".json") or (doc.file_size or 0) > 5_000_000:
        await tsend(ctx.bot, m.chat_id, f"{E('warn')} Send the .json file you got from BACKUP. (/cancel to stop)")
        return
    try:
        raw = bytes(await (await doc.get_file()).download_as_bytearray())
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("not a backup file")
    except Exception:
        await tsend(ctx.bot, m.chat_id, f"{E('warn')} That file could not be read. Send the original backup file.")
        return
    ctx.user_data.pop("flow", None)
    notes = []
    if isinstance(data.get("emoji"), dict) and "users" not in data:
        store.d["emoji"] = data["emoji"]
        save_emoji()
        notes.append(f"{len(data['emoji'])} emoji settings")
    if isinstance(data.get("users"), dict):
        d = store.d
        added = 0
        for k, v in data["users"].items():
            if k not in d["users"] and isinstance(v, dict):
                d["users"][k] = v
                added += 1
        for key in ("banned", "admins", "verified"):
            for x in data.get(key, []):
                if x not in d[key]:
                    d[key].append(x)
        for key in RESTORE_KEYS:
            if key in data and data[key] not in (None, [], {}):
                d[key] = data[key]
        if isinstance(data.get("emoji"), dict):
            save_emoji()
        store.save()
        notes.append(f"{added} new users added (total {len(d['users'])})")
    if not notes:
        await tsend(ctx.bot, m.chat_id, f"{E('warn')} Nothing to restore in that file.")
        return
    await tsend(ctx.bot, m.chat_id, f"{E('ok')} RESTORED\n{LINE}\n" + "\n".join(f"{E('spark')} {n}" for n in notes))


async def on_media(update, ctx):
    """Photos, voice, video, files ... are only used by an admin who is composing a broadcast."""
    u = update.effective_user
    if u and is_admin(u.id):
        flow = ctx.user_data.get("flow")
        if flow and flow.get("t") == "adm_bc":
            await capture_broadcast(ctx, update)
        elif flow and flow.get("t") == "adm_restore":
            await restore_backup(ctx, update)
        elif flow and flow.get("t") == "adm_wvid":
            m = update.message
            if m.video:
                cfg = {"mode": "custom", "id": m.video.file_id, "kind": "video"}
            elif m.animation:
                cfg = {"mode": "custom", "id": m.animation.file_id, "kind": "animation"}
            else:
                await tsend(ctx.bot, m.chat_id, f"{E('warn')} Please send a VIDEO or GIF file. (/cancel to stop)")
                return
            ctx.user_data.pop("flow", None)
            if flow.get("which") == "online":
                store.d["online_video"] = cfg
                store.save()
                await tsend(ctx.bot, m.chat_id, f"{E('ok')} BOT ONLINE VIDEO SAVED. Preview:")
                sample = {"name": "Sample Bot", "uid": "1234567890", "region": "BD", "guild_name": "Sample Guild",
                          "clan": "1234567", "admin_uid": "1234567890"}
                await tvideo(ctx.bot, m.chat_id, online_text(sample), None, file_id=cfg["id"], kind=cfg["kind"])
            else:
                store.d["welcome_video"] = cfg
                store.save()
                await tsend(ctx.bot, m.chat_id, f"{E('ok')} WELCOME VIDEO SAVED. Preview:")
                await send_welcome(ctx.bot, m.chat_id, u)


async def on_error(update, ctx):
    err = ctx.error
    log.error("Telegram update handler failed",
              exc_info=(type(err), err, err.__traceback__) if err else None)
    try:
        if isinstance(update, Update) and update.effective_chat and update.effective_chat.type == "private":
            chat_id = update.effective_chat.id
            txt = f"{E('warn')} SOMETHING WENT WRONG\n{LINE}\nPlease try again in a moment."
            u = update.effective_user
            if u and is_admin(u.id) and err is not None:       # admins see the real reason (users never do)
                txt += f"\n{LINE}\n<code>{html.escape(type(err).__name__ + ': ' + str(err))[:300]}</code>"
            try:
                await tsend(ctx.bot, chat_id, txt)
            except Exception:
                await ctx.bot.send_message(chat_id, "Something went wrong. Please try again in a moment.", parse_mode=None)
        q = getattr(update, "callback_query", None) if isinstance(update, Update) else None
        if q is not None:
            try:
                await q.answer()
            except Exception:
                pass
    except Exception:
        log.exception("on_error itself failed")


def main():
    if not TOKEN:
        print("BOT_TOKEN is missing.", flush=True)
        raise SystemExit(2)
    app = (Application.builder().token(TOKEN)
           .defaults(Defaults(parse_mode=ParseMode.HTML))
           .concurrent_updates(128)            # one slow login must never block other users
           .post_init(post_init).post_shutdown(post_shutdown).build())
    app.add_handler(TypeHandler(Update, guard), group=-1)          # anti-spam runs first
    app.add_handler(CommandHandler("start", cmd_start, filters=filters.ChatType.PRIVATE))
    app.add_handler(CommandHandler("cancel", cmd_cancel, filters=filters.ChatType.PRIVATE))
    app.add_handler(CommandHandler("emojiid", cmd_emojiid, filters=filters.ChatType.PRIVATE))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE, on_text))
    app.add_handler(MessageHandler(~filters.TEXT & ~filters.COMMAND & ~filters.StatusUpdate.ALL
                                   & filters.ChatType.PRIVATE, on_media))
    app.add_error_handler(on_error)
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
