# ═══════════════════════════════════════════════════════════════
# main.py — TANBIR YT TCP  |  TCP BOT
# © 2025 TANBIR YT TCP — All rights reserved
# ═══════════════════════════════════════════════════════════════

import asyncio
import time
import sys
import os
import json
from cfonts import render

import login_engine
import random




# ═══════════════════════════════════════════════════════════════
#   ★ BOT CORE (bot_core.py থেকে শিফট করা — সব লজিক এখানে) ★
# ═══════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════
# bot_core.py (1/3) — TANBIR YT TCP BOT SUPER BOT
# © 2025 TANBIR YT TCP BOT — All rights reserved
# ═══════════════════════════════════════════════════════════════

import asyncio, random, json, os, time, math, pickle
import aiohttp
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

from xC4 import *
from xP import JoinSq, OpenCh, MsqSq, ExitSq, PrOtO
from byte import Encrypt_ID, encrypt_api
from Pb2 import DEcwHisPErMsG_pb2, sQ_pb2, GetFriend_Res_pb2

import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_random_color():
    return random.choice([
        "[FF0000]", "[00FF00]", "[0000FF]", "[FFFF00]",
        "[FF00FF]", "[00FFFF]", "[FF66CC]", "[FFD700]", "[FFFFFF]",
        "[FFA500]", "[800080]", "[00FF7F]", "[FF1493]",
        "[1E90FF]", "[ADFF2F]", "[DC143C]", "[4B0082]",
        "[7FFF00]", "[FF4500]", "[2E8B57]", "[00BFFF]",
        "[BA55D3]", "[FF69B4]", "[40E0D0]", "[7B68EE]",
        "[8B0000]", "[006400]", "[00008B]", "[2F4F4F]",
        "[191970]", "[800000]", "[008080]", "[ADD8E6]",
        "[90EE90]", "[FFB6C1]", "[E6E6FA]", "[FFFACD]",
        "[F0FFF0]", "[FFE4E1]", "[D8BFD8]", "[39FF14]",
        "[FE019A]", "[00F5FF]", "[BF00FF]", "[FF3131]",
        "[CCFF00]", "[FF10F0]", "[00FFEF]", "[C71585]",
        "[E0115F]", "[B57EDC]", "[FFBF00]", "[DE3163]",
        "[9FE2BF]", "[6495ED]", "[CCCCFF]", "[F4A460]",
        "[FA8072]", "[20B2AA]", "[87CEEB]", "[9370DB]",
        "[FF7F50]", "[6A5ACD]", "[3CB371]", "[A52A2A]",
        "[5F9EA0]", "[D2691E]", "[FF8C00]", "[9932CC]",
        "[8FBC8F]", "[E9967A]", "[00CED1]", "[9400D3]",
        "[FF00FF]", "[66CDAA]", "[000080]", "[BDB76B]",
        "[FFDEAD]", "[FAFAD2]", "[E0FFFF]", "[F5F5DC]",
        "[FF6347]", "[4682B4]", "[EE82EE]", "[9ACD32]",
        "[FFCC00]", "[FF3399]", "[33CCFF]", "[66FF66]",
        "[CC33FF]", "[FF6666]", "[00CC99]", "[3399FF]"
    ])


h1_color = get_random_color()
h2_color = get_random_color()
h3_color = get_random_color()
h4_color = get_random_color()


# ═══════════════════════════════════════════════════════════════
# GLOBALS
# ═══════════════════════════════════════════════════════════════

SPAM_TARGETS_FILE = os.environ.get("BOT_SPAM_TARGETS_FILE", "spam_targets.json")
online_writer = None
whisper_writer = None
spam_running = False
SPAM_INTERVAL = 0.5
bot_uid = None
bot_clan_id = None
ToKen = None
region = None
admin_uid = os.environ.get("BOT_ADMIN_UID", "3448218502").strip() or "3448218502"   # Per-user owner UID from website slot

pending_ghost_future = None
ghost_team_id = None
ghost_squad_code = None

spm_tasks = {}
ban_task = None
ban_running = False
ban_targets = set()
evo_cycle_running = False
evo_cycle_task = None
new_emote_cycle_running = False
new_emote_cycle_task = None
freeze_running = False
freeze_task = None
fast_spam_running = False
fast_spam_task = None
custom_spam_running = False
custom_spam_task = None
msg_spam_running = False
msg_spam_task = None
mg_spam_task = None
reject_spam_running = False
reject_spam_task = None
emote_hijack = False
bot_enabled = True

BOT_UID_FOR_HI = None
BOT_PW_FOR_HI  = None

BLOCK_EMOTE_UID = admin_uid

# ═══════════════════════════════════════════════════════════════
# ⭐ ADMIN SYSTEM  (/naw_admin , /adm_rm)
#   • admin_uid (ফাইলে বসানো UID) = OWNER → /naw_admin ও /adm_rm শুধু সে-ই চালাতে পারবে
#   • নতুন অ্যাডমিনরা বাকি অ্যাডমিন কমান্ড চালাতে পারবে, কিন্তু ওই দুটো পারবে না
#   • নতুন অ্যাডমিনদের লিস্ট admins.json ফাইলে সেভ থাকে (বট রিস্টার্ট দিলেও থাকবে)
# ═══════════════════════════════════════════════════════════════
ADMINS_FILE = os.environ.get("BOT_ADMINS_FILE", "admins.json")
ADMIN_NAMES_FILE = os.environ.get("BOT_ADMIN_NAMES_FILE", "admin_names.json")


def load_extra_admins():
    try:
        if os.path.exists(ADMINS_FILE):
            with open(ADMINS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            return set(str(x) for x in data if str(x).isdigit())
    except Exception as e:
        print(f"[ADMIN] load error: {e}")
    return set()


def save_extra_admins():
    try:
        tmp = ADMINS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(sorted(extra_admins), f)
        os.replace(tmp, ADMINS_FILE)
    except Exception as e:
        print(f"[ADMIN] save error: {e}")


extra_admins = load_extra_admins()


def load_admin_names():
    try:
        with open(ADMIN_NAMES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {str(k): str(v) for k, v in data.items()
                if str(k).isdigit() and str(v).strip()}
    except Exception:
        return {}


def save_admin_names():
    try:
        tmp = ADMIN_NAMES_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(admin_names, f, ensure_ascii=False, indent=2)
        os.replace(tmp, ADMIN_NAMES_FILE)
    except Exception as e:
        print(f"[ADMIN] name save error: {e}")


admin_names = load_admin_names()


async def find_game_friend_name(target_uid):
    """Game Friend List API দিয়ে UID-এর বিপরীতে PlayerName খোঁজে।"""
    try:
        ok, info, players, endpoint = await get_game_friends(ToKen)
        if not ok:
            return None
        for player in players:
            if len(player) >= 2 and str(player[0]) == str(target_uid):
                name = player[1]
                if isinstance(name, bytes):
                    name = name.decode("utf-8", "replace")
                name = str(name).replace("\\r", " ").replace("\\n", " ").strip()
                return name[:32] if name else None
    except Exception as e:
        print(f"[ADMIN] friend-name lookup error: {type(e).__name__}: {e}")
    return None


def is_owner(uid):
    """ফাইলে বসানো মূল অ্যাডমিন (admin_uid)।"""
    return str(uid) == str(admin_uid)


def is_admin(uid):
    """মূল অ্যাডমিন অথবা /naw_admin দিয়ে বানানো নতুন অ্যাডমিন।"""
    return is_owner(uid) or str(uid) in extra_admins


# ═══════════════════════════════════════════════════════════════
# 🎨 DESIGNS  (প্রতিটা ডিজাইনের আলাদা রঙ)
# ═══════════════════════════════════════════════════════════════
BUNNY_COLOR = "FFFFFF"   # (\_/) বানি     — সাদা
CAT_COLOR   = "00FF7F"   # ૮ ˶ˆ ﻌ ˆ˶ ა   — সবুজ
DANCE_COLOR = "FFD700"   # ♪┏(・o･)┛♪     — সোনালি
EYES_COLOR  = "00FFFF"   # ( ⚈⌢⚈)         — সায়ান
KISS_COLOR  = "FF1493"   # ( ˘ ³˘)♥︎       — গোলাপি/লাভ

D_CAT   = "૮ ˶ˆ ﻌ ˆ˶ ა"
D_DANCE = "♪┏(・o･)┛♪"
D_EYES  = "( \u2688" + "\u0325" * 5 + "\u0301\u2322\u2688" + "\u0325" * 5 + "\u0300)"
D_KISS  = "( \u02d8 \u00b3\u02d8)\u2665\ufe0e"


def dz(design, color):
    """একটা ডিজাইন লাইন (কালার সহ, নিউলাইন সহ)।"""
    return f"[B][C][{color}]{design}\n"


def bunny_frame(body, frame_color="FF69B4"):
    """বানি মেসেজটা ধরে রেখেছে — মাথা উপরে, হাত নিচে, মাঝে মেসেজ।
    body এর লেখা অপরিবর্তিত থাকে, শুধু চারপাশে ডিজাইন বসে।"""
    c = BUNNY_COLOR
    f = frame_color
    return (
        f"[B][C][{c}](\\_/)\n"
        f"[B][C][{c}](◑.◑)\n"
        f"[B][C][{f}]┏━━━━━━━━━━━━━━━━━━━━┓\n"
        f"{body}\n"
        f"[B][C][{f}]┗━━━━━━━━━━━━━━━━━━━━┛\n"
        f"[B][C][{c}]/>  _  <\\"
    )


# ═══════════════════════════════════════════════════════════════
# /naw_admin <uid>  •  /adm_rm <uid>  •  /adm_list
#   (শুধু মূল অ্যাডমিন বানাতে/সরাতে পারে — চ্যাটে আসা মেসেজ ক্লিন করে ধরা হয়)
# ═══════════════════════════════════════════════════════════════
import re as _re
import traceback as _tb

_ZW_CHARS = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u200e\u200f\u2060\ufeff"), None)

_GRANT_CMDS  = ("/naw_admin", "/naw_adm", "/new_admin", "/add_admin", "/nawadmin")
_REVOKE_CMDS = ("/adm_rm", "/rm_admin", "/admin_rm", "/remove_admin", "/adm_remove")
_LIST_CMDS   = ("/adm_ck", "/adm_list", "/admins")


def _norm_cmd(text):
    """অদৃশ্য ক্যারেক্টার/ফুলউইডথ স্ল্যাশ ঠিক করে, ছোট হাতের করে, স্পেস এক করে।"""
    t = str(text or "").translate(_ZW_CHARS)
    t = t.replace("\u00a0", " ").replace("／", "/").replace("＿", "_")
    return " ".join(t.strip().lower().split())


def match_admin_cmd(text):
    """অ্যাডমিন কমান্ড হলে ('grant'|'revoke'|'list', target_uid_or_None), নাহলে None।"""
    t = _norm_cmd(text)
    if not t.startswith("/"):
        return None
    head, _, rest = t.partition(" ")
    head = head.rstrip(":")
    if head in _GRANT_CMDS:
        kind = "grant"
    elif head in _REVOKE_CMDS:
        kind = "revoke"
    elif head in _LIST_CMDS:
        kind = "list"
    else:
        return None
    m = _re.search(r"\d{5,}", rest)
    return kind, (m.group(0) if m else None)


async def send_design(XX, design, color, uid, chat_id, key, iv):
    """ডিজাইন আলাদা ছোট মেসেজে — ড্রপ হলেও মূল মেসেজ নষ্ট হয় না।"""
    try:
        await safe_send_message(XX, f"[B][C][{color}]{design}", uid, chat_id, key, iv)
    except Exception as e:
        print(f"[ADMIN] design send error: {e}")


async def handle_admin_command(XX, raw_text, uid, chat_id, key, iv):
    """অ্যাডমিন কমান্ড; নাম Game Friend List API থেকে resolve করা হয়।"""
    parsed = match_admin_cmd(raw_text)
    if not parsed:
        return False
    kind, target = parsed
    try:
        if kind == "list":
            if not is_admin(uid):
                await safe_send_message(
                    XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন এই কমান্ড ব্যবহার করতে পারে",
                    uid, chat_id, key, iv)
                return True

            # Game Friend List API থেকে অ্যাডমিনদের নাম আপডেট।
            try:
                ok, info, players, endpoint = await get_game_friends(ToKen)
                if ok and players:
                    for player in players:
                        if len(player) >= 2:
                            friend_uid = str(player[0])
                            friend_name = player[1]
                            if isinstance(friend_name, bytes):
                                friend_name = friend_name.decode("utf-8", "replace")
                            friend_name = str(friend_name).replace("\\r", " ").replace("\\n", " ").strip()
                            if friend_uid in extra_admins and friend_name:
                                admin_names[friend_uid] = friend_name[:32]
                    save_admin_names()
            except Exception as e:
                print(f"[ADMIN] list name refresh failed: {e}")

            lines = ["[B][C][FFD700]👑 ADMIN LIST",
                     "[B][C][FFFFFF]Owner: মূল অ্যাডমিন"]
            if extra_admins:
                for i, admin_id in enumerate(sorted(extra_admins), 1):
                    lines.append(
                        f"[B][C][00FF7F]{i}. [FFFFFF]{admin_names.get(admin_id, 'নাম পাওয়া যায়নি')}")
            else:
                lines.append("[B][C][FFFFFF]নতুন কোনো অ্যাডমিন নেই")
            await safe_send_message(XX, "\\n".join(lines), uid, chat_id, key, iv)
            return True

        if not is_owner(uid):
            msg = ("[B][C][FF0000]❌ এই কমান্ড শুধু মূল Owner ব্যবহার করতে পারবেন"
                   if is_admin(uid) else
                   "[B][C][FF0000]❌ শুধু Owner এই কমান্ড ব্যবহার করতে পারবেন")
            await safe_send_message(XX, msg, uid, chat_id, key, iv)
            return True

        if not target:
            usage = "/naw_admin <uid>" if kind == "grant" else "/adm_rm <uid>"
            await safe_send_message(XX, f"[B][C][FF0000]ব্যবহার: {usage}",
                                    uid, chat_id, key, iv)
            return True

        if kind == "grant":
            if is_owner(target):
                await safe_send_message(
                    XX, "[B][C][FFFF00]⚠️ মূল Owner-কে আবার অ্যাডমিন করা যাবে না",
                    uid, chat_id, key, iv)
                return True
            if target in extra_admins:
                await safe_send_message(
                    XX, f"[B][C][FFFF00]⚠️ {admin_names.get(target, 'এই প্লেয়ার')} আগে থেকেই অ্যাডমিন",
                    uid, chat_id, key, iv)
                return True

            # UID অবশ্যই বর্তমান Game Friend List-এ থাকতে হবে।
            player_name = await find_game_friend_name(target)
            if not player_name:
                await safe_send_message(
                    XX,
                    "[B][C][FF0000]❌ এই UID Game Friend List-এ পাওয়া যায়নি।\\n"
                    "[B][C][FFFFFF]যাকে অ্যাডমিন করবেন তাকে আগে গেমে Friend করুন।",
                    uid, chat_id, key, iv)
                return True

            extra_admins.add(target)
            admin_names[target] = player_name
            save_extra_admins()
            save_admin_names()
            msg = (f"[B][C][00FF7F]✅ {player_name} এখন অ্যাডমিন!\\n"
                   "[B][C][FFFFFF]অ্যাডমিন পারমিশন সফলভাবে চালু হয়েছে।")
            await safe_send_message(
                XX, f"{dz(D_DANCE, DANCE_COLOR)}{msg}", uid, chat_id, key, iv)
            print(f"[ADMIN] granted admin name={player_name}")
            return True

        # Revoke: বর্তমান friend list থেকে নাম, না পেলে সংরক্ষিত নাম।
        if is_owner(target):
            await safe_send_message(
                XX, "[B][C][FF0000]❌ মূল Owner-কে সরানো যাবে না",
                uid, chat_id, key, iv)
            return True
        if target not in extra_admins:
            await safe_send_message(
                XX, "[B][C][FFFF00]⚠️ এই প্লেয়ার অ্যাডমিন লিস্টে নেই",
                uid, chat_id, key, iv)
            return True

        player_name = await find_game_friend_name(target) or admin_names.get(target) or "নাম পাওয়া যায়নি"
        extra_admins.discard(target)
        admin_names.pop(target, None)
        save_extra_admins()
        save_admin_names()
        msg = (f"[B][C][FF6666]🗑️ {player_name}-কে অ্যাডমিন থেকে সরানো হয়েছে।\\n"
               "[B][C][FFFFFF]তার অ্যাডমিন পারমিশন বন্ধ করা হয়েছে।")
        await safe_send_message(
            XX, f"{dz(D_EYES, EYES_COLOR)}{msg}", uid, chat_id, key, iv)
        print(f"[ADMIN] revoked admin name={player_name}")
    except Exception as e:
        print(f"[ADMIN] handler error: {type(e).__name__}: {e}")
        _tb.print_exc()
        await safe_send_message(
            XX, "[B][C][FF0000]❌ Admin System-এ সমস্যা হয়েছে। আবার চেষ্টা করুন।",
            uid, chat_id, key, iv)
    return True


CACHE_FILE      = "status_cache.pkl"
CACHE_TIMEOUT   = 30

_clan_msg_key = None
_clan_msg_iv = None
_clan_msg_bot_uid = None
_clan_msg_clan_id = None
_clan_message_task = None

BADGE_VALUES = {
    "s1": 1048576,
    "s2": 32768,
    "s3": 2048,
    "s4": 64,
    "s5": 262144
}
BADGE_REQUESTS = 5
PACKET_DELAY_ULTRA_FAST = 0.1

EVO_IDS = [
    909000063, 909000075, 909040010, 909000081, 909039011,
    909045001, 909038012, 909042008, 909051003, 909035012,
    909000098, 909033002, 909037011, 909049010, 909041005,
    909038010, 909033001, 909035007, 909000090, 909000085,
    909000068, 909056007, 909056011, 909056012, 909056013,
    909056014, 909056015
]


# ═══════════════════════════════════════════════════════════════
# EMOTE SYSTEMS
# ═══════════════════════════════════════════════════════════════

GENERAL_EMOTES_MAP = {}
EMOTE_MAP          = {}
NAME_TO_EMOTE_ID   = {}
EMOTE_MENU         = {}

try:
    with open("emotes.json", "r", encoding="utf-8") as _f:
        _raw = json.load(_f)
    for _num, _info in _raw.items():
        _id   = int(_info["id"])
        _name = str(_info.get("name", f"emote_{_num}"))
        GENERAL_EMOTES_MAP[str(_num)] = _id
        EMOTE_MAP[int(_num)]          = _id
        EMOTE_MENU[str(_num)]         = _name
        _n = _name.lower().strip()
        if _n and not _n.startswith("emote_") and _n not in NAME_TO_EMOTE_ID:
            NAME_TO_EMOTE_ID[_n] = _id
    print(f"✅ Loaded {len(GENERAL_EMOTES_MAP)} emotes from emotes.json")
    print(f"✅ Built {len(NAME_TO_EMOTE_ID)} name→emote mappings")
except Exception as _e:
    print(f"❌ emotes.json load error: {_e}")

try:
    with open("emote_menu.json", "r", encoding="utf-8") as _f:
        EMOTE_MENU = json.load(_f)
except Exception:
    EMOTE_MENU = {}

NAME_EMOTES = {
    "ak": 909000063, "scar": 909000068, "mp40": 909000075,
    "m1014": 909000081, "xm8": 909000085, "famas": 909000090,
    "ump": 909000098, "m1887": 909035007, "woodpecker": 909042008,
    "groza": 909041005, "m4a1": 909033001, "thompson": 909038010,
    "g18": 909038012, "parafal": 909045001, "p90": 909049010,
    "m60": 909051003, "fist": 909037011, "ring": 909050009,
    "heart": 909038004, "love": 909000010, "dance": 909000027,
    "hello": 909000001, "hi": 909000001, "money": 909000129,
    "lol": 909000002, "sad": 909038005, "angry": 909000014,
    "chicken": 909000006, "dab": 909000005, "selfie": 909000040,
    "shower": 909051004, "flower": 909051002, "petals": 909051013,
}
NUMBER_EMOTES = GENERAL_EMOTES_MAP

# TANBIR custom /new emote sequence (1-21), kept in the exact supplied order.
NEW_EMOTE_IDS = [
    909055007, 909056005, 909056015, 909056016, 909056009,
    909056011, 909056010, 909056012, 909056003, 909056002,
    909055013, 909055005, 909055006, 909055002, 909056004,
    909056013, 909055004, 909055018, 909056007, 909055001,
    909055010,
]


def get_menu_page(page=1, per_page=6):
    try:
        items = sorted(EMOTE_MENU.items(), key=lambda x: int(x[0]))
    except Exception:
        items = list(EMOTE_MENU.items())

    total_items = len(items)
    if total_items == 0:
        return (
            "[B][C][FF0000]╔══════════════════╗\n"
            "[B][C][FF0000]║   ❌ EMPTY MENU  ║\n"
            "[B][C][FF0000]╚══════════════════╝"
        )

    total_pages = max(1, math.ceil(total_items / per_page))
    try:
        page = int(page)
    except Exception:
        page = 1
    page = max(1, min(page, total_pages))

    start = (page - 1) * per_page
    end   = start + per_page

    # Header
    text  = f"[B][C][FFD700]╔══════════════════╗\n"
    text += f"[B][C][FFD700]║  🎭 EVO MENU 🎭  ║\n"
    text += f"[B][C][FFD700]╚══════════════════╝\n"
    text += dz(D_DANCE, DANCE_COLOR)
    text += f"[B][C][00FFFF]📄 পেজ {page} / {total_pages}  •  মোট {total_items}টি\n"
    text += f"[B][C][FFFFFF]══════════════════\n"

    # Emote rows — alternating colors
    colors = ["[FF69B4]", "[00FF7F]", "[00FFFF]", "[FFFF00]", "[FF7F50]", "[BA55D3]"]
    for i, (num, name) in enumerate(items[start:end]):
        c = colors[i % len(colors)]
        text += f"[B][C][FFFFFF]◆ {c}{num:>3}[FFFFFF] ➤ {c}{name}\n"

    text += f"[B][C][FFFFFF]══════════════════\n"

    # Admin shortcuts section
    text += f"[B][C][FF4500]🔑 ADMIN COMMANDS\n"
    text += f"[B][C][FFFFFF]◈ [FFFF00]/add [uid][FFFFFF] ➤ ফ্রেন্ড অ্যাড\n"
    text += f"[B][C][FFFFFF]◈ [FFFF00]/remove [uid][FFFFFF] ➤ ফ্রেন্ড রিমুভ\n"
    text += f"[B][C][FFFFFF]◈ [FFFF00]/fd_list[FFFFFF] ➤ গেম ফ্রেন্ডদের নাম দেখাবে\n"
    text += f"[B][C][FFFFFF]◈ [FFFF00]/fd_list_rq[FFFFFF] ➤ ফ্রেন্ড রিকোয়েস্ট ওয়েটিং লিস্ট\n"
    text += f"[B][C][FFFFFF]◈ [FFFF00]/Bio [লেখা][FFFFFF] ➤ বটের বায়ো চেঞ্জ (সর্বোচ্চ 50 অক্ষর, যেকোনো লেখা)\n"
    text += f"[B][C][FFFFFF]◈ [FFFF00]/joinclan [id][FFFFFF] • [FFFF00]/guild_join [id][FFFFFF] ➤ ক্ল্যান জয়েন\n"
    text += f"[B][C][FFFFFF]◈ [FFFF00]/leaveclan[FFFFFF] • [FFFF00]/guild_leave[FFFFFF] ➤ ক্ল্যান ছাড়া\n"
    text += f"[B][C][FFFFFF]◈ [FFFF00]/on[FFFFFF]  •  [FFFF00]/off[FFFFFF] ➤ বট ON/OFF\n"
    text += f"[B][C][FFFFFF]◈ [FFFF00]/naw_admin [uid][FFFFFF] ➤ নতুন অ্যাডমিন বানান (Owner)\n"
    text += f"[B][C][FFFFFF]◈ [FFFF00]/adm_rm [uid][FFFFFF] ➤ অ্যাডমিন সরান (Owner)\n"
    text += f"[B][C][FFFFFF]══════════════════\n"

    # Navigation
    nav_parts = []
    if page > 1:
        nav_parts.append(f"[00FF00]◀ /menu {page-1}")
    nav_parts.append(f"[FFFF00]/help")
    if page < total_pages:
        nav_parts.append(f"[00FF00]/menu {page+1} ▶")
    text += f"[B][C]{'  '.join(nav_parts)}\n"
    text += f"[B][C][FF4500]━━━━━━━━━━━━━━━━━━\n"
    text += f"[B][C][00FF00]⚡ TANBIR YT TCP BOT ⚡\n"
    text += dz(D_CAT, CAT_COLOR).rstrip("\n")

    return text


# ═══════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════

def load_spam_targets():
    if os.path.exists(SPAM_TARGETS_FILE):
        with open(SPAM_TARGETS_FILE, "r") as f:
            return set(json.load(f))
    return set()


def save_spam_targets():
    with open(SPAM_TARGETS_FILE, "w") as f:
        json.dump(list(spam_targets), f)


spam_targets = load_spam_targets()


def get_random_avatar():
    avatar_list = [
        902050001, 902050002, 902050003, 902039016, 902050004,
        902047011, 902047010, 902049015, 902050006, 902049020
    ]
    return random.choice(avatar_list)


def get_random_sticker():
    sticker_packs = [
        ("1200000001", 1, 24),
        ("1200000004", 1, 15),
        ("1200000002", 1, 13),
    ]
    pack_id, start, end = random.choice(sticker_packs)
    sticker_no = random.randint(start, end)
    return f"[1={pack_id}-{sticker_no}]"


def xMsGFixinG(n):
    return '🗿'.join(str(n)[i:i + 3] for i in range(0, len(str(n)), 3))


def fix_num(number):
    fixed = ""
    count = 0
    num_str = str(number)
    for char in num_str:
        if char.isdigit():
            count += 1
        fixed += char
        if count == 3:
            fixed += "[c]"
            count = 0
    return fixed


def fixnum(num):
    num_str = str(num)
    return "[C]" + "[C]".join(num_str) + "[C]"


def dec_to_hex(decimal):
    hex_str = hex(decimal)[2:]
    return hex_str.upper() if len(hex_str) % 2 == 0 else '0' + hex_str.upper()


async def encrypt_packet(packet_hex, key, iv):
    cipher = AES.new(key, AES.MODE_CBC, iv)
    packet_bytes = bytes.fromhex(packet_hex)
    padded_packet = pad(packet_bytes, AES.block_size)
    return cipher.encrypt(padded_packet).hex()


async def nmnmmmmn(packet_hex, key, iv):
    return await encrypt_packet(packet_hex, key, iv)


# ═══════════════════════════════════════════════════════════════
# AUTH TOKEN BUILDERS
# ═══════════════════════════════════════════════════════════════

def _ob56_suffix(region):
    reg = str(region or 'BD').upper()
    return '19' if reg in ('ID', 'BD') else '14' if reg == 'IND' else '15'


def _to_bytes_key(v):
    if isinstance(v, str):
        try:
            return bytes.fromhex(v)
        except Exception:
            return v.encode()
    return v


def build_ob56_online_auth(account_uid, token, kts, key, iv, region='BD'):
    """OB56 অনলাইন সার্ভারের লগইন প্যাকেট (73xx + uid + ts + 0000 + ts + len + enc)"""
    K, V = _to_bytes_key(key), _to_bytes_key(iv)
    enc_token = AES.new(K, AES.MODE_CBC, V).encrypt(pad(token.encode("utf-8"), 16))
    uid_hex = f"{int(account_uid):016x}"
    ts_hex = f"{int(kts):08x}"
    enc_len = f"{len(enc_token):08x}"
    pkt = bytes.fromhex(f"73{_ob56_suffix(region)}{uid_hex}{ts_hex}00000000{ts_hex}{enc_len}{enc_token.hex()}")
    return pkt, enc_token


build_ob55_online_auth = build_ob56_online_auth   # পুরনো নামও কাজ করবে


def create_auth_token_chat(account_id, jwt_token, timestamp, key, iv, region='BD'):
    """OB56 চ্যাট সার্ভারের লগইন প্যাকেট (92xx + uid + ts + len + enc), hex স্ট্রিং"""
    try:
        K, V = _to_bytes_key(key), _to_bytes_key(iv)
        ct = AES.new(K, AES.MODE_CBC, V).encrypt(pad(jwt_token.encode('utf-8'), AES.block_size))
        uid_hex = f"{int(account_id):016x}"
        ts_hex = f"{int(timestamp):08x}"
        len_hex = f"{len(ct):08x}"
        return f"92{_ob56_suffix(region)}{uid_hex}{ts_hex}{len_hex}{ct.hex()}"
    except Exception as e:
        print(f"[AUTH TOKEN ERROR] {e}")
        return None


async def _keepalive_loop(writer, reg, interval):
    """সার্ভারকে নিয়মিত 'আমি আছি' সিগন্যাল — না দিলে সার্ভার কানেকশন কেটে দেয়"""
    ka = bytes.fromhex('02' + _ob56_suffix(reg))
    try:
        while True:
            if writer is None or writer.is_closing():
                return
            writer.write(ka)
            await writer.drain()
            await asyncio.sleep(interval)
    except asyncio.CancelledError:
        return
    except Exception:
        return


async def cHTypE(H):
    if not H:
        return 'Squid'
    elif H == 1:
        return 'CLan'
    elif H == 2:
        return 'PrivaTe'


async def DecodeWhisperMessage(hex_packet):
    packet = bytes.fromhex(hex_packet)
    proto = DEcwHisPErMsG_pb2.DecodeWhisper()
    proto.ParseFromString(packet)
    return proto


async def GeTSQDaTa(D):
    try:
        return D['5']['data']['1']['data'], D['5']['data']['17']['data'], D['5']['data']['31']['data']
    except KeyError:
        return None, None, None


async def get_colorful_message(message_text, message_number):
    color = "FF0000" if message_number % 2 else "FFFFFF"
    return f"[C][B][{color}]{message_text}"


# ═══════════════════════════════════════════════════════════════
# PACKET BUILDERS
# ═══════════════════════════════════════════════════════════════

async def NewClanChatPacket(message_text, key, iv, clan_id=3102281341):
    fields = {
        1: 16801068917, 2: 18, 4: 1,
        5: {
            1: 16801068917, 2: clan_id, 3: 1, 4: 'TANBIR YT TCP BOT',
            5: 1785944381, 7: 6,
            9: {
                1: message_text, 4: 301, 8: '♧TANBIR YT TCP BOT♧', 13: '',
                14: {1: 16801068917},
                18: {1: 16801068917, 3: 1, 4: ''}
            },
            10: 'ar', 13: {2: 1, 3: 1}, 14: '',
            16: int(time.time() * 1000)
        }
    }
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', key, iv)


async def AuthClan(clan_id, clan_compiled_data, key, iv):
    if isinstance(clan_compiled_data, str):
        try:
            clan_compiled_data = clan_compiled_data.encode(
                'latin-1', errors='surrogateescape'
            )
        except Exception:
            clan_compiled_data = clan_compiled_data.encode(
                'utf-8', errors='surrogateescape'
            )
    fields = {1: 3, 2: {1: int(clan_id), 2: 1, 4: clan_compiled_data}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '1201', key, iv)


async def SEndMsG(H, message, Uid, chat_id, key, iv):
    TypE = await cHTypE(H)
    if TypE == 'Squid':
        return await xSEndMsgsQ(message, chat_id, key, iv, region or "BD")
    elif TypE == 'CLan':
        try:
            return await xSEndMsg(message, 1, chat_id, chat_id, key, iv)
        except Exception as e:
            print(f"Guild old packet error, fallback: {e}")
            return await NewClanChatPacket(message, key, iv, chat_id)
    elif TypE == 'PrivaTe':
        return await xSEndMsg(message, 2, Uid, Uid, key, iv)


async def SEndPacKeT(OnLinE, ChaT, TypE, PacKeT):
    if TypE == 'ChaT' and ChaT:
        whisper_writer.write(PacKeT); await whisper_writer.drain()
    elif TypE == 'OnLine':
        online_writer.write(PacKeT); await online_writer.drain()


async def safe_send_message(chat_type, message, uid, chat_id, key, iv, max_retries=3):
    for attempt in range(max_retries):
        try:
            packet = await SEndMsG(chat_type, message, uid, chat_id, key, iv)
            if packet:
                await SEndPacKeT(whisper_writer, online_writer, 'ChaT', packet)
                return True
        except Exception as e:
            print(f"❌ Send fail (attempt {attempt+1}): {e}")
            if attempt < max_retries - 1:
                await asyncio.sleep(0.5)
    return False


async def send_long_message(chat_type, text, uid, chat_id, key, iv, max_chars=420, delay=0.2):
    """বড় মেসেজকে লাইন ধরে ছোট টুকরো করে পাঠায় (গেম চ্যাট বড় মেসেজ ড্রপ করে)।"""
    chunks, cur = [], ""
    for line in str(text).split("\n"):
        if cur and len(cur) + len(line) + 1 > max_chars:
            chunks.append(cur)
            cur = line
        else:
            cur = f"{cur}\n{line}" if cur else line
    if cur:
        chunks.append(cur)
    sent = 0
    for ch in chunks:
        ok = await safe_send_message(chat_type, ch, uid, chat_id, key, iv)
        if ok:
            sent += 1
        else:
            print(f"❌ send_long_message: chunk failed ({len(ch)} chars)")
        await asyncio.sleep(delay)
    return sent == len(chunks)


# ═══════════════════════════════════════════════════════════════
# WELCOME (Fixed Boxes)
# ═══════════════════════════════════════════════════════════════

HELP_DELAY = 0.1
WELCOME_DELAY = 1
WELCOME_COOLDOWN = 10

WELCOME_TEXT = bunny_frame(
    "[FFD700][B][C]      ✦ TANBIR YT ✦\n"
    "[FFFFFF][B][C]      WELCOME TO TANBIR YT TCP BOT\n"
    "[FFD700][B][C]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "[00FF00][B][C] Menu dekhte chaile [FF00FF]/help[00FF00] likhun",
    frame_color="FF69B4",
)
WELCOMED = {}


async def send_welcome(chat_code, key, iv, delay=None):
    now = time.time()
    last = WELCOMED.get(chat_code)
    if last and now - last < WELCOME_COOLDOWN:
        return
    WELCOMED[chat_code] = now
    await asyncio.sleep(WELCOME_DELAY if delay is None else delay)
    await safe_send_message(0, WELCOME_TEXT, None, chat_code, key, iv)


# ═══════════════════════════════════════════════════════════════
# ⭐ CLAN AUTO MESSAGE ⭐
# ═══════════════════════════════════════════════════════════════

async def clan_message_loop():
    # Disabled: unwanted recurring clan message removed.
    return


# BANNER FUNCTIONS
# ═══════════════════════════════════════════════════════════════

async def base_to_hex(number):
    hex_str = hex(number)[2:]
    if len(hex_str) % 2 != 0:
        hex_str = '0' + hex_str
    return hex_str.upper()


async def DEVIL(client_id, key, iv):
    banner_text = f"""   
.
.
.
[B][C][00FF00]★  T A N B I R   B O T ★
[FF0000]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][FF9900]D O N E   H A C K I N G
[B][C][E75480]Y O U R   A C C O U N T
[81DACA]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][FF0000]F U C K   Y O U
[CCFFCC]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][81DACA]P O W E R E D   B Y   T A N B I R
[FFFF00]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][00FF00]T I K   T O K   I D
[B][C][FFFFFF]Tik Tok ID :TANBIR YT
[00008B]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][81DACA]I F   Y O U   D O N T   F O L L O W   M E
[B][C][FF0000]I   W I L L   B A N   Y O U R   A C C O U N T
        """
    fields = {
        1: 5,
        2: {1: int(client_id), 2: 1, 3: int(client_id), 4: banner_text}
    }
    packet = await CrEaTe_ProTo(fields)
    packet_hex = packet.hex()
    encrypted_packet = await EnC_PacKeT(packet_hex, key, iv)
    header_length = len(encrypted_packet) // 2
    header_length_final = await DecodE_HeX(header_length)
    if len(header_length_final) == 2:
        final_packet = "0515000000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 3:
        final_packet = "051500000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 4:
        final_packet = "05150000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 5:
        final_packet = "0515000" + header_length_final + encrypted_packet
    else:
        final_packet = "0515000000" + header_length_final + encrypted_packet
    return bytes.fromhex(final_packet)


async def DEVIL1(client_id, key, iv):
    gay_text = f"""   
.
.
.
[B][C][00FF00]★  T A N B I R   B O T ★
[FF0000]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][FF9900]D O N E   H A C K I N G
[B][C][E75480]Y O U R   A C C O U N T
[81DACA]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][FF0000]F U C K   Y O U
[CCFFCC]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][81DACA]P O W E R E D   B Y   T A N B I R
[FFFF00]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][00FF00]T I K   T O K   I D
[B][C][FFFFFF]Tik Tok ID :TANBIR YT
[00008B]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][81DACA]I F   Y O U   D O N T   F O L L O W   M E
[B][C][FF0000]I   W I L L   B A N   Y O U R   A C C O U N T
        """
    fields = {1: int(client_id), 2: 5, 4: 50, 5: {1: int(client_id), 2: gay_text}}
    packet = await CrEaTe_ProTo(fields)
    packet_hex = packet.hex()
    encrypted_packet = await EnC_PacKeT(packet_hex, key, iv)
    header_length = len(encrypted_packet) // 2
    header_length_final = await DecodE_HeX(header_length)
    if len(header_length_final) == 2:
        final_packet = "0515000000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 3:
        final_packet = "051500000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 4:
        final_packet = "05150000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 5:
        final_packet = "0515000" + header_length_final + encrypted_packet
    else:
        final_packet = "0515000000" + header_length_final + encrypted_packet
    return bytes.fromhex(final_packet)


# ═══════════════════════════════════════════════════════════════
# bot_core.py (2/3) — TANBIR YT TCP BOT SUPER BOT
# © 2025 TANBIR YT TCP BOT — All rights reserved
# ═══════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════
# BADGE COMMAND FUNCTIONS
# ═══════════════════════════════════════════════════════════════

async def request_join_with_badge(target_uid, badge_value, key, iv, region):
    fields = {
        1: 33,
        2: {
            1: int(target_uid),
            2: region.upper(),
            3: 1,
            4: 1,
            5: bytes([1, 7, 9, 10, 11, 18, 25, 26, 32]),
            6: "iG:[C][B][FF0000] welcome to TANBIR YT TCP BOT",
            7: 330,
            8: 1000,
            10: region.upper(),
            11: bytes([49, 97, 99, 52, 98, 56, 48, 101, 99, 102, 48, 52, 55, 56, 97, 52, 52, 50, 48, 51, 98, 102, 56, 102, 97, 99, 54, 49, 50, 48, 102, 53]),
            12: 1,
            13: int(target_uid),
            14: {
                1: 2203434355,
                2: 8,
                3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"
            },
            16: 1,
            17: 1,
            18: 312,
            19: 46,
            23: bytes([16, 1, 24, 1]),
            24: int(get_random_avatar()),
            26: "",
            28: "",
            31: {
                1: 1,
                2: int(badge_value)
            },
            32: int(badge_value),
            34: {
                1: int(target_uid),
                2: 8,
                3: bytes([15, 6, 21, 8, 10, 11, 19, 12, 17, 4, 14, 20, 7, 2, 1, 5, 16, 3, 13, 18])
            }
        },
        10: "en",
        13: {
            2: 1,
            3: 1
        }
    }
    packet = (await CrEaTe_ProTo(fields)).hex()
    if region.lower() == "ind":
        packet_type = '0514'
    elif region.lower() == "bd":
        packet_type = "0519"
    else:
        packet_type = "0515"
    return await GeneRaTePk(packet, packet_type, key, iv)


async def handle_badge_command(cmd, inPuTMsG, uid, chat_id, key, iv, region, chat_type):
    parts = inPuTMsG.strip().split()
    if len(parts) < 2:
        error_msg = f"[B][C][FF0000]❌ Usage: /{cmd} (uid)\nExample: /{cmd} 123456789\n"
        await safe_send_message(chat_type, error_msg, uid, chat_id, key, iv)
        return
    target_uid = parts[1]
    badge_value = BADGE_VALUES.get(cmd, 1048576)
    if not target_uid.isdigit():
        error_msg = f"[B][C][FF0000]❌ Please write a valid player ID!\n"
        await safe_send_message(chat_type, error_msg, uid, chat_id, key, iv)
        return
    total_requests = BADGE_REQUESTS
    packet_delay = PACKET_DELAY_ULTRA_FAST
    badge_names = {
        's1': 'Craftland Badge 🏆',
        's2': 'New V-Badge 🔥',
        's3': 'Moderator Badge 👮',
        's4': 'Small V-Badge ⚡',
        's5': 'Pro Badge 💎'
    }
    badge_name = badge_names.get(cmd, 'Unknown Badge')
    initial_msg = f"[B][C][1E90FF]🌀 {badge_name}\n🎯 Target: {target_uid}\n📦 Requests: {total_requests}\n⚡ Speed: {packet_delay}s\n"
    await safe_send_message(chat_type, initial_msg, uid, chat_id, key, iv)
    try:
        leave_packet = await ExiT(None, key, iv)
        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', leave_packet)
        await asyncio.sleep(0.3)

        join_packet = await request_join_with_badge(target_uid, badge_value, key, iv, region)
        for i in range(total_requests):
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', join_packet)
            await asyncio.sleep(packet_delay)

        success_msg = f"[B][C][00FF00]✅ {badge_name} COMPLETE!\n🎯 Target: {target_uid}\n📦 Sent: {total_requests} requests\n⚡ Speed: {packet_delay}s\n"
        await safe_send_message(chat_type, success_msg, uid, chat_id, key, iv)
    except Exception as e:
        error_msg = f"[B][C][FF0000]❌ Error in /{cmd}: {str(e)}\n"
        await safe_send_message(chat_type, error_msg, uid, chat_id, key, iv)


async def Room_Spam(Uid, Rm, Nm, K, V):
    badge_sequence = [1048576, 32768, 2048, 64, 262144]
    badge_index = 0
    for i in range(3000):
        try:
            current_badge_value = badge_sequence[badge_index % 5]
            fields = {
                1: 78,
                2: {
                    1: int(Rm), 2: "iG:[C][B][FF0000] welcome to TANBIR YT TCP BOT", 3: {2: 1, 3: 1},
                    4: 330, 5: 6000, 6: 201,
                    10: int(get_random_avatar()), 11: int(Uid), 12: 1,
                    15: {1: 1, 2: current_badge_value}, 16: current_badge_value,
                    18: {1: 11481904755, 2: 8, 3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"},
                    31: {1: 1, 2: current_badge_value}, 32: current_badge_value,
                    34: {1: int(Uid), 2: 8, 3: bytes([15, 6, 21, 8, 10, 11, 19, 12, 17, 4, 14, 20, 7, 2, 1, 5, 16, 3, 13, 18])}
                }
            }
            spam_packet = await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0e15', K, V)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', spam_packet)
            badge_index += 1
            await asyncio.sleep(PACKET_DELAY_ULTRA_FAST)
        except Exception:
            await asyncio.sleep(0.1)
    return True


# ═══════════════════════════════════════════════════════════════
# FULL PACKET BUILDERS
# ═══════════════════════════════════════════════════════════════

async def JoinSq_original(code, K, V):
    skinz = {
        1: 4,
        2: {
            4: "\u0001\u0007\t\n\u000b\u0012\u0019 '",
            5: str(code),
            6: 6,
            8: 1,
            9: {
                1: "08FFF3BE903F27DF0203110111110000006B0003006800169194106F13CF106E4676251411010404dfe9e8b5ca3ca4f96a3119c00000004f03060301cacfa16d",
                2: 130,
                3: "tY_S\u0013\b\u0001M\u0002\u0000T\u0000\u0005\u000e\b\t\u0002\u0000\u0003U\u0003\u0001V\u000fR\u000e\tRQ\u0002\u0004\u0005US\u0003XS\u0005\u0001\u0002\u0011\u0001\u0002JuTAEN\u001e\u0002\u001c\u0002\u001f\u0013\b\u0003M\u001cDbz_Q@}p_QOgsC\u001dYVI\u0004UAAj_ga\u0004\u0012\u0000K\u001d\u0007_t\u0019b\bCx\u0002UeGat\u001fTTCBLER`\u0006\u0001\r\f\u0012\u0006\u0005N^^\u0002acH~r\u0004_\u0003RO|\u000bcd_@~`Rnqrgh\n\u0015\nL\\Nh\u0000~G\u000et\u0000eb]VQ\u0006t^F[ZIGxCdZD\u000b\u0011\u0002OA~LP@\u000fcSDyATQApaT^{|wa]\\\u0001E\u000f\u0013\nJfxve}\u0004J\u0003c{YL\u0007^^yDYQf\bhe\u0005_wg\r\u0010\u0007\bEHpX@||\u0002Z\\uTGyA\u0001JP\u0005t~VkTE\u0000J\\\u000b\u0013\nMr\u0018zTzK}qE]vnvwROuheYvwduvQ\r\u001a\u0005M\u0006z\u001dfXfzvHFc~dXUz}O\u001aB\u0005t\u0002i\u001co_\u0004\u0012\u0003\u0007J\u0006b\u0003\u000eqlfvbEstgu~wB\u0001v@`yI\u0002ZPx\f\u0014\u0003NR\u0002yBZvuD_cd\u0004q]lH]\u0007bD}pCe\t\u0004t\n",
                4: "w^_R", 6: 11, 7: "\u0014\u0004aqrg\u0015\u0013", 8: "1.132.1", 9: 3, 10: 2,
                11: "\u0003bbSQ6wxegh9qAdV2KyoVleA17yPmYF+yTnOrl+JMknmppeUBe5ZsiHueP2mZZ4KOs6b2Ail1S9z3qIeU9hGFZ2M6PP39/zjIc/RFVPAkgDagySswMVmYaPhkzU5IqNPow2843fyQUz9xI10NdMhl1WiI4Y6wCXBotiUS9wSgujQ4j0fWXUyklCxBWo8r27hyoGSVrPdTPXFMnJJpPRRFFmWqc3fWvMg+BNfxSRJOZRSrkzG0nNvSIJ4uZB2pqAlHIPEYx7bI6zsgwUVDiLZJKTUTyuCGbOd1DegDUFfazFesTG1LJknT5WhgzCsrBIy+f2l+LeJe5DW7wEwNaHambM7ECXcJcLIhB9kJJsW0tFvXkk3HSdcQ8N1K6wjSKWhpkW0kV8Zrjj0jkhS/7AZ6T9GJRIA827YDtTorBvbx1UkXjYrqYI1nSa2GaMexGnqlurc5DE3v1R+mUBI9GqmjEPgTSYVBxyeCdQMHaMXGtspAhvkiO84ToU87sP45pylDEfFOVoc/rcmdzWeqlYPsv6txKRtIHcb0cO+MoVShoU8ZUVRDF3znbqzVrscPIfplBaa79lwvQqzRubLl9XY="
            },
            11: {1: "IDC4", 2: 281, 3: "ME"},
            13: "fr", 16: "7OR\u0019", 20: "\b\u0015", 27: "\bH\u0010\u0003"
        }
    }
    return await GeneRaTePk((await CrEaTe_ProTo(skinz)).hex(), '0515', K, V)


async def SKANHAIYAAccepted(uid, code, K, V, region):
    fields = {
        1: 4,
        2: {
            1: int(uid), 3: int(uid),
            4: "rYUW\u0017\t\u0007NR\u000f\u0005\u0004\\W\u0002\u000fV\u0004TPQ\u0003\u000f\u0005\u0004]\u0005\u000b\u0000\u0002W\u0005\r\nVY\u0004\u0007\u0007\u0007\u0017\u0001\bNQ\fS\u0005\u000e\u0006\f\u0005\rT\u0002\r\u0000TS\u0007U\u0004X\u0006RY\u0005\u0003\u0003SW\u0000\u000eQ\u0000^\u0014\u0003\u0004JXS\u000f\u0000g{gqfePblEZJp{_xU\bmQW\f\u0007\u000f\u0015\u0007H\\U^CHXh@Ax`\u000f~\rPN~Nz\\\u001fr_ckPU\u000b\u0015\u0005\u0003Ekfp\u007fcY\u0001nWV\u0002\u0005azE~N\u0007HTg\u0007w}@\u0002{\t\u0013\u0001NeNP]DUf|]ugINs{\u0001\\rAgB_\u0004fA]\u0004\r\u001a\u0000HpOv\\\u0005|gS\u0019\\A\u007fWW\u0003\u007fTqFGi\u0004Qr\u0019dW\u0004\u0011\rD\u0002yeZ]A\u0016a\u0007Ungeg\u0007E\\P\u001b\u000b\u0004\u0005dd\ff\r\u000f\u0017\t\u000fNRyZd\u0012tZ\fe\u0007AGv\u007fw]{P\u001c\u007f\u000ff\u0005ZJK\u0004\u0005\u0014\u0001Jgq\u001frymsB\u0001\u000fd`\u001bj~[}\u0004SDZ|IxKB\u0000\n\u0011\u0002J^`tjYN\u0007WQdE[PQ\u0002_{VP`S\t\u007f\u001dP\n\u000f\u000f\u0015\u0004\u0004L{V\u0003@yP[rgJ{Hpk\u0001\u000bw\u0001Agt_\u0003HxPc\u000b\u0017\u0005E`y\ngWoy\u0006S{A\u001b``Y\u0002Xzw}dDWOKsg\t\u0013\u000eNf\u000e\\`\u0005AwJc\u0003BM\u0001^\u0000R\u0002Qoh]tbS~`G\r\u001a\u0004HibAQ\u000f^XNt~kDUWaeaNqcLQ]Py[G\u0004",
            8: 1,
            9: {
                1: "08FBA33CFF105FDD02030A01111100000003000100020000B687046B0D6D2083467625141101030175a63c900e748c3f6a311e04000000ff00040202cacfa16d",
                2: 197,
                3: "735154531406054a035305025a0e50560f5100040250020f5e0401520653000303505e0d520302501500064d705548424e1f051a001e12040a441d45677f5a56477574565e4f6274451d585849005a4f456d5b64670c1400496d017842740c670100040069536e72586c02016e657e566b524403081500044d0d515b637f757c19095c7c510b00417f565e5e066f5b584d6e02400a160e4d58496d0177400e750763605c575d0f7d5f475e5f4c407f4b60534b0b140549751e66407a4860726e44400e6103557e515c646f43577106077b60051b0f4b4e474e58457e4f615c01406000051e0361516e7b67614e040102540c1609004a0e40730f62517f446a135179507e706850547f7e7a67795553597c0a1206445b456640046265725c4d505d446d50737b7c42035970486370645e0b12034d506f5c7a1c554f574b0e765a0f0a7364505203477569456c6c420f0a1604014b647149136c186f795f5d78755e550e7842545e53747b08705f7f5d0a14004a08666b5a5b5f00045c7f5e584d72584262705f56055c61475564790515004b76514178587f52797a0f077a070953507d7f4d784f794f667b4256081b0e4a75627d4778417a06717574747c4c78557b4b7a0a697f0e714573600a",
                4: "{Y_R", 6: 13, 7: "1c6f017306741513", 8: "2.126.22", 9: 2, 10: 1,
                11: "036262535136784d584e38742b416456324b796f566c6537392f763672324d4773683377706379634f6b6b6f7447397934523930517432797246474c464c624c777a7747344d4d5257623146756d2b6556777a62597736743973492b787059612f55596e43465a59485235713348705830306c485a6f3632565145574e7145705866414c38734a754646575247386d376f5444566a4c484c576e714c52576f4e653236437a734c346a4144482b71694b55384d71476c5936546669544863716c487a345568463869396a365233366d49774b71746c36714f797568513854367945714b69742f45466d2b3636634b787649304f384d6c41385166454b6253467366477a2f30684e6a543873305369722f3962635a2f4679376c752f61632f366765704d415734566b442b36374f535756473665377a775a79312b797a42334b70632b7571782b577437414d39727761644439575765704570567849526d66654f5847627775787a68574b5664344c49586f415a364b387063647450627953575857455135706a542b653669365a2f6177444a3179356f774d5a534f64487262392b7877424a4d444f7848565a7a483372547a30314a316738517675466b656c3042433746473630683456427041494457487956684e794b4f5145507139467a4a6272686b316146306768766578512f6a2f484767426a5268675134645243372b477a5a687a2b77505967376454746f2b494d56363774642b54435653314234346b4148395a6d415872763758615941626477644e664f533170484875736b7336346f72463452534d3772656345417661484e61484854314c5545686e786a5a616d4d4f303d"
            },
            10: str(code),
            11: {1: "IDC3", 2: 84, 3: "BD"},
            13: "en", 16: "374f5219",
            20: {1: 21}, 23: "a_1477547277882450725", 27: {1: 2, 2: 8}
        }
    }
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', K, V)


async def accept_squad_invite(group_id, joiner_account_id, invitee_type, key, iv, region="bd"):
    fields = {1: 38, 2: {1: int(group_id), 2: int(joiner_account_id), 8: int(invitee_type)}}
    pkt_type = '0514' if region.lower() == "ind" else ('0519' if region.lower() == "bd" else '0515')
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), pkt_type, key, iv)


async def leave_channel_req(channel_id, channel_type, key, iv):
    fields = {1: 4, 2: {1: int(channel_id), 2: int(channel_type), 3: "en"}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '1215', key, iv)


async def SPamSqForSpm(Uid, K, V):
    same_value = random.choice([4096, 16384, 8192])
    fields = {
        1: 33,
        2: {
            1: int(Uid), 2: "ME", 3: 1, 4: 1,
            5: bytes([1, 7, 9, 10, 11, 18, 25, 26, 32]),
            6: "TT:[C][B][FF0000] TANBIR YT",
            7: 330, 8: 1000, 10: "ME",
            11: bytes([49,97,99,52,98,56,48,101,99,102,48,52,55,56,97,52,52,50,48,51,98,102,56,102,97,99,54,49,50,48,102,53]),
            12: 1, 13: int(Uid),
            14: {1: 2203434355, 2: 8, 3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"},
            16: 1, 17: 1, 18: 312, 19: 46,
            23: bytes([16, 1, 24, 1]),
            24: await xBunnEr(), 26: "", 28: "",
            31: {1: 1, 2: same_value}, 32: same_value,
            34: {1: int(Uid), 2: 8, 3: bytes([15,6,21,8,10,11,19,12,17,4,14,20,7,2,1,5,16,3,13,18])}
        },
        10: "en", 13: {2: 1, 3: 1}
    }
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', K, V)


async def GhostPakcet(player_id, nm, secret_code, key, iv):
    fields = {
        1: 61,
        2: {
            1: int(player_id),
            2: {
                1: int(player_id), 2: 1159,
                3: f"[b][c]{get_random_color()}{nm}", 5: 12, 6: 999, 7: 1,
                8: {2: 1, 3: 1}, 9: 3
            },
            3: secret_code
        }
    }
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', key, iv)


async def xSKINZxLag(K, I):
    return await GeneRaTePk((await CrEaTe_ProTo({1: 15, 2: {1: 804266360, 2: 1}})).hex(), '0515', K, I)


async def xBaNchaTxSkInZ(uidd, K, V):
    return await GeneRaTePk((await CrEaTe_ProTo({1: 3, 2: {1: int(uidd), 3: "fr", 4: "1750728024661459697_3qind8eeqs"}})).hex(), '1215', K, V)


async def create_lw5_packet1(key, iv):
    fields = {
        1: 1,
        2: {
            2: "0b", 3: 43, 4: 1, 5: "en",
            8: {1: "IDC3", 2: 109, 3: "BD"},
            9: 1, 10: "01090a0b12192027", 11: 1, 13: 1,
            14: {
                1: "08FBA33CFF11B915020FEB099999000002BF000C02B3024798E574700E9B7471467625142200004375a63c900e748c3f6a311e04000000ff42002b09cacfa16d",
                2: 1023,
                3: "715c5f561b06054a03530500570555590f5100040250000255010e520653000303525306570c02501500064d72584347411f051a001e1206074f184a677f5a564775765b554a6d74451d58584902574440625b64670c14004b600a7d4d740c670100040264586b7d586c02016e657c5b60574b03081500044d60795258726206047f04600f405b18710347746242085f055442530a160e4d58496f0c7c4501750763605c575f02765a485e5f4c407f4b625e400e1b054973535b40655e5151566e6507797e6b47727a1c6e455762637d650708100a447e704c1e530200437a604b66065d595f58444c5a06095a6c44677a0c14040b4f705b7d75624374067840416d60067353017f5972506356014354680a12044950406940046265725c4f5d56416250737b7c42035b7d43667f645e0b12034d5262577f13554f574b0e76580201766b50520347756947616747000a1604014b6473441869176f795f5d78755c58057d4d545e53747b08725274580514004a08666b585654050b5c7f5e584d725a4f69755056055c61475566740e100f4b76514178587d5f727f00077a070953507f72467d40794f667b42560a16054f7a627d4778417a047c7e717b7c4c78557b4b7807627a01714573600a",
                4: "{Y_R", 6: 13, 7: "136601706b6f54001513", 8: "2.126.20", 9: 2, 10: 1,
                11: "0362625351367a6e2f56386835416456324b796f566c576a3265735033734558335070623443526c656c47355732327673496e477a425a49677375684a664336766942532f4277526d3632374a624a724c562b586b664c516c6749424634615664544e34473869494c456e4c7643347754354670754e66444b7746367765466d675a2b2b36704d57694549677343415756457144554a454d737271515a306b544266635a45334959485661774d5332622b4f6b5a477a755171576e3645624c6a3932646c31307754614d55714e355556796742506f454572376651673249754332545a773333796c71493838627562512f6e425072353577785436617955544d63624d2b756d4542345a736c5165504d58725365737864622f30577967786849384a352f73484f685730494a49643450534b6d6a41734b315251495257634c35646355554b457a6d33334475735877384a5267483364412b66414b336433726a4241317954327451326c2f73584c6d4b4b6456707062624b4f3272694c384947382b634a3863506533314241456d517876744f495631323658394c4b35414c6a38533631526d6159617077676e4579724a5a7a624d4c596c3542554b6d7934473546334c6152454c4e6d726a684f557065462f39686f64356c526378623250777244566d455665715355764a456548644e375279344c707035563466392f6f6d3837426b5a6c6159364c5439396b5579554266434c5538647a4a2b43655a35784a44585064654a51686e46496945506e7a506d32334b637a2b512b384a51307a522b5a5a41762b694873454748516a536e61467862356a517a526c374f5a793241385731437263513d"
            },
            19: 329, 21: "374f5219", 24: {1: 21}, 27: "a_1477547277882450725"
        }
    }
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', key, iv)


async def create_lw5_packet2(key, iv):
    return await GeneRaTePk(
        (await CrEaTe_ProTo({1: 17, 2: {1: 17165783357, 2: 1, 3: 4, 4: 6100, 5: b'\x1a', 8: 5, 13: 329}})).hex(),
        '0515', key, iv
    )


async def send_sticker_packet(target_uid, chat_id, key, iv, nickname="TANBIR YT TCP BOT"):
    try:
        sticker_value = get_random_sticker()
        fields = {
            1: 1,
            2: {
                1: int(target_uid), 2: int(chat_id),
                5: int(time.time()),
                8: f'{{"StickerStr" : "{sticker_value}", "type":"Sticker"}}',
                9: {
                    1: f"[C][B][FF0000]{nickname}", 2: get_random_avatar(), 4: 330, 5: 827001007,
                    8: "TANBIR YT TCP BOT TEAM", 10: 1, 11: 66, 12: 66, 13: {1: 2},
                    14: {1: 1158053040, 2: 8, 3: b"\x10\x15\x08\x0a\x0b\x15\x0c\x0f\x11\x04\x07\x02\x03\x0d\x0e\x12\x01\x05\x06"}
                },
                10: "en", 13: {2: 2, 3: 1}, 14: {}
            }
        }
        packet_hex = (await CrEaTe_ProTo(fields)).hex()
        encrypted = await encrypt_packet(packet_hex, key, iv)
        pl = len(encrypted) // 2
        hl = f"{pl:04x}"
        prefix = "121500" + ("0" * (6 - len(hl)))
        return bytes.fromhex(prefix + hl + encrypted)
    except Exception as e:
        print(f"❌ Sticker error: {e}")
        return None


async def animation_packet(animation_id, key, iv):
    fields = {1: 88, 2: {1: {1: int(animation_id)}}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    pl = len(encrypted) // 2
    hl = format(pl, 'x')
    final = "051500" + "0" * (6 - len(hl)) + hl + encrypted
    return bytes.fromhex(final)


async def Look_Changer(bundle_id, key, iv, look_type=1, region="bd"):
    fields = {1: 88, 2: {1: {1: bundle_id, 2: look_type}, 2: 2}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    hl = await DecodE_HeX(len(encrypted) // 2)
    if region.lower() == "ind":
        pt = "0514"
    elif region.lower() == "bd":
        pt = "0519"
    else:
        pt = "0515"
    if len(hl) == 2:
        h = f"{pt}000000"
    elif len(hl) == 3:
        h = f"{pt}00000"
    elif len(hl) == 4:
        h = f"{pt}0000"
    elif len(hl) == 5:
        h = f"{pt}000"
    else:
        h = f"{pt}000000"
    return bytes.fromhex(h + hl + encrypted)


async def banecipher(target_uid, key, iv):
    banner_text = ".\n.\n.\n[b][FF0000]TANBIR YT TCP BOT[FFFFFF] ⚡\n.\n.\n."
    fields = {1: 5, 2: {1: int(target_uid), 2: 1, 3: int(target_uid), 4: banner_text}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    hl = await DecodE_HeX(len(encrypted) // 2)
    if len(hl) == 2:
        f = "0515000000"
    elif len(hl) == 3:
        f = "051500000"
    elif len(hl) == 4:
        f = "05150000"
    elif len(hl) == 5:
        f = "0515000"
    else:
        f = "0515000000"
    return bytes.fromhex(f + hl + encrypted)


async def banecipher1(target_uid, key, iv):
    gay_text = ".\n.\n.\n[b][FF0000]TANBIR YT TCP BOT ⚡[FFFFFF]\n.\n.\n."
    fields = {1: int(target_uid), 2: 5, 4: 50, 5: {1: int(target_uid), 2: gay_text}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    hl = await DecodE_HeX(len(encrypted) // 2)
    if len(hl) == 2:
        f = "0515000000"
    elif len(hl) == 3:
        f = "051500000"
    elif len(hl) == 4:
        f = "05150000"
    elif len(hl) == 5:
        f = "0515000"
    else:
        f = "0515000000"
    return bytes.fromhex(f + hl + encrypted)


async def convert_kyro_to_your_system(target_uid, chat_id, key, iv, nickname="welcome to TANBIR YT TCP BOT", title_id=None):
    try:
        if title_id is None:
            available_titles = [905090075, 904990072, 904990069, 905190079, 904090014, 904090015,
                                904090024, 904090025, 904090026, 904090027, 904990070, 904990071]
            title_id = random.choice(available_titles)
        fields = {
            1: 1,
            2: {
                1: int(target_uid), 2: int(chat_id),
                5: int(time.time()),
                8: f'{{"TitleID":{title_id},"type":"Title"}}',
                9: {
                    1: f"[C][B][FF0000]{nickname}", 2: get_random_avatar(), 4: 330, 5: 827001007,
                    8: "TANBIR YT TCP BOT TEAM", 10: 1, 11: 1, 13: {1: 2},
                    14: {1: 1158053040, 2: 8, 3: b"\x10\x15\x08\x0a\x0b\x15\x0c\x0f\x11\x04\x07\x02\x03\x0d\x0e\x12\x01\x05\x06"}
                },
                10: "en", 13: {2: 2, 3: 1}, 14: {}
            }
        }
        packet_hex = (await CrEaTe_ProTo(fields)).hex()
        encrypted = await encrypt_packet(packet_hex, key, iv)
        pl = len(encrypted) // 2
        hl = f"{pl:04x}"
        prefix = "121500" + ("0" * (6 - len(hl)))
        return bytes.fromhex(prefix + hl + encrypted)
    except Exception as e:
        print(f"❌ Title error: {e}")
        return None


# ═══════════════════════════════════════════════════════════════
# 3bot_core.py — TANBIR YT TCP BOT SUPER BOT (Loops)
# ═══════════════════════════════════════════════════════════════

async def spm_loop(uid, key, iv, interval=0.5):
    while True:
        try:
            if online_writer is not None:
                packet = await SPamSqForSpm(uid, key, iv)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', packet)
            else:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"spm_loop error for {uid}: {e}")
        await asyncio.sleep(interval)


async def ban_loop(key, iv, interval=0.5):
    global ban_running, ban_targets
    ban_running = True
    while ban_running:
        if online_writer is not None and ban_targets:
            for uid in list(ban_targets):
                try:
                    ban_pkt = await xBaNchaTxSkInZ(uid, key, iv)
                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', ban_pkt)
                except Exception as e:
                    print(f"Ban error: {e}")
        await asyncio.sleep(interval)


async def evo_gun_cycle(uids, evo_ids_list, key, iv, region):
    global evo_cycle_running
    cc = 0
    while evo_cycle_running:
        cc += 1
        for emote_id in evo_ids_list:
            if not evo_cycle_running:
                break
            for uid_str in uids:
                try:
                    H = await Emote_k(int(uid_str), int(emote_id), key, iv, region)
                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
                except Exception as e:
                    print(f"Emote error: {e}")
            if evo_cycle_running:
                for i in range(5):
                    if not evo_cycle_running:
                        break
                    await asyncio.sleep(1)
        if evo_cycle_running:
            await asyncio.sleep(2)


async def new_emote_cycle(uid, key, iv, region):
    """Send the 21 configured emotes to this bot account in sequence until stopped."""
    global new_emote_cycle_running
    while new_emote_cycle_running:
        for emote_id in NEW_EMOTE_IDS:
            if not new_emote_cycle_running:
                break
            try:
                packet = await Emote_k(int(uid), int(emote_id), key, iv, region)
                if packet and online_writer:
                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', packet)
            except Exception as exc:
                print(f"/new emote cycle error ({emote_id}): {exc}")
            # Keep a short pause between emotes and avoid flooding the game connection.
            for _ in range(5):
                if not new_emote_cycle_running:
                    break
                await asyncio.sleep(1)


async def fast_emote_spam(uids, emote_id, key, iv, region):
    global fast_spam_running
    count = 0
    while fast_spam_running and count < 25:
        for uid in uids:
            try:
                H = await Emote_k(int(uid), int(emote_id), key, iv, region)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
            except Exception:
                pass
        count += 1
        await asyncio.sleep(0.1)


async def custom_emote_spam(uid, emote_id, times, key, iv, region):
    global custom_spam_running
    count = 0
    while custom_spam_running and count < times:
        try:
            H = await Emote_k(int(uid), int(emote_id), key, iv, region)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
            count += 1
            await asyncio.sleep(0.1)
        except Exception:
            break


async def reject_spam_loop(target_uid, key, iv):
    global reject_spam_running
    count = 0
    while reject_spam_running and count < 150:
        try:
            p1 = await banecipher1(target_uid, key, iv)
            p2 = await banecipher(target_uid, key, iv)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', p1)
            await asyncio.sleep(0.1)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', p2)
            count += 1
            await asyncio.sleep(0.2)
        except Exception as e:
            print(f"Reject error: {e}")
            break
    return count


async def msg_spam_loop(message_text, times, chat_id, key, iv, region):
    global msg_spam_running
    count = 0
    while msg_spam_running and count < times:
        try:
            colorful = await get_colorful_message(message_text, count + 1)
            msg_packet = await xSEndMsgsQQ(colorful, int(chat_id), key, iv)
            if msg_packet and whisper_writer:
                await SEndPacKeT(whisper_writer, online_writer, 'ChaT', msg_packet)
                count += 1
                await asyncio.sleep(0.1)
        except Exception as e:
            print(f"Msg error: {e}")
            break
    return count


async def xSEndMsgsQQ(Msg, id, K, V):
    fields = {
        1: id, 2: id, 4: Msg, 5: 1756580149, 7: 2, 8: 904990072,
        9: {
            1: "TANBIR YT TCP BOT - C4", 2: get_random_avatar(), 4: 330, 5: 1001000001,
            8: "TANBIR YT TCP BOT - C4", 10: 1, 11: 1, 13: {1: 2},
            14: {1: 1158053040, 2: 8, 3: "\u0010\u0015\b\n\u000b\u0015\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"}
        },
        10: "en", 13: {2: 2, 3: 1}
    }
    Pk = (await CrEaTe_ProTo(fields)).hex()
    Pk = "080112" + await EnC_Uid(len(Pk) // 2, Tp='Uid') + Pk
    return await GeneRaTePk(Pk, '1201', K, V)


async def send_wave_messages(message_text, repeats, chat_id, key, iv, region):
    global msg_spam_running
    count = 0
    total_cycles = 0
    while msg_spam_running and total_cycles < repeats:
        try:
            for i in range(1, len(message_text) + 1):
                if not msg_spam_running:
                    break
                partial = message_text[:i]
                colorful = await get_colorful_message(partial, i)
                msg_packet = await xSEndMsgsQ(colorful, int(chat_id), key, iv)
                if msg_packet and whisper_writer:
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', msg_packet)
                    count += 1
                    await asyncio.sleep(0.1)
            for i in range(len(message_text) - 1, 0, -1):
                if not msg_spam_running:
                    break
                partial = message_text[:i]
                colorful = await get_colorful_message(partial, i)
                msg_packet = await xSEndMsgsQQ(colorful, int(chat_id), key, iv)
                if msg_packet and whisper_writer:
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', msg_packet)
                    count += 1
                    await asyncio.sleep(0.1)
            total_cycles += 1
        except Exception as e:
            print(f"Wave error: {e}")
            break
    return count, total_cycles


async def freeze_emote_spam(uid, key, iv, region, chat_type, chat_id, sender_uid):
    global freeze_running
    FREEZE_EMOTES = [909052010, 909052010, 909052010]
    cycles = 0
    while freeze_running and cycles < 10:
        for emote_id in FREEZE_EMOTES:
            if not freeze_running:
                break
            try:
                emote_packet = await Emote_k(int(uid), emote_id, key, iv, region)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', emote_packet)
                await asyncio.sleep(0.1)
            except Exception:
                pass
        cycles += 1
        await asyncio.sleep(1)
    return cycles


# ═══════════════════════════════════════════════════════════════
# 4bot_core.py — TANBIR YT TCP BOT SUPER BOT (API + Helpers)
# ═══════════════════════════════════════════════════════════════

async def send_friend_request(target_uid, token, region):
    """Send one friend request from the currently logged-in game account only."""
    try:
        own_uid = int(bot_uid)
        target_uid = int(target_uid)
        if own_uid <= 0 or target_uid <= 0:
            return False, "❌ UID সঠিক নয়"
        raw = _pb_varint(8) + _pb_varint(own_uid)
        raw += _pb_varint(16) + _pb_varint(target_uid)
        raw += _pb_varint(32) + _pb_varint(1)
        base = _region_bases()[0]
        async with _http_session() as session:
            async with session.post(
                f"{base}/RequestAddingFriend",
                headers=_fd_headers(token),
                data=_fd_encrypt(raw),
                ssl=False,
            ) as response:
                await response.read()
                if 200 <= response.status < 300:
                    return True, "✅ ফ্রেন্ড রিকোয়েস্ট পাঠানো হয়েছে"
                return False, f"❌ রিকোয়েস্ট পাঠানো যায়নি (স্ট্যাটাস: {response.status})"
    except Exception as e:
        return False, f"❌ ত্রুটি: {str(e)[:100]}"


async def remove_friend(target_uid, token, region):
    """Remove one friend from the currently logged-in game account."""
    try:
        import RemoveFriend_Req_pb2
        msg = RemoveFriend_Req_pb2.RemoveFriend()
        msg.AuthorUid = int(bot_uid)
        msg.TargetUid = int(target_uid)
        base = _region_bases()[0]
        async with _http_session() as session:
            async with session.post(
                f"{base}/RemoveFriend",
                data=_fd_encrypt(msg.SerializeToString()),
                headers=_fd_headers(token),
                ssl=False,
            ) as response:
                await response.read()
                if 200 <= response.status < 300:
                    return True, "✅ ফ্রেন্ড রিমুভ করা হয়েছে"
                return False, f"❌ রিমুভ করা যায়নি (স্ট্যাটাস: {response.status})"
    except Exception as e:
        return False, f"❌ ত্রুটি: {str(e)[:100]}"


# ═══════════════════════════════════════════════════════════════
# ★ NEW FEATURES: /fd_list • /Bio • auto-unready • auto-reject-start
# ═══════════════════════════════════════════════════════════════

BIO_MAX_LEN = 50                 # বায়োর সর্বোচ্চ অক্ষর সংখ্যা
SQUAD_PKT_HEADER = '0519'        # Header: 051900000010 (length অনুযায়ী বাকিটা বসে)
auto_unready_enabled = True      # কারো গ্রুপে ঢুকলে অটো আনরেডি
auto_reject_start_enabled = True # গ্রুপে নিয়ে স্টার্ট দিলে অটো রিজেক্ট
_current_squad_leader = None     # বট এখন যার গ্রুপে আছে
_last_reject_time = 0.0
REJECT_COOLDOWN = 1.5

_FD_KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
_FD_IV  = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
_GAME_API = "https://clientbp.ppmainecoonghj.com"

# OB56 Guild API security values from the supplied JXE_GUILD_JOIN_API_OB56 source.
# Kept separate from _FD_KEY/_FD_IV because friend and guild endpoints use different keys.
_GUILD_KEY = b"4>!?DMF*4U+:T$.4"
_GUILD_IV = b"tru1*eN!tIC.b}j~"


def _guild_encrypt(raw: bytes) -> bytes:
    return AES.new(_GUILD_KEY, AES.MODE_CBC, _GUILD_IV).encrypt(pad(raw, AES.block_size))


def _guild_api_base(region_name):
    r = str(region_name or "BD").upper()
    if r == "IND":
        return "https://clientbp.freefireind.in"
    if r in ("BR", "NA", "US"):
        return "https://client.us.freefiremobile.com"
    return _GAME_API


def _guild_headers(token, base_url):
    host = base_url.split("://", 1)[-1].split("/", 1)[0]
    return {
        "Host": host,
        "Authorization": f"Bearer {token}",
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "Connection": "Keep-Alive",
        "X-Unity-Version": "2018.4.12f1",
        "X-GA": "v1 1",
        "ReleaseVersion": "OB56",
        "Content-Type": "application/x-www-form-urlencoded",
    }


def _pb_varint(n):
    out = bytearray()
    n = int(n)
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            break
    return bytes(out)


def _pb_len(field, data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return _pb_varint((field << 3) | 2) + _pb_varint(len(data)) + data


def _pb_parse(data):
    """খুব ছোট protobuf রিডার: {field: [values]} (varint → int, len → bytes)"""
    res, i, n = {}, 0, len(data)
    while i < n:
        tag = 0; shift = 0
        while True:
            b = data[i]; i += 1
            tag |= (b & 0x7F) << shift; shift += 7
            if not b & 0x80:
                break
        f, wt = tag >> 3, tag & 7
        if wt == 0:
            v = 0; shift = 0
            while True:
                b = data[i]; i += 1
                v |= (b & 0x7F) << shift; shift += 7
                if not b & 0x80:
                    break
        elif wt == 2:
            ln = 0; shift = 0
            while True:
                b = data[i]; i += 1
                ln |= (b & 0x7F) << shift; shift += 7
                if not b & 0x80:
                    break
            v = data[i:i + ln]; i += ln
        elif wt == 1:
            v = data[i:i + 8]; i += 8
        elif wt == 5:
            v = data[i:i + 4]; i += 4
        else:
            raise ValueError(f"unsupported wire type {wt}")
        res.setdefault(f, []).append(v)
    return res


def _fd_encrypt(raw: bytes) -> bytes:
    return AES.new(_FD_KEY, AES.MODE_CBC, _FD_IV).encrypt(pad(raw, AES.block_size))


def _fd_headers(token):
    return {
        "Authorization": f"Bearer {token}",
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-Unity-Version": "2018.4.12f1",
        "X-GA": "v1 1",
        "ReleaseVersion": "OB56",
        "Content-Type": "application/x-www-form-urlencoded",
    }


def _http_session():
    """টাইমআউটসহ aiohttp সেশন (সার্ভার সাড়া না দিলে বট আটকে থাকবে না)"""
    if hasattr(aiohttp, "ClientTimeout"):
        return aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=12))
    return aiohttp.ClientSession()


def _region_bases():
    """বটের রিজিয়ন অনুযায়ী ক্লায়েন্ট সার্ভারের তালিকা (প্রথমটা সবচেয়ে সম্ভাব্য)"""
    r = (region or "").upper() if isinstance(region, str) else ""
    by_region = {
        "BR": "https://client.us.freefiremobile.com",
        "NA": "https://client.us.freefiremobile.com",
        "US": "https://client.us.freefiremobile.com",
        "IND": "https://client.ind.freefiremobile.com",
    }
    out = []
    for b in (by_region.get(r), _GAME_API):
        if b and b not in out:
            out.append(b)
    return out


def _squad_header():
    """রিজিয়ন অনুযায়ী স্কোয়াড প্যাকেট হেডার (রিপোর কোডের নিয়ম: IND=0514, BD=0519, বাকি=0515)"""
    r = (region or "").lower() if isinstance(region, str) else ""
    if r == "ind":
        return "0514"
    if r == "bd":
        return "0519"
    if r == "":
        return SQUAD_PKT_HEADER
    return "0515"


UNREADY_EXTRA_HEADERS = ("0515",)   # মূল হেডারের পাশাপাশি এগুলোতেও পাঠানো হয় (লাগবে না মনে হলে খালি () করে দিন)


def _unready_headers():
    """আনরেডির জন্য হেডার তালিকা: রিজিয়নের মূল হেডার আগে, তারপর অতিরিক্তগুলো"""
    out = [_squad_header()]
    for h in UNREADY_EXTRA_HEADERS:
        if h not in out:
            out.append(h)
    return out


def _clean_name(name):
    """গেমের কালার-ট্যাগ ভাঙা ঠেকাতে [ ] বদলে দেয়"""
    return str(name).replace("[", "(").replace("]", ")").replace("\n", " ").strip()


def build_bio_payload(bio: str) -> bytes:
    """UpdateSocialBasicInfo এর প্রোটোবাফ (আসল ক্যাপচার থেকে মিলানো ফরম্যাট)"""
    return (
        _pb_varint((2 << 3) | 0) + _pb_varint(1) +
        _pb_len(5, b"") + _pb_len(6, b"") +
        _pb_len(8, bio) +
        _pb_len(11, b"") + _pb_len(12, b"") + _pb_len(16, b"")
    )


async def update_bio(bio, token):
    """বটের আইডির বায়ো চেঞ্জ। রিটার্ন: (ok, বার্তা)"""
    bio = (bio or "").strip()
    if not bio:
        return False, f"❌ বায়ো লেখা নেই। ব্যবহার: /Bio <লেখা> (সর্বোচ্চ {BIO_MAX_LEN} অক্ষর)"
    if len(bio) > BIO_MAX_LEN:
        return False, f"❌ বায়ো অনেক বড় ({len(bio)} অক্ষর)। সর্বোচ্চ {BIO_MAX_LEN} অক্ষর"
    try:
        body = _fd_encrypt(build_bio_payload(bio))
        async with _http_session() as session:
            async with session.post(f"{_region_bases()[0]}/UpdateSocialBasicInfo",
                                    headers=_fd_headers(token), data=body, ssl=False) as r:
                status = r.status
                data = await r.read()
        if status != 200:
            return False, f"❌ বায়ো বসেনি (সার্ভার স্ট্যাটাস: {status})"
        try:
            top = _pb_parse(data)
            # আসল রেসপন্স: 0A <len> { 08 uid, 18 01, 4A <bio> } 72 00  → বায়ো নেস্টেড ফিল্ড 1.9 এ
            inner = _pb_parse(top[1][0]) if 1 in top else top
            got = inner.get(9, top.get(9, [b""]))[0].decode("utf-8", "ignore")
        except Exception:
            got = ""
        if got == bio:
            return True, f"✅ বায়ো আপডেট হয়েছে: {bio}"
        return False, "❌ বায়ো বসেনি — সার্ভার নতুন বায়ো কনফার্ম করেনি, আবার চেষ্টা করুন"
    except Exception as e:
        return False, f"❌ বায়ো বসেনি — ত্রুটি: {str(e)[:60]}"


def _printable_text(b):
    try:
        t = b.decode("utf-8")
    except Exception:
        return None
    t = t.strip()
    if not t or any(ord(c) < 32 for c in t):
        return None
    return t


def extract_players(raw, depth=0):
    """
    যেকোনো প্রোটোবাফ রেসপন্স থেকে প্লেয়ার (uid, name, level) খুঁজে বের করে — ফরম্যাট আগে থেকে জানা না থাকলেও।
    যে নেস্টেড মেসেজে বড় সংখ্যার uid (varint) + টেক্সট নাম আছে, সেটাই প্লেয়ার।
    """
    found = []
    if depth > 6:
        return found
    try:
        msg = _pb_parse(raw)
    except Exception:
        return found
    uid = None
    for f in sorted(msg):
        for v in msg[f]:
            if isinstance(v, int) and v >= 10_000_000 and uid is None:
                uid = v
    texts = {}
    for f, vals in msg.items():
        for v in vals:
            if isinstance(v, (bytes, bytearray)):
                t = _printable_text(bytes(v))
                if t and f not in texts:
                    texts[f] = t
    if uid is not None and texts:
        name = texts.get(3) or texts.get(2) or max(texts.values(), key=len)
        lvl = next((v for v in msg.get(8, []) if isinstance(v, int) and v < 1000), 0)
        found.append((uid, name, lvl))
    # নেস্টেড মেসেজ ঘেঁটে দেখি
    for f, vals in msg.items():
        for v in vals:
            if isinstance(v, (bytes, bytearray)) and len(v) > 2:
                found.extend(extract_players(bytes(v), depth + 1))
    return found


_fd_trace = []


async def _fetch_friend_endpoint(endpoint, token, raw_body=b"", base=None):
    """একটা এন্ডপয়েন্ট থেকে (status, [(uid,name,level)]) আনে। কাঁচা রেসপন্স fd_list_debug.txt এ সেভ হয়।"""
    body = _fd_encrypt(raw_body)
    base = base or _region_bases()[0]
    async with _http_session() as session:
        async with session.post(f"{base}/{endpoint}",
                                headers=_fd_headers(token), data=body, ssl=False) as r:
            status = r.status
            data = await r.read()
    _fd_trace.append(f"{endpoint}:{status}/{len(data)}B")
    print(f"[fd_list] {base} {endpoint} body={raw_body.hex() or 'empty'}: status={status} bytes={len(data)} hex={data[:80].hex()}")
    try:
        with open("fd_list_debug.txt", "a", encoding="utf-8") as _f:
            _f.write(f"{endpoint} body={raw_body.hex() or 'empty'} status={status} len={len(data)}\n{data.hex()}\n\n")
    except Exception:
        pass
    if status != 200 or not data:
        return status, []

    def _try(raw):
        players = []
        try:  # পরিচিত ফরম্যাট (GetFriend_Res)
            m = GetFriend_Res_pb2.GetFriend()
            m.ParseFromString(raw)
            players = [(p.PlayerUid, p.PlayerName, p.PlayerLevel) for p in m.PlayerList if p.PlayerUid]
        except Exception:
            players = []
        if not players:  # অজানা ফরম্যাট হলে জেনেরিক
            players = extract_players(raw)
        seen, out = set(), []
        for p in players:
            if p[0] not in seen:
                seen.add(p[0]); out.append(p)
        return out

    players = _try(data)
    if not players:
        try:  # রেসপন্স এনক্রিপ্টেড হলে
            dec = unpad(AES.new(_FD_KEY, AES.MODE_CBC, _FD_IV).decrypt(data), AES.block_size)
            players = _try(dec)
        except Exception:
            players = []
    return status, players


def _jwt_account_id(token):
    """Read account_id claim from the current JWT without logging or exposing the token."""
    import base64
    try:
        payload = str(token).split(".")[1]
        payload += "=" * (-len(payload) % 4)
        claims = json.loads(base64.urlsafe_b64decode(payload.encode("ascii")))
        return int(claims["account_id"])
    except Exception:
        return 0


async def get_friend_requests(token):
    """পেন্ডিং ফ্রেন্ড রিকোয়েস্ট (GetFriendRequestList)। রিটার্ন: (ok, বার্তা, players)"""
    try:
        request_body = _pb_ints(**{"1": int(bot_uid or 0), "2": _jwt_account_id(token)})
        status, players = await _fetch_friend_endpoint(
            "GetFriendRequestList", token, request_body
        )
    except Exception as e:
        return False, f"❌ ত্রুটি: {str(e)[:60]}", []
    if status != 200:
        return False, f"❌ রিকোয়েস্ট লিস্ট আনা যায়নি (স্ট্যাটাস: {status})", []
    if not players:
        return True, "ℹ️ কোনো ফ্রেন্ড রিকোয়েস্ট নেই (বা লিস্ট পড়া যায়নি)", []
    return True, "ok", players


async def fd_list_rq_job(XX, uid, chat_id, key, iv):
    "/fd_list_rq — admin-only pending friend requests, sent one by one."""
    try:
        ok, info, players = await asyncio.wait_for(get_friend_requests(ToKen), 20)
        if not ok:
            await send_long_message(XX, f"[B][C][FFFFFF]{info}", uid, chat_id, key, iv)
            return
        if not players:
            await safe_send_message(
                XX, "[B][C][FFFF00]📭 কোনো ফ্রেন্ড রিকোয়েস্ট ওয়েটিং লিস্টে নেই",
                uid, chat_id, key, iv
            )
            return

        print(f"[fd_list_rq] parsed {len(players)} pending requests: {players!r}")
        await asyncio.sleep(0.5)

        # Use the same proven sequential chat-send path as /fd_list.
        for i, player in enumerate(players, 1):
            requester_uid = player[0] if len(player) > 0 else "Unknown"
            requester_name = player[1] if len(player) > 1 else "Player"
            if isinstance(requester_name, bytes):
                requester_name = requester_name.decode("utf-8", "replace")
            name = _clean_name(str(requester_name)).replace("\r", " ").replace("\n", " ").strip()
            name = name[:20] or "Player"
            line = name
            sent = await safe_send_message(XX, line, uid, chat_id, key, iv)
            print(f"[fd_list_rq] sent name {i}/{len(players)} packet={sent}: {name}")
            await asyncio.sleep(1.2)
    except asyncio.TimeoutError:
        await safe_send_message(
            XX, "[B][C][FF0000]❌ /fd_list_rq: সময় শেষ (সার্ভার সাড়া দিচ্ছে না)",
            uid, chat_id, key, iv
        )
    except Exception as e:
        print(f"[fd_list_rq] job error: {type(e).__name__}: {e}")
        await safe_send_message(
            XX, f"[B][C][FF0000]❌ /fd_list_rq ত্রুটি: {str(e)[:80]}",
            uid, chat_id, key, iv
        )


async def get_friend_list(token):
    """আসল ফ্রেন্ডলিস্ট (GetFriend)। রিটার্ন: (ok, বার্তা, players)"""
    try:
        status, players = await _fetch_friend_endpoint("GetFriend", token)
    except Exception as e:
        return False, f"❌ ত্রুটি: {str(e)[:60]}", []
    if status != 200:
        return False, f"❌ ফ্রেন্ড লিস্ট আনা যায়নি (স্ট্যাটাস: {status})", []
    if not players:
        return True, "ℹ️ ফ্রেন্ড লিস্ট খালি বা পড়া যায়নি", []
    return True, "ok", players


def _pb_ints(**kw):
    """{field: int} → protobuf বাইট (ফিল্ড নম্বর ক্রমে)"""
    out = b""
    for f in sorted(kw):
        out += _pb_varint((int(f) << 3) | 0) + _pb_varint(kw[f])
    return out


# ক্যাপচার থেকে পাওয়া রিকোয়েস্ট বডি: {1:1,2:1,7:1} • {1:1,7:1,9:1} • খালি {}
FRIEND_BODIES = (
    {1: 1, 2: 1, 7: 1},
    {1: 1, 7: 1, 9: 1},
    {},
)
# (এন্ডপয়েন্ট, বডি) — প্রথম যেটায় নাম পাওয়া যায় সেটাই নেওয়া হয়
FRIEND_CANDIDATES = tuple(("GetFriend", b_) for b_ in FRIEND_BODIES) + (("GetFriendRequestList", {}),)


FD_CALL_TIMEOUT = 8


async def get_game_friends(token):
    """
    GAME FRIENDS এর নাম আনে। সব এন্ডপয়েন্ট/বডি একসাথে (parallel) চেষ্টা করে, মোট সময় ~৮ সেকেন্ডের বেশি লাগে না।
    রিটার্ন: (ok, বার্তা, players, endpoint)
    """
    _fd_trace.clear()
    any_200 = False
    for base in _region_bases():
        async def _one(endpoint, fields, _base=base):
            raw = _pb_ints(**{str(k): v for k, v in fields.items()}) if fields else b""
            try:
                return endpoint, await asyncio.wait_for(
                    _fetch_friend_endpoint(endpoint, token, raw, _base), FD_CALL_TIMEOUT)
            except Exception as e:
                print(f"[fd_list] {_base} {endpoint} error: {type(e).__name__} {e}")
                _fd_trace.append(f"{endpoint}:ERR")
                return endpoint, (None, [])
        results = await asyncio.gather(*[_one(ep, fl) for ep, fl in FRIEND_CANDIDATES])
        for endpoint, (status, players) in results:
            if status == 200:
                any_200 = True
                if players:
                    return True, "ok", players, endpoint
        if any_200:
            break
    trace = " | ".join(_fd_trace[:6])
    if not any_200:
        return False, f"ফ্রেন্ড লিস্ট আনা যায়নি (সার্ভার সাড়া দেয়নি)\n{trace}", [], None
    return True, f"গেম ফ্রেন্ড লিস্টে নাম পাওয়া যায়নি\n{trace}", [], None


def _ascii_safe(name):
    """গেম চ্যাট যে অক্ষর নিতে পারে না সেগুলো বাদ দিয়ে নিরাপদ নাম (ফলব্যাক)"""
    t = "".join(c if (c.isalnum() and ord(c) < 0x2000) or c in " _-.()#@!" else "" for c in str(name))
    return t.strip() or "Player"


async def fd_list_job(XX, uid, chat_id, key, iv):
    """/fd_list এর পুরো কাজ — ব্যাকগ্রাউন্ডে চলে, চ্যাট লুপ আটকায় না; সবসময় চ্যাটে কিছু একটা জানায়"""
    try:
        ok, info, players, ep = await asyncio.wait_for(get_game_friends(ToKen), 40)
        if ok and players:
            print(f"[fd_list] {len(players)} friends via {ep}: {[p[1] for p in players]}")
            try:
                with open("fd_list_names.txt", "w", encoding="utf-8") as f:
                    f.write("\n".join(f"{p[0]}\t{p[1]}" for p in players))
            except Exception:
                pass
            await safe_send_message(XX, f"[B][C][00FF00]✅ {len(players)} জন গেম ফ্রেন্ড পাওয়া গেছে", uid, chat_id, key, iv)
            # Friend names are sent as plain, separate chat messages.
            # safe_send_message only confirms packet creation/send, not game display,
            # so do not rely on its return value to trigger a fallback.
            await asyncio.sleep(0.8)
            header_ok = await safe_send_message(
                XX, f"GAME FRIENDS: {len(players)}", uid, chat_id, key, iv
            )
            if not header_ok:
                print("[fd_list] friend-list header packet failed")
            await asyncio.sleep(0.8)
            for i, p in enumerate(players, 1):
                name = _clean_name(str(p[1])).replace("\\r", " ").replace("\\n", " ").strip()
                if not name:
                    name = "Player"
                line = f"{i}. {name}"
                sent_ok = await safe_send_message(XX, line, uid, chat_id, key, iv)
                if not sent_ok:
                    print(f"[fd_list] friend line {i} packet failed")
                await asyncio.sleep(1.0)
        else:
            await send_long_message(XX, f"[B][C][FFFF00]{info}", uid, chat_id, key, iv)
    except asyncio.TimeoutError:
        await safe_send_message(XX, "[B][C][FF0000]❌ /fd_list: সময় শেষ (সার্ভার সাড়া দিচ্ছে না)", uid, chat_id, key, iv)
    except Exception as e:
        print(f"[fd_list] job error: {type(e).__name__}: {e}")
        await safe_send_message(XX, f"[B][C][FF0000]❌ /fd_list ত্রুটি: {str(e)[:80]}", uid, chat_id, key, iv)


def format_friend_list(players, title="👥 ফ্রেন্ড লিস্ট"):
    lines = [f"[B][C][00FFFF]{title} — মোট {len(players)} জন",
             "[B][C][FFFFFF]══════════════════"]
    colors = ["[00FF7F]", "[FFFF00]", "[FF69B4]", "[00FFFF]"]
    for i, (_uid, name, _lvl) in enumerate(players, 1):
        lines.append(f"[B][C]{colors[i % len(colors)]}{i}. {_clean_name(name) or 'Unknown'}")
    return "\n".join(lines)


async def build_unready_packet(leader_uid, key, iv, header=None):
    """Header 051900000010  {1:15, 2:{1:leader, 2:1}}  → আনরেডি"""
    fields = {1: 15, 2: {1: int(leader_uid), 2: 1}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), header or _squad_header(), key, iv)


async def build_reject_start_packet(leader_uid, key, iv, header=None):
    """Header 051900000010  {1:15, 2:{1:leader}}  → স্টার্ট রিজেক্ট"""
    fields = {1: 15, 2: {1: int(leader_uid)}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), header or _squad_header(), key, iv)


_join_window_until = 0.0     # জয়েনের পর এই সময় পর্যন্ত প্রতিটা স্কোয়াড প্যাকেটে আবার আনরেডি পাঠানো হয়
_last_unready_sent = 0.0
_unready_running_for = None
JOIN_WINDOW_SECONDS = 15
UNREADY_MIN_GAP = 0.7


async def send_unready_now(leader_uid, key, iv, force=False):
    """আনরেডি প্যাকেট এখনই পাঠায় (খুব ঘন ঘন হলে বাদ দেয়)। রিটার্ন: পাঠানো হলো কিনা"""
    global _last_unready_sent
    now = time.time()
    if not force and now - _last_unready_sent < UNREADY_MIN_GAP:
        return False
    sent_any = False
    for hdr in _unready_headers():
        try:
            pkt = await build_unready_packet(leader_uid, key, iv, header=hdr)
            if pkt and online_writer:
                online_writer.write(pkt)
                await online_writer.drain()
                sent_any = True
                print(f"[AUTO-UNREADY] sent → leader {leader_uid} (header {hdr}, region {region})")
            else:
                print("[AUTO-UNREADY] ❌ packet/online_writer নেই")
        except Exception as e:
            print(f"[AUTO-UNREADY] error ({hdr}): {e}")
    if sent_any:
        _last_unready_sent = now
    return sent_any


async def auto_unready(leader_uid, key, iv, delays=(0.2, 0.8, 1.5, 2.5, 4.0, 6.0)):
    """
    গ্রুপে ঢুকলেই চুপচাপ রেডি ক্যানসেল। সার্ভার জয়েনের পর বটকে অটো-রেডি করে দিতে পারে,
    তাই একবার না পাঠিয়ে কয়েক ধাপে পাঠায়; তাছাড়া জয়েনের পরের ১৫ সেকেন্ডে আসা
    প্রতিটা স্কোয়াড প্যাকেটেও আবার পাঠানো হয় (TcPOnLine এ)।
    """
    global _current_squad_leader, _join_window_until, _unready_running_for
    leader_uid = int(leader_uid)
    _current_squad_leader = leader_uid
    _join_window_until = time.time() + JOIN_WINDOW_SECONDS
    if not auto_unready_enabled:
        return
    if _unready_running_for == leader_uid:   # একই গ্রুপের জন্য আরেকটা রান চলছে — ডুপ্লিকেট নয়
        return
    _unready_running_for = leader_uid
    try:
        await _unready_schedule(leader_uid, key, iv, delays)
    finally:
        _unready_running_for = None


UNREADY_KEEPALIVE_SECONDS = 3      # গ্রুপে থাকা পর্যন্ত প্রতি এত সেকেন্ডে আনরেডি
UNREADY_MAX_SQUAD_SECONDS = 1800   # নিরাপত্তা: একটানা সর্বোচ্চ ৩০ মিনিট (স্টেইট আটকে গেলে অনন্তকাল চলবে না)


async def _unready_schedule(leader_uid, key, iv, delays):
    """শুরুতে দ্রুত কয়েকবার, তারপর বট গ্রুপে থাকা পর্যন্ত প্রতি ৩ সেকেন্ডে আনরেডি (সবসময় অটো)"""
    started = time.time()
    last = 0.0
    for d in delays:
        await asyncio.sleep(max(0.0, d - last))
        last = d
        if _current_squad_leader != leader_uid:   # এর মধ্যে গ্রুপ ছেড়ে দিলে থামো
            return
        await send_unready_now(leader_uid, key, iv, force=True)
    while (_current_squad_leader == leader_uid and auto_unready_enabled
           and time.time() - started < UNREADY_MAX_SQUAD_SECONDS):
        await asyncio.sleep(UNREADY_KEEPALIVE_SECONDS)
        if _current_squad_leader != leader_uid:
            return
        await send_unready_now(leader_uid, key, iv, force=True)


async def auto_reject_start(leader_uid, key, iv):
    """লিডার স্টার্ট দিলে চুপচাপ রিজেক্ট (কোনো মেসেজ নেই)"""
    global _last_reject_time
    if not auto_reject_start_enabled:
        return
    now = time.time()
    if now - _last_reject_time < REJECT_COOLDOWN:
        return
    _last_reject_time = now
    try:
        pkt = await build_reject_start_packet(leader_uid, key, iv)
        if pkt and online_writer:
            online_writer.write(pkt)
            await online_writer.drain()
    except Exception as e:
        print(f"auto_reject_start error: {e}")


def is_start_request(packet_json):
    """
    লিডারের স্টার্ট/রেডি-চেক প্যাকেট চেনার নিয়ম। ক্লায়েন্ট রিজেক্ট পাঠায় msg-type 15 দিয়ে,
    তাই সার্ভার থেকে আসা একই টাইপ (1 == 15) ধরা হয়েছে। অন্য ফরম্যাট দেখা গেলে
    START_SIGNATURES এ যোগ করুন (ডিবাগ: SQUAD_DEBUG_LOG = True)।
    """
    try:
        if packet_json.get('1', {}).get('data') == 15:
            return True
    except Exception:
        pass
    return False


SQUAD_DEBUG_LOG = True   # True দিলে স্কোয়াডে থাকা অবস্থায় আসা প্যাকেট squad_packets.log এ জমা হবে



async def join_clan_http(clan_id, token, region):
    """Send one OB56 RequestJoinClan request using the supplied current guild API."""
    try:
        cid = int(clan_id)
        if cid <= 0:
            return False, "❌ সঠিক Guild ID দিন"
        base = _guild_api_base(region)
        payload = _guild_encrypt(_pb_ints(**{"1": cid, "2": 1}))
        headers = _guild_headers(token, base)
        timeout = aiohttp.ClientTimeout(total=15) if hasattr(aiohttp, "ClientTimeout") else None
        async with aiohttp.ClientSession(timeout=timeout) if timeout else aiohttp.ClientSession() as session:
            async with session.post(
                f"{base}/RequestJoinClan", headers=headers, data=payload, ssl=False
            ) as response:
                body = await response.text()
                if 200 <= response.status < 300:
                    return True, "✅ গিল্ডে জয়েন রিকোয়েস্ট পাঠানো হয়েছে"
                if response.status == 429:
                    return False, "❌ রেট লিমিট — কিছুক্ষণ পরে চেষ্টা করুন"
                return False, f"❌ Guild Join ব্যর্থ (HTTP {response.status}): {body[:100]}"
    except Exception as e:
        return False, f"❌ Guild Join ত্রুটি: {str(e)[:100]}"


async def quit_clan_http(token, region):
    """Leave the currently logged-in guild using its ID from the login profile."""
    try:
        cid = int(bot_clan_id or 0)
        if cid <= 0:
            return False, "❌ লগইন করা অ্যাকাউন্টের Guild ID পাওয়া যায়নি"
        base = _guild_api_base(region)
        payload = _guild_encrypt(_pb_ints(**{"1": cid}))
        headers = _guild_headers(token, base)
        timeout = aiohttp.ClientTimeout(total=15) if hasattr(aiohttp, "ClientTimeout") else None
        async with aiohttp.ClientSession(timeout=timeout) if timeout else aiohttp.ClientSession() as session:
            async with session.post(
                f"{base}/QuitClan", headers=headers, data=payload, ssl=False
            ) as response:
                body = await response.text()
                if 200 <= response.status < 300:
                    return True, "✅ গিল্ড থেকে লিভ নেওয়া হয়েছে"
                if response.status == 400 and "TIME_TOO_SHORT" in body:
                    return False, "❌ গিল্ডে জয়েন করার পর লিভ নিতে নির্দিষ্ট সময় অপেক্ষা করতে হবে"
                if response.status == 429:
                    return False, "❌ রেট লিমিট — কিছুক্ষণ পরে চেষ্টা করুন"
                return False, f"❌ Guild Leave ব্যর্থ (HTTP {response.status}): {body[:100]}"
    except Exception as e:
        return False, f"❌ Guild Leave ত্রুটি: {str(e)[:100]}"


async def check_banned(player_id):
    try:
        url = f"https://ff.garena.com/api/antihack/check_banned?lang=en&uid={player_id}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 10)", "Accept": "application/json",
            "referer": "https://ff.garena.com/en/support/",
            "x-requested-with": "B6FksShzIgjfrYImLpTsadjS86sddhFH"
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, ssl=False) as r:
                if r.status == 200:
                    return True, await r.json()
                return False, f"ব্যর্থ: {r.status}"
    except Exception as e:
        return False, f"ত্রুটি: {str(e)}"


async def get_player_info(player_id):
    try:
        url = f"https://nirob-x-info.vercel.app/info?uid={player_id}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, ssl=False) as r:
                if r.status == 200:
                    return True, await r.json()
                return False, f"ব্যর্থ: {r.status}"
    except Exception as e:
        return False, f"ত্রুটি: {str(e)}"


def format_player_info(data):
    basic = data.get("basicInfo", {})
    clan = data.get("clanBasicInfo", {})
    captain = data.get("captainBasicInfo", {})
    pet = data.get("petInfo", {})
    social = data.get("socialInfo", {})
    credit = data.get("creditScoreInfo", {})
    diamond = data.get("diamondCostRes", {})

    def x(v):
        return str(v) if v else "0"

    m1 = (f"[b][c]{get_random_color()} 🎮 PLAYER INFO\n"
          f"[b][c][FFFFFF]Name : {captain.get('nickname', basic.get('nickname', 'Unknown'))}\n"
          f"[b][c][FFFFFF]UID : {x(captain.get('accountId', basic.get('accountId', '0')))}\n"
          f"[b][c][FFFFFF]Likes : {x(captain.get('liked', basic.get('liked', '0')))}\n"
          f"[b][c][FFFFFF]Level : {captain.get('level', basic.get('level', '0'))}\n"
          f"[b][c][FFFFFF]Region : {captain.get('region', basic.get('region', 'Unknown'))}")

    m2 = (f"[b][c]{get_random_color()} 🏰 GUILD INFO\n"
          f"[b][c][FFFFFF]Guild : {clan.get('clanName', 'No Guild')}\n"
          f"[b][c][FFFFFF]Guild ID : {x(clan.get('clanId', '0'))}\n"
          f"[b][c][FFFFFF]Leader : {x(clan.get('captainId', 'Unknown'))}\n"
          f"[b][c][FFFFFF]Members : {clan.get('memberNum', '0')}/{clan.get('capacity', '0')}\n"
          f"[b][c][FFFFFF]Level : {clan.get('clanLevel', '0')}")

    m3 = (f"[b][c]{get_random_color()} ℹ️ EXTRA INFO\n"
          f"[b][c][FFFFFF]Pet : {pet.get('name', 'N/A')} (Lv {pet.get('level', 'N/A')})\n"
          f"[b][c][FFFFFF]Credit : {credit.get('creditScore', 'N/A')}\n"
          f"[b][c][FFFFFF]Diamond : {diamond.get('diamondCost', 'N/A')}\n"
          f"[b][c][FFFFFF]Bio : {social.get('signature', 'N/A')}")

    return m1, m2, m3


def format_check_result(data):
    try:
        return (f"[b][c]{get_random_color()} 🔍 ব্যান চেক\n"
                f"[b][c][FFFFFF]টাইপ: {data.get('ban_type', 'অজানা')}\n"
                f"[b][c][FFFFFF]সময়কাল: {data.get('ban_duration', 'অজানা')}")
    except Exception as e:
        return f"[b][c]ত্রুটি: {str(e)}"


# ═══════════════════════════════════════════════════════════════
# 4bot_core.py (B) — Status cache + Mimic + /hi + /check
# ═══════════════════════════════════════════════════════════════

async def createpacketinfo(uid, key, iv):
    try:
        ida = await EnC_Uid(uid, Tp='Uid')
        if len(ida) == 8:
            packet = f'080112080a04{ida}1005'
        elif len(ida) == 10:
            packet = f"080112090a05{ida}1005"
        else:
            packet = f"080112090A05{ida}1005"
        return await GeneRaTePk(packet, '0f15', key, iv)
    except Exception as e:
        print(f"createpacketinfo error: {e}")
        return None


def get_available_room(hex_packet):
    try:
        return json.dumps(PrOtO(hex_packet))
    except Exception as e:
        print(f"get_available_room error: {e}")
        return None


def get_player_status(packet):
    j = get_available_room(packet)
    if not j:
        return "OFFLINE"
    p = json.loads(j)
    try:
        data = p["5"]["data"]["1"]["data"]
        st   = data["3"]["data"]
        if st == 1:
            return "SOLO"
        if st == 2:
            if "9" in data and "data" in data["9"]:
                gc = data["9"]["data"]
                mx = data["10"]["data"] + 1
                return f"INSQUAD ({gc}/{mx})"
            return "INSQUAD"
        if st in (3, 5):
            return "INGAME"
        if st == 4:
            return "IN ROOM"
        if st in (6, 7):
            return "IN SOCIAL ISLAND MODE"
        return "NOTFOUND"
    except Exception:
        return "OFFLINE"


def get_idroom_by_idplayer(packet):
    try:
        p = json.loads(get_available_room(packet))
        return p["5"]["data"]["1"]["data"]["15"]["data"]
    except Exception:
        return None


def get_leader(packet):
    try:
        p = json.loads(get_available_room(packet))
        return p["5"]["data"]["1"]["data"]["8"]["data"]
    except Exception:
        return None


def save_to_cache(player_id, data):
    cache = {}
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "rb") as f:
                cache = pickle.load(f)
        except Exception:
            cache = {}
    data["saved_at"] = time.time()
    cache[str(player_id)] = data
    with open(CACHE_FILE, "wb") as f:
        pickle.dump(cache, f)


def load_from_cache(player_id):
    if not os.path.exists(CACHE_FILE):
        return None
    try:
        with open(CACHE_FILE, "rb") as f:
            cache = pickle.load(f)
    except Exception:
        return None
    key = str(player_id)
    if key in cache:
        if time.time() - cache[key].get("saved_at", 0) > CACHE_TIMEOUT:
            del cache[key]
            with open(CACHE_FILE, "wb") as f:
                pickle.dump(cache, f)
            return None
        return cache[key]
    return None


def clear_cache_entry(player_id):
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "rb") as f:
                cache = pickle.load(f)
            cache.pop(str(player_id), None)
            with open(CACHE_FILE, "wb") as f:
                pickle.dump(cache, f)
        except Exception:
            pass


def debug_file_cache():
    if not os.path.exists(CACHE_FILE):
        print("Cache: file does not exist")
        return
    try:
        with open(CACHE_FILE, "rb") as f:
            cache = pickle.load(f)
        print(f"Cache: {len(cache)} entries")
        for k, v in cache.items():
            age = time.time() - v.get("saved_at", 0)
            print(f"  {k}: {v.get('status','?')} (age {age:.1f}s)")
    except Exception as e:
        print(f"Cache debug error: {e}")


# ═══════════════════════════════════════════════════════════════
# /mimic helpers
# ═══════════════════════════════════════════════════════════════

async def extract_emote_info(data_hex, key, iv):
    try:
        packet_json = json.loads(await DeCode_PackEt(data_hex[10:]))
    except Exception:
        return None
    for extractor in (extract_type_21, extract_type_26,
                      extract_type_5, generic_extract):
        info = extractor(packet_json)
        if info and info.get("sender_uid"):
            return info
    return None


def extract_type_21(packet_json):
    if packet_json.get("1") == 21:
        try:
            nested = packet_json["2"]["data"]["5"]["data"]
            sender = nested.get("1", {}).get("data")
            emote  = nested.get("3", {}).get("data")
            if sender and emote:
                return {"sender_uid": sender, "emote_id": emote,
                        "packet_type": 21, "confidence": "high"}
        except Exception:
            pass
    return None


def extract_type_26(packet_json):
    if packet_json.get("1") == 26:
        try:
            data   = packet_json["2"]["data"]
            sender = data.get("1", {}).get("data")
            emote  = data.get("2", {}).get("data")
            if sender and emote:
                return {"sender_uid": sender, "emote_id": emote,
                        "packet_type": 26, "confidence": "high"}
        except Exception:
            pass
    return None


def extract_type_5(packet_json):
    if packet_json.get("1") == 5:
        try:
            data   = packet_json["2"]["data"]
            sender = data.get("1", {}).get("data")
            emote  = data.get("4", {}).get("data") or 909051015
            if sender:
                return {"sender_uid": sender, "emote_id": emote,
                        "packet_type": 5, "confidence": "medium"}
        except Exception:
            pass
    return None


def generic_extract(packet_json):
    uid, emote_id = None, None

    def search(obj):
        nonlocal uid, emote_id
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k == "data" and isinstance(v, (int, str)) and str(v).isdigit():
                    num = int(v)
                    if 1_000_000 < num < 99_999_999_999 and not uid:
                        uid = num
                    elif str(v).startswith("909") and len(str(v)) >= 9:
                        emote_id = num
                elif isinstance(v, dict):
                    search(v)
                elif isinstance(v, list):
                    for item in v:
                        search(item)

    search(packet_json)
    if uid:
        return {"sender_uid": uid,
                "emote_id":   emote_id or 909051015,
                "packet_type": "generic", "confidence": "medium"}
    return None


# ═══════════════════════════════════════════════════════════════
# 4bot_core.py (C) — /hi + /check
# ═══════════════════════════════════════════════════════════════

async def equip_hi_emote(sender_uid, chat_id, chat_type, key, iv, region_default="IND"):
    def fmt_num(n):
        return str(n)

    def first_n(s, n=15):
        if not s:
            return "None"
        s = str(s)
        return s[:n] + ("..." if len(s) > n else "")

    if str(sender_uid) != admin_uid:
        await safe_send_message(
            chat_type,
            f"[B][C][FF0000]❌ এই কমান্ড শুধু বট মালিক (UID {fmt_num(admin_uid)}) এর জন্য।",
            sender_uid, chat_id, key, iv
        )
        return

    if not BOT_UID_FOR_HI or not BOT_PW_FOR_HI:
        await safe_send_message(
            chat_type,
            "[B][C][FF0000]❌ বট ক্রেডেনশিয়াল main.py থেকে লোড হয়নি।",
            sender_uid, chat_id, key, iv
        )
        return

    await safe_send_message(
        chat_type,
        (f"[B][C][FFFF00]🔐 STEP {fmt_num(1)}: ক্রেডেনশিয়াল লোড হচ্ছে\n"
         f"[FFFFFF]📁 UID      : [FFFF00]{fmt_num(first_n(BOT_UID_FOR_HI, 5))}...\n"
         f"[FFFFFF]🔑 Password : [FFFF00]{first_n(BOT_PW_FOR_HI, 5)}..."),
        sender_uid, chat_id, key, iv
    )
    await asyncio.sleep(0.5)

    try:
        import login_engine
        result = await login_engine.do_login(BOT_UID_FOR_HI, BOT_PW_FOR_HI, region_default)
    except Exception as e:
        await safe_send_message(
            chat_type, f"[B][C][FF0000]❌ Login error: {str(e)[:100]}",
            sender_uid, chat_id, key, iv
        )
        return

    if not result:
        await safe_send_message(
            chat_type,
            "[B][C][FF0000]❌ Login failed (MajorLogin / GetLoginData মেনে নেয়নি)।",
            sender_uid, chat_id, key, iv
        )
        return

    jwt_token = result["token"]
    region    = result.get("region", region_default) or region_default

    await safe_send_message(
        chat_type,
        (f"[B][C][00FF00]✅ STEP {fmt_num(2)}: লগইন সফল\n"
         f"[FFFFFF]🌍 Region : [FFFF00]{region}\n"
         f"[FFFFFF]🔑 JWT    : [FFFF00]{first_n(jwt_token, 15)}..."),
        sender_uid, chat_id, key, iv
    )
    await asyncio.sleep(0.5)

    region_server_map = {
        "BD":  "https://clientbp.ggpolarbear.com",
        "IND": "https://client.ind.freefiremobile.com",
        "PK":  "https://clientbp.ggpolarbear.com",
        "ME":  "https://clientbp.ggpolarbear.com",
        "VN":  "https://clientbp.ggpolarbear.com",
        "SG":  "https://clientbp.ggpolarbear.com",
        "ID":  "https://clientbp.ggpolarbear.com",
        "TH":  "https://clientbp.ggpolarbear.com",
        "BR":  "https://client.us.freefiremobile.com",
        "NA":  "https://client.us.freefiremobile.com",
        "US":  "https://client.us.freefiremobile.com",
        "RU":  "https://clientbp.ggpolarbear.com",
    }
    server_url = region_server_map.get(region.upper())
    if not server_url:
        await safe_send_message(
            chat_type,
            f"[B][C][FF0000]❌ Region '{region}' সমর্থিত নয়।",
            sender_uid, chat_id, key, iv
        )
        return

    await safe_send_message(
        chat_type,
        (f"[B][C][FFFF00]📡 STEP {fmt_num(3)}: ChooseEmote পাঠানো হচ্ছে\n"
         f"[FFFFFF]🌐 URL  : [FFFF00]{server_url}/ChooseEmote\n"
         f"[FFFFFF]🎭 Emote: [FFFF00]HI (ID: {fmt_num('909000001')})"),
        sender_uid, chat_id, key, iv
    )
    await asyncio.sleep(1.5)

    emote_data = bytes.fromhex("CAF683222A25C7BEFEB51F59544DB313")
    headers = {
        "Accept-Encoding": "gzip",
        "Connection":      "Keep-Alive",
        "Content-Type":    "application/x-www-form-urlencoded",
        "Expect":          "100-continue",
        "ReleaseVersion":  "OB56",
        "User-Agent":      "Dalvik/2.1.0 (Linux; U; Android 9; G011A Build/PI)",
        "X-GA":            "v1 1",
        "X-Unity-Version": "2018.4.11f1",
        "Authorization":   f"Bearer {jwt_token}",
    }
    url = f"{server_url}/ChooseEmote"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, data=emote_data, ssl=False, timeout=10) as resp:
                status_code   = resp.status
                response_body = await resp.read()
                response_text = response_body.decode("utf-8", errors="replace")
    except Exception as e:
        await safe_send_message(
            chat_type, f"[B][C][FF0000]❌ Request failed: {str(e)[:100]}",
            sender_uid, chat_id, key, iv
        )
        return

    bot_nick = result.get("account_name", "Bot")

    if status_code == 200:
        result_msg = (
            f"[B][C][00FF00]✅ STEP {fmt_num(4)}: EMOTE EQUIPPED!\n"
            f"[FFFFFF]────────────────────────────\n"
            f"[FFFF00]👤 Nickname : [00FF00]{bot_nick}\n"
            f"[FFFF00]🆔 UID      : [00FF00]{fmt_num(result['bot_uid'])}\n"
            f"[FFFF00]🎭 Emote    : [00FF00]HI\n"
            f"[FFFF00]🌍 Region   : [00FF00]{region}\n"
            f"[FFFF00]📊 HTTP     : [00FF00]{fmt_num(status_code)}\n"
            f"[FFFFFF]────────────────────────────"
        )
    elif b"BR_INVENTORY_NOT_ENOUGH_ITEMS" in response_body:
        result_msg = (
            f"[B][C][FFFF00]⚠️ EMOTE VAULT-এ নেই!\n"
            f"[FFFFFF]────────────────────────────\n"
            f"[FFFF00]👤 Bot     : [00FF00]{bot_nick}\n"
            f"[FFFF00]🆔 UID     : [00FF00]{fmt_num(result['bot_uid'])}\n"
            f"[FFFF00]📊 HTTP    : {fmt_num(status_code)}\n"
            f"[FFFF00]📄 Response: [FF0000]Emote not owned – আগে কিনুন।\n"
            f"[FFFFFF]────────────────────────────"
        )
    else:
        short_response = response_text[:200] + ("..." if len(response_text) > 200 else "")
        result_msg = (
            f"[B][C][FF0000]❌ FAILED!\n"
            f"[FFFFFF]────────────────────────────\n"
            f"[FFFF00]📊 HTTP : {fmt_num(status_code)}\n"
            f"[FFFF00]📄 Body :\n[FF0000]{short_response}\n"
            f"[FFFFFF]────────────────────────────"
        )

    await safe_send_message(chat_type, result_msg, sender_uid, chat_id, key, iv)


async def check_ban_auto(uid):
    name, region_code = "N/A", "N/A"
    try:
        ok, data = await get_player_info(uid)
        if ok:
            b = data.get("basicInfo", {}) or {}
            name = b.get("nickname", "N/A")
            region_code = b.get("region", "N/A")
    except Exception:
        pass

    is_banned, period = 0, 0
    try:
        ok, bd = await check_banned(uid)
        if ok:
            is_banned = bd.get("data", {}).get("is_banned", 0)
            period    = bd.get("data", {}).get("period", 0)
    except Exception:
        pass

    status_text  = "BANNED"     if is_banned else "NOT BANNED"
    status_color = "FF0000"     if is_banned else "00FF00"
    if is_banned:
        period_text  = f"{period} days" if period else "Permanent"
        period_color = "FF4444"
    else:
        period_text, period_color = "N/A", "00FF00"

    return (
        f"[C][B][5DA9FF]━━━━━━━━━━━━━\n"
        f"[C][B][FF6EC7]BAN STATUS CHECK\n"
        f"[C][5DA9FF]━━━━━━━━━━━━━\n"
        f"[C][E6E6FA]Name    : [9AD0FF]{name}\n"
        f"[C][E6E6FA]UID     : [9AD0FF]{xMsGFixinG(uid)}\n"
        f"[C][E6E6FA]Region  : [9AD0FF]{region_code}\n"
        f"[C][E6E6FA]Status  : [{status_color}]{status_text}\n"
        f"[C][E6E6FA]Period  : [{period_color}]{period_text}\n"
        f"[C][B][5DA9FF]━━━━━━━━━━━━━"
    )


# ═══════════════════════════════════════════════════════════════
# 5bot_core.py — TANBIR YT TCP BOT SUPER BOT (Online TCP Handler)
# ═══════════════════════════════════════════════════════════════

async def TcPOnLine(ip, port, key, iv, AutHToKen, reconnect_delay=0.5):
    global online_writer, whisper_writer, region
    global pending_ghost_future, ghost_team_id, ghost_squad_code
    global emote_hijack, bot_uid

    ka_task = None
    while True:
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            online_writer = writer
            token_bytes = bytes.fromhex(AutHToKen) if isinstance(AutHToKen, str) else AutHToKen
            writer.write(token_bytes)
            await writer.drain()
            print(f"✅ ONLINE connected to {ip}:{port}")
            ka_task = asyncio.create_task(_keepalive_loop(writer, region, 3.0))

            while True:
                data = await reader.read(9999)
                if not data:
                    break
                hex_data = data.hex()

                if hex_data.startswith("0f00") and len(hex_data) > 100:
                    try:
                        print("📡 Received status response packet")
                        proto_part = f'08{hex_data.split("08", 1)[1]}'
                        parsed = get_available_room(proto_part)
                        if parsed:
                            pj = json.loads(parsed)
                            if "2" in pj and pj["2"]["data"] == 15:
                                player_id     = pj["5"]["data"]["1"]["data"]["1"]["data"]
                                player_status = get_player_status(proto_part)
                                entry = {
                                    "status":      player_status,
                                    "packet":      proto_part,
                                    "timestamp":   time.time(),
                                    "full_packet": hex_data,
                                    "parsed_json": pj,
                                }
                                d1 = pj["5"]["data"]["1"]["data"]
                                if (d1.get("3", {}).get("data") == 1 and
                                        d1.get("11", {}).get("data") == 1):
                                    entry["special_state"] = "SOLO_WITH_FLAG_1"
                                if "IN ROOM" in player_status:
                                    rid = get_idroom_by_idplayer(proto_part)
                                    if rid:
                                        entry["room_id"] = rid
                                elif "INSQUAD" in player_status:
                                    lid = get_leader(proto_part)
                                    if lid:
                                        entry["leader_id"] = lid
                                save_to_cache(player_id, entry)
                                print(f"✅ Cached status: {player_id} = {player_status}")
                    except Exception as e:
                        print(f"❌ status parse error: {e}")
                    continue

                if hex_data.startswith('05') and len(hex_data) > 20 and emote_hijack:
                    try:
                        import re
                        payload = hex_data[10:]
                        packet_str = await DeCode_PackEt(payload)
                        if not packet_str or '9090' not in packet_str:
                            try:
                                decrypted = await DEc_PacKeT(payload, key, iv)
                                packet_str = await DeCode_PackEt(decrypted)
                            except Exception:
                                pass

                        if packet_str and '9090' in packet_str:
                            emote_match = re.search(r'"data":\s*(9090\d{5})', packet_str)
                            if emote_match:
                                emote_id = emote_match.group(1)
                                all_ids = re.findall(r'"data":\s*(\d{8,12})', packet_str)
                                sender_uid = None
                                for u in all_ids:
                                    if str(u) != str(bot_uid) and not str(u).startswith('9090'):
                                        sender_uid = u
                                        break

                                if emote_id and sender_uid and str(sender_uid) != str(bot_uid):
                                    bot_self_emote = await Emote_k(int(bot_uid), int(emote_id), key, iv, region)
                                    if online_writer:
                                        online_writer.write(bot_self_emote)
                                        await online_writer.drain()
                                    print(f"\n🎯 MIMIC SUCCESS!\n   👤 From: {sender_uid}\n   🎭 Emote: {emote_id}")
                    except Exception as e:
                        print(f"❌ Mimic error: {e}")

                if not hex_data.startswith("0500"):
                    continue

                try:
                    packet_json = json.loads(await DeCode_PackEt(hex_data[10:]))
                except Exception:
                    continue

                try:
                    if ('5' in packet_json and 'data' in packet_json['5'] and
                        '1' in packet_json['5']['data'] and '8' in packet_json['5']['data']):
                        owner = packet_json['5']['data']['1']['data']
                        code = packet_json['5']['data']['8']['data']
                        print(f"📩 স্কোয়াড ইনভাইট from {owner}")
                        join_pkt = await SKANHAIYAAccepted(owner, code, key, iv, region)
                        if join_pkt and online_writer:
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', join_pkt)
                        asyncio.create_task(auto_unready(owner, key, iv))   # ★ ইনভাইটে ঢুকলেও অটো আনরেডি
                except Exception:
                    pass

                try:
                    uid_g, chat_code, squad_code = await GeTSQDaTa(packet_json)
                    if uid_g is not None:
                        asyncio.create_task(auto_unready(uid_g, key, iv))   # ★ অটো আনরেডি (চ্যাট কানেকশনের ওপর নির্ভর করে না)
                        INV_JOIN = await AutH_Chat(3, uid_g, chat_code, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'ChaT', INV_JOIN)
                        asyncio.create_task(send_welcome(uid_g, key, iv))
                        # Send lobby emote 909000062 on squad join
                        try:
                            lobby_emote_pkt = await Emote_k(int(bot_uid), 909000062, key, iv, region)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', lobby_emote_pkt)
                        except Exception:
                            pass

                        try:
                            p1 = await DEVIL1(uid_g, key, iv)
                            p2 = await DEVIL(uid_g, key, iv)
                            if p1 and online_writer:
                                online_writer.write(p1)
                                await online_writer.drain()
                                await asyncio.sleep(0.2)
                            if p2 and online_writer:
                                online_writer.write(p2)
                                await online_writer.drain()
                        except Exception:
                            pass
                except Exception:
                    pass

                # ★ স্টার্ট দিলে অটো রিজেক্ট (সাইলেন্ট)
                try:
                    if _current_squad_leader:
                        if SQUAD_DEBUG_LOG:
                            try:
                                with open("squad_packets.log", "a", encoding="utf-8") as _lf:
                                    _lf.write(json.dumps(packet_json, ensure_ascii=False)[:2000] + "\n")
                                print(f"[SQUAD-PKT] top={list(packet_json.keys())} f1={packet_json.get('1',{}).get('data')} f4={packet_json.get('4',{}).get('data')}")
                            except Exception:
                                pass
                        if is_start_request(packet_json):
                            asyncio.create_task(auto_reject_start(_current_squad_leader, key, iv))
                        elif auto_unready_enabled and time.time() < _join_window_until:
                            asyncio.create_task(send_unready_now(_current_squad_leader, key, iv))
                except Exception:
                    pass

                try:
                    if pending_ghost_future and not pending_ghost_future.done():
                        f5 = packet_json.get('5', {}).get('data', {})
                        if '31' in f5:
                            ghost_squad_code = f5['31'].get('data')
                        if '1' in f5:
                            ghost_team_id = f5['1'].get('data')
                        if ghost_team_id and ghost_squad_code:
                            pending_ghost_future.set_result(True)
                except Exception:
                    pass

                try:
                    if packet_json.get('4', {}).get('data') == 8:
                        f5 = packet_json.get('5', {}).get('data', {})
                        if f5.get('2', {}).get('data') == 5:
                            chat_code = f5.get('17', {}).get('data')
                            if chat_code is not None:
                                WELCOMED.pop(chat_code, None)
                                globals()['_current_squad_leader'] = None
                                LeAvE = await leave_channel_req(chat_code, 3, key, iv)
                                await SEndPacKeT(whisper_writer, online_writer, 'ChaT', LeAvE)
                                print("🚪 কিক হয়েছেন! চ্যানেল ছেড়ে দেওয়া হয়েছে")
                except Exception:
                    pass

            if ka_task:
                ka_task.cancel()
            writer.close()
            await writer.wait_closed()
            online_writer = None
            globals()['_current_squad_leader'] = None   # কানেকশন গেছে — গ্রুপও গেছে
        except Exception as e:
            print(f"Online error: {ip}:{port} - {e}")
            if ka_task:
                ka_task.cancel()
            online_writer = None
            globals()['_current_squad_leader'] = None
        await asyncio.sleep(reconnect_delay)


# ═══════════════════════════════════════════════════════════════
# 6bot_core.py — Chat TCP Handler (Part A)
# ═══════════════════════════════════════════════════════════════

async def TcPChaT(ip, port, AutHToKen, key, iv, ready_event, region,
                  clan_id=None, clan_data=None, reconnect_delay=0.5):
    global whisper_writer, online_writer, spm_tasks, ToKen, bot_uid
    global bot_enabled, emote_hijack, spam_targets
    global evo_cycle_running, evo_cycle_task, ban_task, ban_running, ban_targets
    global new_emote_cycle_running, new_emote_cycle_task
    global fast_spam_running, fast_spam_task
    global custom_spam_running, custom_spam_task
    global msg_spam_running, msg_spam_task, mg_spam_task
    global reject_spam_running, reject_spam_task
    global freeze_running, freeze_task
    global _clan_message_task, _clan_msg_key, _clan_msg_iv
    global _clan_msg_bot_uid, _clan_msg_clan_id

    print(f"📡 {region} → TCP CHAT connecting...")

    chat_ka_task = None
    while True:
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            whisper_writer = writer
            bytes_payload = bytes.fromhex(AutHToKen) if isinstance(AutHToKen, str) else AutHToKen
            whisper_writer.write(bytes_payload)
            await whisper_writer.drain()
            ready_event.set()
            print(f"✅ CHAT connected to {ip}:{port}")
            chat_ka_task = asyncio.create_task(_keepalive_loop(writer, region, 8.0))

            if clan_id and clan_data:
                try:
                    pK = await AuthClan(clan_id, clan_data, key, iv)
                    whisper_writer.write(pK)
                    await whisper_writer.drain()
                    print(f"✅ AuthClan sent for clan {clan_id}")
                except Exception as e:
                    print(f"❌ AuthClan failed: {e}")
            else:
                if not getattr(TcPChaT, "_no_clan_notice_shown", False):
                    print("ℹ️ No clan_id/clan_data — clan chat unavailable (notice shown once)")
                    TcPChaT._no_clan_notice_shown = True

            if clan_id and clan_id > 0:
                if _clan_message_task is None or _clan_message_task.done():
                    _clan_msg_key = key
                    _clan_msg_iv = iv
                    _clan_msg_bot_uid = int(bot_uid) if bot_uid else 0
                    _clan_msg_clan_id = int(clan_id)
                    _clan_message_task = asyncio.create_task(clan_message_loop())
                    print(f"[CLAN] Auto-message task started for clan {_clan_msg_clan_id}")

            for tgt in spam_targets:
                if tgt not in spm_tasks or spm_tasks[tgt].done():
                    spm_tasks[tgt] = asyncio.create_task(spm_loop(tgt, key, iv))

            while True:
                data = await reader.read(9999)
                if not data:
                    break
                if not data.hex().startswith("120000"):
                    continue

                try:
                    response = await DecodeWhisperMessage(data.hex()[10:])
                    uid = response.Data.uid
                    chat_id = response.Data.Chat_ID
                    XX = response.Data.chat_type
                    inPuTMsG = response.Data.msg.lower()
                    msg_raw = response.Data.msg
                except Exception:
                    continue

                try:
                    msg_str = await DeCode_PackEt(data.hex()[10:])
                    chatdata = json.loads(msg_str) if msg_str else {}

                    if "5" in chatdata and "data" in chatdata["5"]:
                        inner = chatdata["5"]["data"]

                        if "8" in inner and "data" in inner["8"]:
                            raw_data = inner["8"]["data"]
                            try:
                                data_json = json.loads(raw_data)
                                packet_type = data_json.get("type")

                                if packet_type == "Sticker":
                                    target_uid = inner["1"]["data"]
                                    if str(target_uid) != str(bot_uid) and NUMBER_EMOTES:
                                        random_emote_key = random.choice(list(NUMBER_EMOTES.keys()))
                                        emote_id = NUMBER_EMOTES[random_emote_key]
                                        emote_packet = await Emote_k(int(target_uid), int(emote_id), key, iv, region)
                                        if emote_packet and online_writer:
                                            online_writer.write(emote_packet)
                                            await online_writer.drain()
                                            print(f"🎭 Sticker Reply: Emote {emote_id} sent to {target_uid}")
                                        sticker_reply = dz(D_CAT, CAT_COLOR) + "[B][C][00FF00]✨ Please Show Your Best Emotes! 😊🔥"
                                        await safe_send_message(XX, sticker_reply, target_uid, chat_id, key, iv)

                                elif packet_type == "Title":
                                    sender_uid = inner["1"]["data"]
                                    title_id = data_json.get("TitleID")

                                    if str(sender_uid) != str(bot_uid):
                                        try:
                                            nickname = response.Data.Details.Nickname
                                        except Exception:
                                            nickname = "Player"

                                        if str(sender_uid) == str(admin_uid):
                                            reply_msg = bunny_frame(
                                                f"[B][C][00FF00]Wᴇʟᴄᴏᴍᴇ Mʏ Oᴡɴᴇʀ ⬩➤ {nickname}"
                                                f"[FFFF00]Aᴩɴʀ Tɪᴛʟᴇ Sᴜɴᴅᴏʀ ᴛᴏ."
                                                f"[00FFFF]Aᴍɪ Cᴏᴩʏ Kᴏʀᴇꜱɪ Rᴀɢ Kᴏɪʀᴇɴ ɴᴀ!!",
                                                frame_color="FFD700",
                                            )
                                        else:
                                            reply_msg = bunny_frame(
                                                f"[B][C][00FF00]👑 TANBIR YT BOT — Respect Everyone, "
                                                f"Stay Legendary! ❤️",
                                                frame_color="FF69B4",
                                            )

                                        await safe_send_message(XX, reply_msg, sender_uid, chat_id, key, iv)
                                        await asyncio.sleep(0.2)

                                        title_packet = await convert_kyro_to_your_system(
                                            target_uid=sender_uid,
                                            chat_id=chat_id,
                                            key=key,
                                            iv=iv,
                                            nickname="welcome to TANBIR YT TCP BOT",
                                            title_id=title_id
                                        )
                                        if title_packet and whisper_writer:
                                            whisper_writer.write(title_packet)
                                            await whisper_writer.drain()
                                            print(f"✅ Title {title_id} copied from {sender_uid}")

                                        if NUMBER_EMOTES:
                                            random_key = random.choice(list(NUMBER_EMOTES.keys()))
                                            emote_id = NUMBER_EMOTES[random_key]
                                            emote_pkt = await Emote_k(int(sender_uid), int(emote_id), key, iv, region)
                                            if emote_pkt and online_writer:
                                                online_writer.write(emote_pkt)
                                                await online_writer.drain()
                                                print(f"🎭 Title Reply: Emote {emote_id} sent to {sender_uid}")
                            except Exception:
                                pass
                except Exception:
                    pass

                # When bot is OFF, only admin can use /on, /off, /add, /remove, /joinclan, /leaveclan
                _ADMIN_CMDS_ALWAYS = ('/on', '/off', '/add ', '/remove ', '/fd_list', '/fd_list_rq', '/Bio', '/bio', '/joinclan ', '/leaveclan', '/guild_join ', '/guild_leave')
                if not bot_enabled and not is_admin(uid):
                    continue
                if not bot_enabled and is_admin(uid):
                    if not any(inPuTMsG.strip().startswith(c) or inPuTMsG.strip() == c.strip()
                               for c in _ADMIN_CMDS_ALWAYS) and match_admin_cmd(inPuTMsG) is None:
                        continue

                # ═══════════════════════════════════════════════
                # 🔑 /naw_admin  /adm_rm  /adm_list  (আলাদা, সবার আগে)
                # ═══════════════════════════════════════════════
                if match_admin_cmd(msg_raw) is not None:
                    await handle_admin_command(XX, msg_raw, uid, chat_id, key, iv)
                    continue

                # ═══════════════════════════════════════════════
                # /menu
                # ═══════════════════════════════════════════════
                if inPuTMsG.strip().startswith('/menu'):
                    parts = inPuTMsG.strip().split()
                    page = 1
                    if len(parts) >= 2:
                        try:
                            page = int(parts[1])
                        except Exception:
                            page = 1
                    try:
                        menu_text = get_menu_page(page, per_page=5)
                        await send_long_message(XX, menu_text, uid, chat_id, key, iv)
                        print(f"📋 /menu page {page} sent")
                    except Exception as e:
                        print(f"/menu error: {e}")
                        await safe_send_message(
                            XX, f"[B][C][FF0000]❌ Menu error: {str(e)[:60]}",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /on  /off
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/on':
                    if not is_admin(uid):
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন /on ব্যবহার করতে পারে",
                            uid, chat_id, key, iv
                        )
                    else:
                        globals()['bot_enabled'] = True
                        await safe_send_message(
                            XX,
                            "[B][C][00FF00]╔══════════════╗\n"
                            "[B][C][00FF00]║  ✅ BOT ON   ║\n"
                            "[B][C][00FF00]╚══════════════╝\n"
                            "[B][C][FFFFFF]বট এখন সক্রিয় আছে!",
                            uid, chat_id, key, iv
                        )

                elif inPuTMsG.strip() == '/off':
                    if not is_admin(uid):
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন /off ব্যবহার করতে পারে",
                            uid, chat_id, key, iv
                        )
                    else:
                        globals()['bot_enabled'] = False
                        await safe_send_message(
                            XX,
                            "[B][C][FF0000]╔══════════════╗\n"
                            "[B][C][FF0000]║  ⛔ BOT OFF  ║\n"
                            "[B][C][FF0000]╚══════════════╝\n"
                            "[B][C][FFFFFF]বট এখন বন্ধ — শুধু অ্যাডমিন /on দিতে পারবে",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                                # ═══════════════════════════════════════════════
                # /help
                # ═══════════════════════════════════════════════
                if inPuTMsG.strip() in ("/help", "help", "bot help", "/TANBIR YT", "/tanbir"):
                    h1 = f"""[B][C][00BFFF]∧,,,∧\n[B][C][FF69B4]( ̳• · • ̳)\n[B][C][ADFF2F]/    づ♡\n[B][C][00BFFF]TANBIR YT MENU 01\n[B][C][{CAT_COLOR}]{D_CAT}
[B][C][ffffff]╔══════════════════════════╗
[B][C][ffffff]║   ⚡ TANBIR YT ⚡   ║
[B][C][ffffff]║      VERSION  OB56       ║
[B][C][ffffff]╚══════════════════════════╝
[C][B][00ffff]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[C][B][00ffff]         🎮 PLAYER  CMD 🎮
[C][B][00ffff]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[C][B][00ff00]┣ ⬩➤ [FFA500]/join [ffff00]<code> [ffffff]» Join Squad
[C][B][00ff00]┣ ⬩➤ [DDA0DD]/exit [ffffff]» Leave Squad
[C][B][00ff00]┣ ⬩➤ [F0E68C]/5 [ffffff]» 5 Player Group
[C][B][00ff00]┣ ⬩➤ [7B68EE]/6 [ffffff]» 6 Player Group
[C][B][00ff00]┣ ⬩➤ [00FA9A]/spm [ffff00]<uid> [ffffff]» Send Requests
[C][B][00ff00]┣ ⬩➤ [FF6347]/stp [ffff00]<uid> [ffffff]» Stop Requests
[C][B][00ff00]┣ ⬩➤ [B0E0E6]/s1~s5 [ffff00]<uid> [ffffff]» Badge Spam
[C][B][00ffff]━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""

                    h2 = f"""[B][C][FF69B4]∧,,,∧\n[B][C][FF69B4]( ̳• · • ̳)\n[B][C][ADFF2F]/    づ♡\n[B][C][FF69B4]TANBIR YT MENU 02\n[B][C][ff5733]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[C][B][ff5733]        🎭 EMOTE  CMD 🎭
[C][B][ff5733]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][{DANCE_COLOR}]{D_DANCE}
[C][B][ffff00]┣ ⬩➤ [FFB6C1]/e [ffff00]<uid> <emote> [ffffff]» Send Emote
[C][B][ffff00]┣ ⬩➤ [00BFFF]/e [ffff00]<name> [ffffff]» Named Emote
[C][B][ffff00]┣ ⬩➤ [FF69B4]/evo [ffff00]<uid> <1-21> [ffffff]» Evo Emote
[C][B][ffff00]┣ ⬩➤ [FFA500]/evos [ffffff]» Evo Cycle
[C][B][ffff00]┣ ⬩➤ [DDA0DD]/sevos [ffffff]» Stop Cycle\n[C][B][ffff00]┣ ⬩➤ [00FF99]/new [1-21] [ffffff]» Custom Emote\n[C][B][ffff00]┣ ⬩➤ [00FF99]/new on [ffffff]» Auto Emote Cycle\n[C][B][ffff00]┣ ⬩➤ [FF6B6B]/nw stop [ffffff]» Stop New Cycle
[C][B][ffff00]┣ ⬩➤ [F0E68C]/sticker [ffffff]» Random Sticker
[C][B][ffff00]┣ ⬩➤ [7B68EE]/b [ffff00]<1-14> [1|2] [ffffff]» Send Bundle
[C][B][ffff00]┣ ⬩➤ [00FA9A]/animation [ffff00]<1-12> [ffffff]» Animation
[C][B][ffff00]┣ ⬩➤ [FF6347]/magic [ffff00]<code> [ffffff]» Magic Bundle
[C][B][ff5733]━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""

                    h3 = f"""[B][C][ADFF2F]∧,,,∧\n[B][C][FF69B4]( ̳• · • ̳)\n[B][C][ADFF2F]/    づ♡\n[B][C][ADFF2F]TANBIR YT MENU 03\n[B][C][1abc9c]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[C][B][1abc9c]        💬 FUN  CMD 💬
[C][B][1abc9c]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][{KISS_COLOR}]{D_KISS}
[C][B][00ff00]┣ ⬩➤ [B0E0E6]/love [ffff00]<name> [ffffff]» Love Messages
[C][B][00ff00]┣ ⬩➤ [FFB6C1]/gali [ffff00]<name> [ffffff]» Gaali Messages
[C][B][00ff00]┣ ⬩➤ [00BFFF]/rt [ffff00]<name> [ffffff]» Roast
[C][B][00ff00]┣ ⬩➤ [FF69B4]/praisa [ffff00]<name> [ffffff]» Praise
[C][B][00ff00]┣ ⬩➤ [FFA500]/later [ffff00]<name> [ffffff]» Love Letter
[C][B][00ff00]┣ ⬩➤ [DDA0DD]/sadlater [ffff00]<name> [ffffff]» Sad Letter
[C][B][00ff00]┣ ⬩➤ [F0E68C]/joke [ffffff]» Hindi Joke
[C][B][00ff00]┣ ⬩➤ [7B68EE]/luck [ffff00]<name> [ffffff]» Fortune
[C][B][00ff00]┣ ⬩➤ [00FA9A]/quiz [ffffff]» Quiz Game
[C][B][1abc9c]━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""

                    h4 = f"""[B][C][FFA500]∧,,,∧\n[B][C][FF69B4]( ̳• · • ̳)\n[B][C][ADFF2F]/    づ♡\n[B][C][FFA500]TANBIR YT MENU 04\n[B][C][ff0000]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[C][B][ff0000]        🔑 ADMIN  CMD 🔑
[C][B][ff0000]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[C][B][e84393]┣ ⬩➤ [FF6347]/add [ffff00]<uid> [ffffff]» Friend Add
[C][B][e84393]┣ ⬩➤ [B0E0E6]/remove [ffff00]<uid> [ffffff]» Friend Remove
[C][B][e84393]┣ ⬩➤ [FFB6C1]/fd_list [ffffff]» Game Friends Names
[C][B][e84393]┣ ⬩➤ [00BFFF]/fd_list_rq [ffffff]» Friend Requests Waiting List
[C][B][e84393]┣ ⬩➤ [FF69B4]/Bio [ffff00]<text> [ffffff]» Bot Bio (max 50)
[C][B][e84393]┣ ⬩➤ [FFA500]/joinclan [ffff00]<id> [ffffff]» Clan Join
[C][B][e84393]┣ ⬩➤ [DDA0DD]/leaveclan [ffffff]» Clan Leave
[C][B][e84393]┣ ⬩➤ [F0E68C]/guild_join [ffff00]<id> [ffffff]» Guild Join
[C][B][e84393]┣ ⬩➤ [7B68EE]/guild_leave [ffffff]» Guild Leave
[C][B][e84393]┣ ⬩➤ [00FA9A]/on [ffffff]» Bot ON
[C][B][e84393]┣ ⬩➤ [FF6347]/off [ffffff]» Bot OFF
[C][B][e84393]┣ ⬩➤ [B0E0E6]/naw_admin [ffff00]<uid> [ffffff]» Make Admin (Owner)
[C][B][e84393]┣ ⬩➤ [FFB6C1]/adm_rm [ffff00]<uid> [ffffff]» Remove Admin (Owner)
[C][B][e84393]┣ ⬩➤ [00BFFF]/adm_ck [ffffff]» Admin Names
[C][B][ff0000]━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""

                    h5 = f"""[B][C][DDA0DD]∧,,,∧\n[B][C][FF69B4]( ̳• · • ̳)\n[B][C][ADFF2F]/    づ♡\n[B][C][DDA0DD]TANBIR YT MENU 05\n[B][C][9b59b6]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[C][B][9b59b6]        ⭐ BOT  INFO ⭐
[C][B][9b59b6]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[C][B][0000ff]┣ Tᴄᴩ Bᴏᴛ         [00ff00]✓  
[C][B][0000ff]┣ Gʟᴏʀʏ Bᴏᴛ        [00ff00]✓
[C][B][0000ff]┣ Lᴇᴠᴇʟ ᴜᴩ Bᴏᴛ     [00ff00]✓
[C][B][0000ff]┣ Lɪᴋᴇ Bᴏᴛ         [00ff00]✓
[C][B][0000ff]┣ Aʟʟ Fɪʟᴇ Aᴠᴀɪʟᴀʙʟᴇ  [00ff00]✓
[C][B][9b59b6]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[C][B][ff5733]✈️ Telegram : [ffffff]@Tanvir_owne
[C][B][9b59b6]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[C][B][00ffff]⚡ TANBIR YT — ᴀʟᴡᴀʏꜱ ᴏɴ ⚡
[C][B][9b59b6]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][{BUNNY_COLOR}](\\_/)
[B][C][{BUNNY_COLOR}](◑.◑)
[B][C][{BUNNY_COLOR}]/>  _  <\\"""

                    for m in (h1, h2, h3, h4, h5):
                        if m is h4:
                            await send_design(XX, D_EYES, EYES_COLOR, uid, chat_id, key, iv)
                        try:
                            await send_long_message(XX, m, uid, chat_id, key, iv)
                        except Exception as e:
                            print(f"/help error: {e}")
                        await asyncio.sleep(0.15)

                # ═══════════════════════════════════════════════
                # /admin
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == "/admin":
                    msg = f"""[B][C][9b59b6]╔══════════════════════════╗
[B][C][9b59b6]║  👑 TANBIR YT TCP ADMIN 👑  ║
[B][C][9b59b6]╚══════════════════════════╝
[B][C][ff0000]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][00ffff]🎯 Aᴠᴀɪʟᴀʙʟᴇ Bᴏᴛꜱ :
[B][C][00ff00]┣ ⬩➤ [ffffff]Pʀᴇᴍɪᴜᴍ Bᴏᴛ
[B][C][00ff00]┣ ⬩➤ [ffffff]Gʟᴏʀʏ Bᴏᴛ
[B][C][00ff00]┣ ⬩➤ [ffffff]Fʀɪᴇɴᴅ Sᴩᴍ Bᴏᴛ
[B][C][00ff00]┣ ⬩➤ [ffffff]Cʟᴀɴ Bᴏᴛ
[B][C][00ff00]┣ ⬩➤ [ffffff]Tᴄᴩ Oɴʟɪɴᴇ Bᴏᴛ
[B][C][ff0000]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][1abc9c]🔑 Aᴅᴍɪɴ Cᴏᴍᴍᴀɴᴅꜱ :
[B][C][e84393]┣ ⬩➤ [ffffff]/add [ffff00]<uid>
[B][C][e84393]┣ ⬩➤ [ffffff]/remove [ffff00]<uid>
[B][C][e84393]┣ ⬩➤ [ffffff]/fd_list
[B][C][e84393]┣ ⬩➤ [ffffff]/Bio [ffff00]<text>
[B][C][e84393]┣ ⬩➤ [ffffff]/joinclan [ffff00]<id>
[B][C][e84393]┣ ⬩➤ [ffffff]/leaveclan
[B][C][e84393]┣ ⬩➤ [ffffff]/on [ffffff]• [ffffff]/off
[B][C][e84393]┣ ⬩➤ [ffffff]/naw_admin [ffff00]<uid>
[B][C][e84393]┣ ⬩➤ [ffffff]/adm_rm [ffff00]<uid>
[B][C][ff0000]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][ff5733]✈️ Telegram : [ffffff]@TANBIR YT_FILEX
[B][C][ff0000]━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][ffff00]⚡ Bᴏᴛꜱ Kɪɴʟᴇ Dᴍ Kʀᴏ!! ⚡"""
                    await send_design(XX, D_EYES, EYES_COLOR, uid, chat_id, key, iv)
                    P = await SEndMsG(XX, msg, uid, chat_id, key, iv)
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /s1 - /s5 (badge spam)
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/s1'):
                    await handle_badge_command('s1', inPuTMsG, uid, chat_id, key, iv, region, XX)
                elif inPuTMsG.strip().startswith('/s2'):
                    await handle_badge_command('s2', inPuTMsG, uid, chat_id, key, iv, region, XX)
                elif inPuTMsG.strip().startswith('/s3'):
                    await handle_badge_command('s3', inPuTMsG, uid, chat_id, key, iv, region, XX)
                elif inPuTMsG.strip().startswith('/s4'):
                    await handle_badge_command('s4', inPuTMsG, uid, chat_id, key, iv, region, XX)
                elif inPuTMsG.strip().startswith('/s5'):
                    await handle_badge_command('s5', inPuTMsG, uid, chat_id, key, iv, region, XX)

                # ═══════════════════════════════════════════════
                # /5 - create a 5-player squad — ⭐ FULLY FIXED ⭐
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/5') and not inPuTMsG.strip().startswith('/50'):
                    try:
                        await safe_send_message(
                            XX,
                            f"[B][C]{get_random_color()}\n\n5 Pʟᴀʏᴇʀꜱ Gʀᴩ Cʀᴇᴀᴛᴇɪɴɢ...\n",
                            uid, chat_id, key, iv
                        )

                        # Step 1: Bot opens squad (bot = captain)
                        PAc = await OpEnSq_new(key, iv, region)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', PAc)
                        await asyncio.sleep(1.5)

                        # Step 2: Upgrade squad to 5 slots
                        # ⭐ FIX: captain = bot_uid (আগে ভুল ছিল uid = admin)
                        captain = int(bot_uid) if bot_uid else int(uid)
                        C = await cHSq_new(5, captain, key, iv, region)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', C)
                        print(f"[TEAM5] Upgrade packet sent with captain={captain}")
                        await asyncio.sleep(1.5)

                        # Step 3: Invite the admin (3 retries for packet loss)
                        for attempt in range(3):
                            V = await SEnd_InV_new(5, uid, key, iv, region)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', V)
                            print(f"[TEAM5] Invite attempt {attempt+1} → uid={uid} (region={region})")
                            await asyncio.sleep(1.0)

                        await asyncio.sleep(1.0)

                        # Step 4: Bot exits → admin becomes new captain
                        E = await ExiT(None, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', E)

                        await safe_send_message(
                            XX,
                            "[B][C][00FF00]✅ 5 Pʟᴀʏᴇʀ ɢʀᴩ ᴄʀᴇᴀᴛᴇ Sᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ!\n"
                            "[B][C][FFFF00]📩 Iɴᴠɪᴛᴇ Sᴇɴᴅ Sᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ ",
                            uid, chat_id, key, iv
                        )
                    except Exception as e:
                        print(f"Team5 error: {e}")
                        await safe_send_message(
                            XX,
                            f"[B][C][FF0000]❌ Team5 error: {str(e)[:80]}",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /6 - create a 6-player squad
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/6' or inPuTMsG.strip().startswith('/6 '):
                    try:
                        await safe_send_message(
                            XX,
                            f"[B][C]{get_random_color()}\n\n6 Pʟᴀʏᴇʀꜱ Gʀᴩ Cʀᴇᴀᴛᴇɪɴɢ...\n",
                            uid, chat_id, key, iv
                        )

                        # Step 1: Bot opens squad (bot = captain)
                        PAc = await OpEnSq_new(key, iv, region)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', PAc)
                        await asyncio.sleep(1.5)

                        # Step 2: Upgrade squad to 6 slots
                        captain = int(bot_uid) if bot_uid else int(uid)
                        C = await cHSq_size(6, captain, key, iv, region)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', C)
                        print(f"[TEAM6] Upgrade packet sent with captain={captain}")
                        await asyncio.sleep(1.5)

                        # Step 3: Invite the admin (3 retries for packet loss)
                        for attempt in range(3):
                            V = await SEnd_InV_new(6, uid, key, iv, region)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', V)
                            print(f"[TEAM6] Invite attempt {attempt+1} → uid={uid} (region={region})")
                            await asyncio.sleep(1.0)

                        await asyncio.sleep(1.0)

                        # Step 4: Bot exits → admin becomes new captain
                        E = await ExiT(None, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', E)

                        await safe_send_message(
                            XX,
                            "[B][C][00FF00]✅ 6 Pʟᴀʏᴇʀ ɢʀᴩ ᴄʀᴇᴀᴛᴇ Sᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ!\n"
                            "[B][C][FFFF00]📩 Iɴᴠɪᴛᴇ Sᴇɴᴅ Sᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ ",
                            uid, chat_id, key, iv
                        )
                    except Exception as e:
                        print(f"Team6 error: {e}")
                        await safe_send_message(
                            XX,
                            f"[B][C][FF0000]❌ Team6 error: {str(e)[:80]}",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /join
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/join '):
                    try:
                        code = inPuTMsG.split('/join ')[1].strip()
                        EM = await JoinSq_original(code, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', EM)
                        await safe_send_message(
                            XX,
                            f"[B][C]{get_random_color()}\n✅ স্কোয়াড জয়েন হয়েছে: {code}",
                            uid, chat_id, key, iv
                        )
                    except Exception as e:
                        print(f"Join error: {e}")

                # ═══════════════════════════════════════════════
                # /exit  /leave
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/exit') or inPuTMsG.startswith('/leave'):
                    exit_message = (
                        dz(D_CAT, CAT_COLOR)
                        + "[B][C][00FFFF]🙏 ধন্যবাদ আমাদের সাথে খেলার জন্য!\n"
                        "[B][C][FFD700]✨ Stay Respected, Stay Legendary ✨\n"
                        "[B][C][00FF00]আবার দেখা হবে, চ্যাম্পিয়ন! ❤️"
                    )
                    await safe_send_message(XX, exit_message, uid, chat_id, key, iv)
                    await asyncio.sleep(0.3)
                    # Send exit emote 909000134 before leaving
                    try:
                        exit_emote_pkt = await Emote_k(int(uid), 909000134, key, iv, region)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', exit_emote_pkt)
                        await asyncio.sleep(0.2)
                    except Exception:
                        pass
                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', await ExiT(uid, key, iv))
                    globals()['_current_squad_leader'] = None   # গ্রুপ ছেড়েছে — আনরেডি লুপ থামবে

                # ═══════════════════════════════════════════════
                # /spm <uid>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/spm '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        tgt = parts[1]
                        if tgt in spm_tasks:
                            spm_tasks[tgt].cancel()
                        spam_targets.add(tgt)
                        save_spam_targets()
                        spm_tasks[tgt] = asyncio.create_task(spm_loop(tgt, key, iv))
                        await safe_send_message(
                            XX,
                            f"[B][C][FFFFFF]✅ {tgt} এর জন্য স্প্যাম শুরু",
                            uid, chat_id, key, iv
                        )
                    else:
                        await safe_send_message(
                            XX, "[B][C][FF0000]ব্যবহার: /spm <uid>",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /stp <uid>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/stp '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2 and parts[1] in spm_tasks:
                        spm_tasks[parts[1]].cancel()
                        del spm_tasks[parts[1]]
                        if parts[1] in spam_targets:
                            spam_targets.remove(parts[1])
                            save_spam_targets()
                        await safe_send_message(
                            XX, "[B][C][FFFFFF]✅ স্প্যাম বন্ধ",
                            uid, chat_id, key, iv
                        )
                    else:
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ কোনো সক্রিয় স্প্যাম নেই",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /fd_list — admin only — ফ্রেন্ডলিস্টের নাম
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().lower() == '/fd_list':
                    if not is_admin(uid):
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন /fd_list ব্যবহার করতে পারে",
                            uid, chat_id, key, iv
                        )
                    else:
                        await safe_send_message(
                            XX, "[B][C][FFFF00]👥 গেম ফ্রেন্ড লিস্ট আনা হচ্ছে...", uid, chat_id, key, iv
                        )
                        asyncio.create_task(fd_list_job(XX, uid, chat_id, key, iv))

                # ═══════════════════════════════════════════════
                # /fd_list_rq — admin only — pending friend requests
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().lower() == '/fd_list_rq':
                    if not is_admin(uid):
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন /fd_list_rq ব্যবহার করতে পারে",
                            uid, chat_id, key, iv
                        )
                    else:
                        await safe_send_message(
                            XX, "[B][C][FFFF00]📨 ফ্রেন্ড রিকোয়েস্ট ওয়েটিং লিস্ট আনা হচ্ছে...",
                            uid, chat_id, key, iv
                        )
                        asyncio.create_task(fd_list_rq_job(XX, uid, chat_id, key, iv))

                # ═══════════════════════════════════════════════
                # /Bio <text> — admin only — বটের বায়ো (max 50)
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() and inPuTMsG.strip().split(None, 1)[0].lower() == '/bio':
                    if not is_admin(uid):
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন /Bio ব্যবহার করতে পারে",
                            uid, chat_id, key, iv
                        )
                    else:
                        bio_parts = str(msg_raw).strip().split(None, 1)   # মূল লেখা (inPuTMsG ছোট হাতের হয়ে যায়)
                        if len(bio_parts) < 2 or not bio_parts[1].strip():
                            await safe_send_message(
                                XX,
                                f"[B][C][FF0000]ব্যবহার: /Bio <লেখা>\n[B][C][FFFF00]✍️ যেকোনো লেখা দিতে পারবেন • লিমিট সর্বোচ্চ {BIO_MAX_LEN} অক্ষর",
                                uid, chat_id, key, iv
                            )
                        else:
                            ok, msg_text = await update_bio(bio_parts[1].strip(), ToKen)
                            await safe_send_message(XX, f"[B][C][FFFFFF]{msg_text}", uid, chat_id, key, iv)

                # ═══════════════════════════════════════════════
                # /add <uid>  — admin only — HTTP friend request
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/add '):
                    if not is_admin(uid):
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন /add ব্যবহার করতে পারে",
                            uid, chat_id, key, iv
                        )
                    else:
                        parts = inPuTMsG.strip().split()
                        if len(parts) >= 2 and parts[1].isdigit():
                            tgt = parts[1]
                            await safe_send_message(
                                XX, f"[B][C][FFFF00]📨 {tgt} কে ফ্রেন্ড রিকোয়েস্ট পাঠানো হচ্ছে...",
                                uid, chat_id, key, iv
                            )
                            ok, msg_text = await send_friend_request(tgt, ToKen, region)
                            await safe_send_message(XX, f"[B][C][FFFFFF]{msg_text}", uid, chat_id, key, iv)
                        else:
                            await safe_send_message(
                                XX, "[B][C][FF0000]ব্যবহার: /add <uid>",
                                uid, chat_id, key, iv
                            )

                # ═══════════════════════════════════════════════
                # /remove <uid>  — admin only — HTTP remove friend
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/remove '):
                    if not is_admin(uid):
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন /remove ব্যবহার করতে পারে",
                            uid, chat_id, key, iv
                        )
                    else:
                        parts = inPuTMsG.strip().split()
                        if len(parts) >= 2 and parts[1].isdigit():
                            tgt = parts[1]
                            await safe_send_message(
                                XX, f"[B][C][FFFF00]🗑️ {tgt} কে ফ্রেন্ড লিস্ট থেকে সরানো হচ্ছে...",
                                uid, chat_id, key, iv
                            )
                            ok, msg_text = await remove_friend(tgt, ToKen, region)
                            await safe_send_message(XX, f"[B][C][FFFFFF]{msg_text}", uid, chat_id, key, iv)
                        else:
                            await safe_send_message(
                                XX, "[B][C][FF0000]ব্যবহার: /remove <uid>",
                                uid, chat_id, key, iv
                            )

                # ═══════════════════════════════════════════════
                # /joinclan <clan_id>  — admin only — HTTP join clan
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/joinclan '):
                    if not is_admin(uid):
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন /joinclan ব্যবহার করতে পারে",
                            uid, chat_id, key, iv
                        )
                    else:
                        parts = inPuTMsG.strip().split()
                        if len(parts) >= 2 and parts[1].isdigit():
                            clan = parts[1]
                            await safe_send_message(
                                XX, f"[B][C][FFFF00]🏰 ক্ল্যান {clan} জয়েন হচ্ছে...",
                                uid, chat_id, key, iv
                            )
                            ok, msg_text = await join_clan_http(clan, ToKen, region)
                            await safe_send_message(XX, f"[B][C][FFFFFF]{msg_text}", uid, chat_id, key, iv)
                        else:
                            await safe_send_message(
                                XX, "[B][C][FF0000]ব্যবহার: /joinclan <clan_id>",
                                uid, chat_id, key, iv
                            )

                # ═══════════════════════════════════════════════
                # /leaveclan  — admin only — HTTP quit clan
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/leaveclan':
                    if not is_admin(uid):
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন /leaveclan ব্যবহার করতে পারে",
                            uid, chat_id, key, iv
                        )
                    else:
                        await safe_send_message(
                            XX, "[B][C][FFFF00]🚪 ক্ল্যান থেকে বের হচ্ছে...",
                            uid, chat_id, key, iv
                        )
                        ok, msg_text = await quit_clan_http(ToKen, region)
                        await safe_send_message(XX, f"[B][C][FFFFFF]{msg_text}", uid, chat_id, key, iv)

                # ═══════════════════════════════════════════════
                # /guild_join <clan_id>  — alias for /joinclan — admin only
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/guild_join '):
                    if not is_admin(uid):
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন /guild_join ব্যবহার করতে পারে",
                            uid, chat_id, key, iv
                        )
                    else:
                        parts = inPuTMsG.strip().split()
                        if len(parts) >= 2 and parts[1].isdigit():
                            clan = parts[1]
                            await safe_send_message(
                                XX, f"[B][C][FFFF00]🏰 গিল্ড {clan} জয়েন হচ্ছে...",
                                uid, chat_id, key, iv
                            )
                            ok, msg_text = await join_clan_http(clan, ToKen, region)
                            await safe_send_message(XX, f"[B][C][FFFFFF]{msg_text}", uid, chat_id, key, iv)
                        else:
                            await safe_send_message(
                                XX, "[B][C][FF0000]ব্যবহার: /guild_join <clan_id>",
                                uid, chat_id, key, iv
                            )

                # ═══════════════════════════════════════════════
                # /guild_leave  — alias for /leaveclan — admin only
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/guild_leave':
                    if not is_admin(uid):
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ শুধু অ্যাডমিন /guild_leave ব্যবহার করতে পারে",
                            uid, chat_id, key, iv
                        )
                    else:
                        await safe_send_message(
                            XX, "[B][C][FFFF00]🚪 গিল্ড থেকে বের হচ্ছে...",
                            uid, chat_id, key, iv
                        )
                        ok, msg_text = await quit_clan_http(ToKen, region)
                        await safe_send_message(XX, f"[B][C][FFFFFF]{msg_text}", uid, chat_id, key, iv)

                # ═══════════════════════════════════════════════
                # /gh <teamcode> <name>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/gh '):
                    parts = inPuTMsG.split(' ', 2)
                    if len(parts) >= 3 and bot_uid is not None:
                        teamcode = parts[1].strip()
                        name = parts[2].strip()
                        try:
                            pending_ghost_future = asyncio.Future()
                            await SEndPacKeT(
                                whisper_writer, online_writer, 'OnLine',
                                await JoinSq_original(teamcode, key, iv)
                            )
                            try:
                                await asyncio.wait_for(pending_ghost_future, timeout=8.0)
                            except asyncio.TimeoutError:
                                await safe_send_message(
                                    XX, "[B][C][FF0000]❌ কোনো উত্তর নেই",
                                    uid, chat_id, key, iv
                                )
                                pending_ghost_future = None
                                continue
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', await ExiT(None, key, iv))
                            await asyncio.sleep(0.2)
                            for _ in range(4):
                                await SEndPacKeT(
                                    whisper_writer, online_writer, 'OnLine',
                                    await GhostPakcet(ghost_team_id, name, ghost_squad_code, key, iv)
                                )
                                await asyncio.sleep(0.1)
                            await safe_send_message(
                                XX, f"[B][C][FFFFFF]✅ {name} হিসেবে ঘোস্ট জয়েন হয়েছে",
                                uid, chat_id, key, iv
                            )
                            pending_ghost_future = None
                        except Exception as e:
                            await safe_send_message(
                                XX, f"[B][C][FF0000]❌ {e}",
                                uid, chat_id, key, iv
                            )
                            pending_ghost_future = None

                # ═══════════════════════════════════════════════
                # /msg <text> <times>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/msg '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) < 3:
                        await safe_send_message(
                            XX, "[B][C][FF0000]ব্যবহার: /msg <text> <times>",
                            uid, chat_id, key, iv
                        )
                    else:
                        try:
                            times = int(parts[-1])
                            message = ' '.join(parts[1:-1])
                            if msg_spam_task and not msg_spam_task.done():
                                msg_spam_running = False
                                msg_spam_task.cancel()
                                await asyncio.sleep(0.1)
                            msg_spam_running = True
                            msg_spam_task = asyncio.create_task(
                                msg_spam_loop(message, times, chat_id, key, iv, region)
                            )
                            await safe_send_message(
                                XX,
                                f"[B][C][FFFFFF]✅ {times}x পাঠানো হচ্ছে: {message}",
                                uid, chat_id, key, iv
                            )
                        except ValueError:
                            await safe_send_message(
                                XX, "[B][C][FF0000]ব্যবহার: /msg <text> <times>",
                                uid, chat_id, key, iv
                            )

                # ═══════════════════════════════════════════════
                # /stop msg
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/stop msg':
                    if msg_spam_task and not msg_spam_task.done():
                        msg_spam_running = False
                        msg_spam_task.cancel()
                        await safe_send_message(
                            XX, "[B][C][FFFFFF]✅ মেসেজ স্প্যাম বন্ধ",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /mg <text> [repeats]
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/mg '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) < 2:
                        await safe_send_message(
                            XX, "[B][C][FF0000]ব্যবহার: /mg <text> [repeats]",
                            uid, chat_id, key, iv
                        )
                    else:
                        try:
                            message = parts[1]
                            repeats = int(parts[2]) if len(parts) > 2 else 5
                            if repeats > 10:
                                repeats = 10
                            if mg_spam_task and not mg_spam_task.done():
                                msg_spam_running = False
                                mg_spam_task.cancel()
                                await asyncio.sleep(0.1)
                            msg_spam_running = True
                            mg_spam_task = asyncio.create_task(
                                send_wave_messages(message, repeats, chat_id, key, iv, region)
                            )
                            await safe_send_message(
                                XX,
                                f"[B][C][FFFFFF]✅ ওয়েভ শুরু: {message} x{repeats}",
                                uid, chat_id, key, iv
                            )
                        except ValueError:
                            await safe_send_message(
                                XX, "[B][C][FF0000]ব্যবহার: /mg <text> [repeats]",
                                uid, chat_id, key, iv
                            )

                # ═══════════════════════════════════════════════
                # /ban <uid>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/ban '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        if ban_task and not ban_task.done():
                            ban_running = False
                            ban_task.cancel()
                            ban_targets.clear()
                            await asyncio.sleep(0.3)
                        ban_targets.add(parts[1])
                        ban_task = asyncio.create_task(ban_loop(key, iv))
                        await safe_send_message(
                            XX,
                            f"[B][C][FFFFFF]✅ {parts[1]} এ ব্যান শুরু",
                            uid, chat_id, key, iv
                        )
                    else:
                        await safe_send_message(
                            XX, "[B][C][FF0000]ব্যবহার: /ban <uid>",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /reject <uid>  /reject_stop
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/reject '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        if reject_spam_task and not reject_spam_task.done():
                            reject_spam_running = False
                            reject_spam_task.cancel()
                            await asyncio.sleep(0.3)
                        await safe_send_message(
                            XX,
                            f"[B][C][FFFFFF]🌀 {parts[1]} এ রিজেক্ট স্প্যাম শুরু",
                            uid, chat_id, key, iv
                        )
                        reject_spam_running = True
                        reject_spam_task = asyncio.create_task(
                            reject_spam_loop(parts[1], key, iv)
                        )
                    else:
                        await safe_send_message(
                            XX, "[B][C][FF0000]ব্যবহার: /reject <uid>",
                            uid, chat_id, key, iv
                        )

                elif inPuTMsG.strip() == '/reject_stop':
                    if reject_spam_task and not reject_spam_task.done():
                        reject_spam_running = False
                        reject_spam_task.cancel()
                        await safe_send_message(
                            XX, "[B][C][FFFFFF]✅ রিজেক্ট স্প্যাম বন্ধ",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /evos  /sevos
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/evos'):
                    parts = inPuTMsG.strip().split()
                    uids = [str(uid)]
                    for p in parts[1:]:
                        if p.isdigit() and len(p) >= 7:
                            uids.append(p)
                    if evo_cycle_task and not evo_cycle_task.done():
                        evo_cycle_running = False
                        evo_cycle_task.cancel()
                        await asyncio.sleep(0.3)
                    evo_cycle_running = True
                    evo_cycle_task = asyncio.create_task(
                        evo_gun_cycle(uids, EVO_IDS, key, iv, region)
                    )
                    await safe_send_message(
                        XX, "[B][C][FFFFFF]✅ ইভো সাইকেল শুরু",
                        uid, chat_id, key, iv
                    )

                elif inPuTMsG.strip() == '/sevos':
                    if evo_cycle_task and not evo_cycle_task.done():
                        evo_cycle_running = False
                        evo_cycle_task.cancel()
                        await safe_send_message(
                            XX, "[B][C][FFFFFF]✅ ইভো সাইকেল বন্ধ",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /fast <uid> <emote>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/fast '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 3:
                        uids = []
                        emote_id = None
                        for p in parts[1:]:
                            if p.isdigit():
                                if len(p) > 3:
                                    uids.append(p)
                                else:
                                    emote_id = p
                        if uids and emote_id:
                            if fast_spam_task and not fast_spam_task.done():
                                fast_spam_running = False
                                fast_spam_task.cancel()
                            fast_spam_running = True
                            fast_spam_task = asyncio.create_task(
                                fast_emote_spam(uids, emote_id, key, iv, region)
                            )
                            await safe_send_message(
                                XX, "[B][C][FFFFFF]✅ দ্রুত স্প্যাম শুরু",
                                uid, chat_id, key, iv
                            )

                # ═══════════════════════════════════════════════
                # /p <uid> <emote> <times>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/p '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 4:
                        try:
                            tgt = parts[1]
                            emote_id = parts[2]
                            times = int(parts[3])
                            if times > 100:
                                times = 100
                            if custom_spam_task and not custom_spam_task.done():
                                custom_spam_running = False
                                custom_spam_task.cancel()
                                await asyncio.sleep(0.2)
                            custom_spam_running = True
                            custom_spam_task = asyncio.create_task(
                                custom_emote_spam(tgt, emote_id, times, key, iv, region)
                            )
                            await safe_send_message(
                                XX,
                                f"[B][C][FFFFFF]✅ কাস্টম স্প্যাম শুরু: {emote_id} x{times}",
                                uid, chat_id, key, iv
                            )
                        except ValueError:
                            await safe_send_message(
                                XX, "[B][C][FF0000]ব্যবহার: /p <uid> <emote> <times>",
                                uid, chat_id, key, iv
                            )

                # ═══════════════════════════════════════════════
                # /e <uid> <name/emote_id> | /e <name/emote_id>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/e '):
                    parts = inPuTMsG.strip().split()
                    try:
                        if len(parts) < 2:
                            await safe_send_message(
                                XX,
                                "[B][C][FF0000]ব্যবহার: /e <name> অথবা /e <uid> <name/id>",
                                uid, chat_id, key, iv
                            )
                            continue

                        last = parts[-1].lower()

                        is_raw_id = last.isdigit() and 900000000 <= int(last) <= 999999999
                        is_num = last.isdigit() and last in NUMBER_EMOTES
                        is_name = last in NAME_EMOTES or last in NAME_TO_EMOTE_ID

                        if not (is_raw_id or is_num or is_name):
                            await safe_send_message(
                                XX,
                                f"[B][C][FF0000]❌ ইমোট '{last}' পাওয়া যায়নি",
                                uid, chat_id, key, iv
                            )
                            continue

                        tgt_uids = [int(uid)] if len(parts) == 2 else [
                            int(p) for p in parts[1:-1] if p.isdigit()
                        ]

                        if is_raw_id:
                            emote_id = int(last)
                        elif is_num:
                            emote_id = NUMBER_EMOTES.get(last)
                        else:
                            emote_id = NAME_EMOTES.get(last) or NAME_TO_EMOTE_ID.get(last)

                        sc = 0
                        for t in tgt_uids:
                            try:
                                H = await Emote_k(t, int(emote_id), key, iv, region)
                                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
                                sc += 1
                                await asyncio.sleep(0.1)
                            except Exception:
                                pass

                        if sc > 0:
                            await safe_send_message(
                                XX,
                                f"[B][C][FFFFFF]✅ {sc} Pʟᴀʏᴇʀ ᴇᴍᴏᴛᴇ Sᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ!!",
                                uid, chat_id, key, iv
                            )
                    except Exception as e:
                        print(f"E cmd error: {e}")

                # ═══════════════════════════════════════════════
                # /new <1-21|on> and @new; /stop new and @stop new
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().lower() in ('@new', '/new on', '/new'):
                    if new_emote_cycle_task and not new_emote_cycle_task.done():
                        await safe_send_message(
                            XX,
                            "[B][C][FFD700]🎭 TANBIR EMOTE CYCLE\n[00FF99]ইমোট সাইকেল আগে থেকেই চালু আছে!\n[FFFFFF]বন্ধ করতে লিখুন: /stop new",
                            uid, chat_id, key, iv
                        )
                    else:
                        new_emote_cycle_running = True
                        new_emote_cycle_task = asyncio.create_task(
                            new_emote_cycle(uid, key, iv, region)
                        )
                        await safe_send_message(
                            XX,
                            "[B][C][00FFFF]╔══════════════════════════╗\n[FFD700]✦ TANBIR YT ✦\n[00FF99]╠══════════════════════════╣\n[FFFFFF]২১টি ইমোট ধারাবাহিকভাবে পাঠানো শুরু হয়েছে।\n[FF6B6B]বন্ধ করতে: /new stop\n[00FFFF]╚══════════════════════════╝",
                            uid, chat_id, key, iv
                        )

                elif inPuTMsG.strip().lower() in ('/new stop', '/stop new', '/nw stop', '@stop new'):
                    if new_emote_cycle_task and not new_emote_cycle_task.done():
                        new_emote_cycle_running = False
                        new_emote_cycle_task.cancel()
                        await safe_send_message(
                            XX,
                            "[B][C][00FFFF]╔══════════════════════════╗\n[FFD700]✦ TANBIR YT ✦\n[00FFFF]╠══════════════════════════╣\n[FF6B6B]/new বন্ধ করা হয়েছে।\n[00FFFF]╚══════════════════════════╝",
                            uid, chat_id, key, iv
                        )
                    else:
                        new_emote_cycle_running = False

                elif inPuTMsG.strip().lower().startswith('/new '):
                    new_parts = inPuTMsG.strip().split()
                    if len(new_parts) == 2 and new_parts[1].isdigit():
                        new_num = int(new_parts[1])
                        if 1 <= new_num <= len(NEW_EMOTE_IDS):
                            try:
                                new_emote_id = NEW_EMOTE_IDS[new_num - 1]
                                packet = await Emote_k(int(uid), int(new_emote_id), key, iv, region)
                                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', packet)
                                await safe_send_message(
                                    XX,
                                    f"[B][C][00FFFF]╔══════════════════════╗\\n[FFD700]✦ TANBIR YT ✦\\n[00FF99]ইমোট {new_num}/21 পাঠানো হয়েছে।\\n[00FFFF]╚══════════════════════╝",
                                    uid, chat_id, key, iv
                                )
                            except Exception as exc:
                                print(f"/new {new_num} error: {exc}")
                                await safe_send_message(
                                    XX, "[B][C][FF5555]❌ ইমোট পাঠানো যায়নি। আবার চেষ্টা করুন।",
                                    uid, chat_id, key, iv
                                )
                        else:
                            await safe_send_message(
                                XX, "[B][C][FF5555]ব্যবহার: /new 1 থেকে /new 21",
                                uid, chat_id, key, iv
                            )
                    else:
                        await safe_send_message(
                            XX, "[B][C][FFCC66]ব্যবহার: /new 1-21 অথবা /new on",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /evo <uid> <1-21>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.startswith('/evo ') and not inPuTMsG.startswith('/evos'):
                    parts = inPuTMsG.strip().split()
                    try:
                        num = None
                        uids_l = []
                        for p in parts[1:]:
                            if p.isdigit():
                                if len(p) <= 2 and num is None:
                                    num = p
                                else:
                                    uids_l.append(p)
                        if not num or not uids_l:
                            await safe_send_message(
                                XX,
                                "[B][C][FF0000]ব্যবহার: /evo <uid> <1-21>",
                                uid, chat_id, key, iv
                            )
                            continue
                        num_i = int(num)
                        if num_i not in EMOTE_MAP:
                            await safe_send_message(
                                XX,
                                "[B][C][FF0000]❌ নম্বর 1-21 এর মধ্যে হতে হবে",
                                uid, chat_id, key, iv
                            )
                            continue
                        emote_id = EMOTE_MAP[num_i]
                        for t in uids_l:
                            try:
                                H = await Emote_k(int(t), int(emote_id), key, iv, region)
                                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
                                await asyncio.sleep(0.1)
                            except Exception:
                                pass
                        await safe_send_message(
                            XX,
                            f"[B][C][FFFFFF]✅ ইভো ইমোট {num_i} পাঠানো হয়েছে",
                            uid, chat_id, key, iv
                        )
                    except Exception as e:
                        print(f"Evo error: {e}")

                # ═══════════════════════════════════════════════
                # /title  /alltitles
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/title') or inPuTMsG.strip().startswith('/alltitles'):
                    titles_list = [
                        905090075, 904990072, 904990069, 905190079,
                        904090014, 904090015, 904090024, 904090025,
                        904090026, 904090027, 904990070, 904990071
                    ]
                    await safe_send_message(
                        XX,
                        f"[B][C][FFFFFF]🎖️ {len(titles_list)} টাইটেল পাঠানো হচ্ছে...",
                        uid, chat_id, key, iv
                    )
                    for tid in titles_list:
                        try:
                            pkt = await convert_kyro_to_your_system(
                                int(uid), chat_id, key, iv,
                                nickname="welcome to TANBIR YT TCP BOT", title_id=tid
                            )
                            if pkt and whisper_writer:
                                whisper_writer.write(pkt)
                                await whisper_writer.drain()
                            await asyncio.sleep(0.4)
                        except Exception as e:
                            print(f"Title error: {e}")
                    await safe_send_message(
                        XX, "[B][C][FFFFFF]✅ সব টাইটেল পাঠানো হয়েছে!",
                        uid, chat_id, key, iv
                    )

                # ═══════════════════════════════════════════════
                # /animation
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/animation'):
                    parts = inPuTMsG.strip().split()
                    anim_ids = {
                        "1": 914000002, "2": 914000003, "3": 914038001,
                        "4": 914039001, "5": 914042001, "6": 914044001,
                        "7": 914047001, "8": 914047002, "9": 914048001,
                        "10": 914050001, "11": 914051001, "12": 914053001,
                        "13": 914055001, "14": 914056001
                    }
                    if len(parts) < 2:
                        lst = (
                            "1-rampage\n2-cannibal\n3-devil\n4-scorpio\n5-frostfire\n"
                            "6-paradox\n7-naruto\n8-aurora\n9-midnight\n"
                            "10-itachi\n11-dreamspace\n12-eclipse\n13-ben10"
                        )
                        await safe_send_message(
                            XX,
                            f"[B][C][FFFFFF]অ্যানিমেশন:\n{lst}",
                            uid, chat_id, key, iv
                        )
                    elif parts[1] in anim_ids:
                        try:
                            pkt = await animation_packet(anim_ids[parts[1]], key, iv)
                            if pkt and online_writer:
                                online_writer.write(pkt)
                                await online_writer.drain()
                            await safe_send_message(
                                XX,
                                f"[B][C][FFFFFF]✅ অ্যানিমেশন {parts[1]} পাঠানো হয়েছে!",
                                uid, chat_id, key, iv
                            )
                        except Exception as e:
                            print(f"Anim error: {e}")
                    else:
                        await safe_send_message(
                            XX, "[B][C][FF0000]❌ অ্যানিমেশন পাওয়া যায়নি",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /b <1-14> (bundle) — pauses evo cycle while running
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/b '):
                    parts = inPuTMsG.strip().split()
                    bundle_ids = {
                        "1": 914000002, "2": 914000003, "3": 914038001,
                        "4": 914039001, "5": 914042001, "6": 914044001,
                        "7": 914047001, "8": 914047002, "9": 914048001,
                        "10": 914050001, "11": 914051001, "12": 914053001,
                        "13": 914055001, "14": 914056001
                    }
                    # /b 13 → ১ম বান্ডেল, /b 13 2 → একই কোডের ২য় বান্ডেল
                    look_no = 1
                    bad_part = False
                    if len(parts) >= 3:
                        if parts[2] in ("1", "2"):
                            look_no = int(parts[2])
                        else:
                            bad_part = True
                    if bad_part:
                        await safe_send_message(
                            XX, "[B][C][FFFFFF]ব্যবহার: /b <1-14> [1|2]",
                            uid, chat_id, key, iv
                        )
                    elif len(parts) < 2 or parts[1] not in bundle_ids:
                        if len(parts) < 2:
                            await safe_send_message(
                                XX, "[B][C][FFFFFF]ব্যবহার: /b <1-14> [1|2]",
                                uid, chat_id, key, iv
                            )
                        else:
                            await safe_send_message(
                                XX, "[B][C][FF0000]❌ বান্ডেল পাওয়া যায়নি",
                                uid, chat_id, key, iv
                            )
                    else:
                        bid = bundle_ids[parts[1]]
                        # Pause evo cycle so bundle isn't overridden
                        _evo_was_running = evo_cycle_running
                        if _evo_was_running and evo_cycle_task and not evo_cycle_task.done():
                            evo_cycle_running = False
                            evo_cycle_task.cancel()
                            await asyncio.sleep(0.3)
                        try:
                            anim_pkt = await animation_packet(bid, key, iv)
                            if anim_pkt and online_writer:
                                online_writer.write(anim_pkt)
                                await online_writer.drain()
                            await asyncio.sleep(2)
                            b_pkt = await Look_Changer(bid, key, iv, look_type=look_no, region=region)
                            if b_pkt and online_writer:
                                online_writer.write(b_pkt)
                                await online_writer.drain()
                            await safe_send_message(
                                XX,
                                f"[B][C][00FF00]✅ বান্ডেল {parts[1]} ({look_no}) সেট হয়েছে!\n"
                                f"[B][C][FFFF00]/evos দিলে সাইকেল আবার শুরু হবে",
                                uid, chat_id, key, iv
                            )
                        except Exception as e:
                            print(f"Bundle error: {e}")
                            # Restore evo if bundle failed
                            if _evo_was_running:
                                evo_cycle_running = True
                                evo_cycle_task = asyncio.create_task(
                                    evo_gun_cycle([str(uid)], EVO_IDS, key, iv, region)
                                )

                # ═══════════════════════════════════════════════
                # /sticker
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/sticker'):
                    try:
                        pkt = await send_sticker_packet(uid, chat_id, key, iv)
                        if pkt and whisper_writer:
                            whisper_writer.write(pkt)
                            await whisper_writer.drain()
                    except Exception as e:
                        print(f"Sticker error: {e}")

                # ═══════════════════════════════════════════════
                # /love <name>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/love '):
                    try:
                        name = inPuTMsG.strip()[6:].strip()
                        msgs = [
    f"[B][C][FF4500]❤️ {name} তু🥰মি আ💖মার জী😍বনের সব💗চেয়ে সু😘ন্দর অ🥹নুভূতি!\n[DC143C]তো💞মাকে ভা😍লোবা🥺সি, [BA55D3]ভা💕লোবা💘সবো চি🥰রকাল! ❤️",
    f"[B][C][DB7093]💕 {name} তো🥹মাকে ছা😍ড়া আ💗মার পৃ🥰থিবীটা অ😘সম্পূর্ণ!\n[ADFF2F]তু💞মিই আ😍মার সু💖খ, [40E0D0]তু💗মিই আ💘মার ভা🥰লো থাকার কা💖রণ! 💕",
    f"[B][C][E9967A]💖 {name} তো🥰মার হা😍সিতে আ💗মার হা😘জারো সু🥹খ লু💖কিয়ে আছে!\n[DDA0DD]তো💞মার মু🥰খে হা😍সি দে😘খেই [7B68EE]আ💗মার দিন সু🥰ন্দর হয়! 💖",
    f"[B][C][C71585]🥰 {name} তু💖মি আ😍মার হৃ💗দয়ের সে🥹ই বি💞শেষ মা😘নুষ!\n[FF6347]যা🥰কে আ💖মি প্র💗তিটা মু😍হূর্তে [9370DB]অ💞নুভব ক💘রি! 🥰",
    f"[B][C][CD5C5C]💘 {name} আ💗মার প্র🥰তিটা স্ব💖প্নের মা😍ঝে তু💞মি!\n[B0C4DE]আ💖মার প্র🥹তিটা চা😘ওয়া [EE82EE]শু💗ধু তো🥰মাকে ঘি💞রে! 💘",
    f"[B][C][8A2BE2]🌹 {name} তো💖মাকে পে🥰য়ে আ💗মার জী😍বনটা পূ💞র্ণ হ💖য়েছে!\n[F08080]তো💘মার ভা💗লোবাসায় আ🥰মি প্র💞তিদিন ন💖তুন ক💗রে বা😍ঁচি! 🌹",
    f"[B][C][FF1493]💗 {name} তু🥰মি আ💖মার হৃ😍দয়ের সব💞চেয়ে প্র💗য় অধ্যা🥹য়!\n[7FFFD4]তো💖মাকে নি🥰য়েই লি💗খতে চা😍ই আ💞মার জী💖বনের গ💗ল্প! 💗",
    f"[B][C][D2691E]😘 {name} তো💗মার এ🥰কটু ভা💖লোবাসাই আ💞মার অ😍নেক সু💗খ!\n[87CEEB]তো💖মার পা🥰শে থা💗কাটাই আ😍মার সব💞চেয়ে বড় চা💖ওয়া! 😘",
    f"[B][C][B22222]💞 {name} হা💖জার মা🥰নুষের ভি😍ড়েও আ💗মার চো😘খ তো💞মাকেই খুঁ💖জবে!\n[9ACD32]কা🥰রণ আ💖মার হৃ💗দয় শু💞ধু তো😍মাকেই চে💖নে! 💞",
    f"[B][C][6B8E23]🫶 {name} তু💖মি আ🥰মার ম💗নের শা😍ন্তি, হৃ💞দয়ের প্রশা💖ন্তি!\n[FF69B4]তো🥰মার সা💗থেই প্র💖তিটা মু😍হূর্ত সু💞ন্দর! 🫶",
    f"[B][C][A0522D]❤️ {name} তো💖মাকে ভা🥰লোবাসার কো💗নো নি😍র্দিষ্ট কা💞রণ নেই!\n[6495ED]তো🥰মার সব💖কিছুই আ💗মার কা😘ছে ভী💞ষণ প্রি💖য়! ❤️",
    f"[B][C][483D8B]💓 {name} তু💗মি পা🥰শে থা💖কলে সব💞কিছু স😍হজ ম💗নে হয়!\n[F4A460]তো💖মার হা🥰তটা ধ💗রে সা💞রাজীবন চা😍লতে চা💖ই! 💓",
    f"[B][C][2E8B57]🌸 {name} আ💖মার স🥰কাল শু💗রু হয় তো💞মার ভা😍বনায়!\n[C71585]আ💖র রাত শে🥰ষ হয় তো💗মার ক💞থা ম😍নে ক💖রে! 🌸",
    f"[B][C][8B008B]💝 {name} তো💖মার জ💗ন্য আ💞মার ভা🥰লোবাসা ক💖খনো ক💗মবে না!\n[BDB76B]দি😍নের পর দি💞ন আ💖রও গ💗ভীর হ🥰বে এই অ💞নুভূতি! 💝",
    f"[B][C][4682B4]😍 {name} তু💖মি আ🥰মার চো💗খের প্রশা💞ন্তি!\n[E6A8D7]তো💖মাকে দে🥰খলেই ম💗নটা ভা😍লো হয়ে যায়! 😍",
    f"[B][C][D02090]💋 {name} তো💖মার না🥰মটা আ💗মার ভী😍ষণ প্রি💞য়!\n[8FBC8F]না💖মটা শু🥰নলেই হৃ💗দয়ে ভা💞লোবাসা জে😍গে ওঠে! 💋",
    f"[B][C][556B2F]🌷 {name} তু💖মি আ🥰মার জী💗বনের এ💞ক মা😍য়াবী গ💖ল্প!\n[E9967A]যে গ🥰ল্পের শে💗ষটা তো💞মাকে নি💖য়েই ক💗রতে চা😍ই! 🌷",
    f"[B][C][B03060]💕 {name} তো💖মার সা🥰থে কা💗টানো স😍ময়গুলো আ💞মার কা💖ছে অ💗মূল্য!\n[87CEFA]প্র💖তিটা স্মৃ🥰তি আ💗মি হৃ💞দয়ে য💖ত্ন ক💗রে রা😍খি! 💕",
    f"[B][C][4169E1]💑 {name} তু💖মি শু🥰ধু আ💗মার ভা😍লোবাসা নও!\n[DB7093]তু💞মি আ💖মার সব💗চেয়ে আ🥰পন এ😍কজন মা💖নুষ! 💑",
    f"[B][C][C71585]❤️‍🔥 {name} আ💖মার হৃ🥰দয় জু💗ড়ে শু💞ধুই তো💖মার না😍ম!\n[6495ED]আ💗মার ভা🥰লোবাসা আ💖জ, কা💗ল, আ💞র সা😍রাজীবন তো💖মার! ❤️‍🔥"
]
                        for m in msgs:
                            P = await SEndMsG(XX, m, uid, chat_id, key, iv)
                            await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                            await asyncio.sleep(1.5)
                    except Exception as e:
                        print(f"Love error: {e}")

                # ═══════════════════════════════════════════════
                # /gali <name>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/gali '):
                    try:
                        name = inPuTMsG.strip()[6:].strip()
                        blocked = ["TANBIR YT", "Red TANBIR YT", "fc TANBIR YT", "লাকি", "লাক্কি"]
                        if name.lower() in blocked:
                            await safe_send_message(
                                XX,
                                "[B][C][FF0000]⚠️ বট মালিককে টার্গেট করা যাবে না!",
                                uid, chat_id, key, iv
                            )
                            continue
                        msgs = [
    f"[B][C][FF0000]{name} বা😅ল ছি😅লিস রে, এখন তো😅কে দে😅খলে ম😅নে হয় বি😅শ্বের বো😅ঝা! 🤣",
    f"[B][C][FF0000]{name} তো😅র মা😅থায় বু😅দ্ধি নে😅ই, খা😅লি মা😅থায় বা😅তাস ভ😅র্তি! 🤡",
    f"[B][C][FF0000]{name} তু😅ই এমন এ😅কটা পি😅স, তো😅কে দে😅খলে ম😅শাও ল😅জ্জা পা😅য়! 😂",
    f"[B][C][FF0000]{name} তো😅র চে😅হারা দে😅খে ম😅নে হয় আ😅য়নাও তো😅কে দে😅খে ভে😅ঙে গে😅ছে! 🤣",
    f"[B][C][FF0000]{name} তো😅র মা😅থায় কি😅ছু নে😅ই, তু😅ই এ😅কটা চ😅লন্ত ফা😅কা মা😅থা! 🤯",
    f"[B][C][FF0000]{name} তো😅র লু😅ক দে😅খে ম😅নে হয় আ😅য়না তো😅কে ব্ল😅ক ক😅রে দি😅য়েছে! 😭",
    f"[B][C][FF0000]{name} তো😅র অ্যা😅টিটিউড আ😅র তো😅র লু😅ক, দু😅টোই ক😅পি পে😅স্ট মা😅র্কা! 🤣",
    f"[B][C][FF0000]{name} তু😅ই এ😅মন এ😅কটা ন😅মুনা, তো😅কে দে😅খে বো😅কারাও হা😅সে! 😂",
    f"[B][C][FF0000]{name} তো😅র মা😅থায় সি😅গন্যাল নে😅ই, তু😅ই এ😅কটা অফ😅লাইন সা😅ভার! 📵",
    f"[B][C][FF0000]{name} তো😅র ক😅থা শু😅নলে ম😅নে হয় বো😅কারও রি😅চার্জ নে😅ই! 🔋",
    f"[B][C][FF0000]{name} তো😅র চে😅হারা দে😅খে ক্যা😅মেরা অ😅টো ফো😅কাস হা😅রিয়ে ফে😅লে! 📸",
    f"[B][C][FF0000]{name} তু😅ই এ😅মন এ😅কটা পা😅গল, তো😅র সা😅থে পা😅গলামিও হা😅র মা😅নে! 🤣",
    f"[B][C][FF0000]{name} তো😅র ব্রে😅নটা কি😅 কা😅লেক্ট ক😅রে রে, এ😅ত ফা😅কা আও😅য়াজ কে😅ন! 🧠",
    f"[B][C][FF0000]{name} তো😅র জ😅ন্মের স😅ময় বু😅দ্ধিটা কি😅 ছু😅টিতে গি😅য়েছিল? 😂",
    f"[B][C][FF0000]{name} তো😅র সা😅থে ত😅র্ক ক😅রা মা😅নে নি😅জের স😅ময় ন😅ষ্ট ক😅রা! 🤦",
    f"[B][C][FF0000]{name} তু😅ই এ😅মন এ😅কটা লে😅জেন্ড, তো😅র ম😅তো বো😅কারা শ😅তেও নে😅ই! 🤡",
    f"[B][C][FF0000]{name} তো😅র ডা😅য়লগ শু😅নে ম😅নে হয় বো😅কারা তো😅কে স্ক্রি😅প্ট দি😅য়েছে! 🎭",
    f"[B][C][FF0000]{name} তো😅র পা😅গলামি দে😅খে শ😅য়তানও নি😅জের চাক😅রি ছেড়ে দি😅বে! 😈",
    f"[B][C][FF0000]{name} তু😅ই এ😅মন এ😅কটা পি😅স, তো😅কে ব্ল😅ক ক😅রলেও ম😅নে শা😅ন্তি, আন😅ব্লক ক😅রলেও জ্বা😅লা! 🤣",
    f"[B][C][FF0000]{name} তো😅র মা😅থায় এ😅ত ফা😅কা যে, ই😅কো দি😅লে নি😅জের আও😅য়াজও ফি😅রে পা😅য়! 😂"
]
                        for m in msgs:
                            P = await SEndMsG(XX, m, uid, chat_id, key, iv)
                            await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                            await asyncio.sleep(1.5)
                    except Exception as e:
                        print(f"Gali error: {e}")

                # ═══════════════════════════════════════════════
                # /rt <name> (roast)
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/rt '):
                    try:
                        name = inPuTMsG.strip()[4:].strip()
                        msgs = [
    f"[B][C][FF0000]😆 {name} তুই গে😜ম খেলতে পা😅রিস না!\nতো🤣র দ্বারা কি😎ছুই হবে না! 🤡",
    f"[B][C][FF0000]🎮 {name} তুই এ😆ম মারতে জা😅নিস না!\nতো😜কে দিয়ে প্রো হও😎য়া সম্ভব না! 😂",
    f"[B][C][FF0000]🤣 {name} তুই ল😆বিতে টি😅কতে পা😜রিস না!\nতো😎র দ্বারা Booyah নেও😆য়া সম্ভব না! 💀",
    f"[B][C][FF0000]🔥 {name} তুই গে😜মের কিছুই বু😅ঝিস না!\nতো😆র দ্বারা প্রো হও😎য়া সম্ভব না! 🤖",
    f"[B][C][FF0000]😂 {name} তুই গু😆লি চালাতে জা😅নিস না!\nতো😜র এ😎মে কোনো শ😆ত্রু মরে না! 🎯",
    f"[B][C][FF0000]💀 {name} তুই ট্রে😆নিংয়ে প্রো, ল😅বিতে জিরো!\nতো😜র গে😎মপ্লে দে😆খে সবাই হ😅য় হিরো! 🤣",
    f"[B][C][FF0000]😜 {name} তুই গে😆মে ঢু😅কলেই নু😎ব!\nতো😆র গে😅মপ্লে দে😜খে শ😎ত্রুর মুখে হা🤣সি! 🤡",
    f"[B][C][FF0000]🎯 {name} তুই হে😆ডশট দিতে পা😅রিস না!\nতো😜র গু😎লি শ😆ত্রুর গা😅য় লাগে না! 😂",
    f"[B][C][FF0000]🤣 {name} তুই প্রো হও😆য়ার স্ব😅প্ন দে😜খিস!\nকিন্তু তো😎র গে😆মপ্লে দে😅খে নু🤣বও হা😆সে! 💀",
    f"[B][C][FF0000]🔥 {name} তুই ল😆বিতে নাম😅লেই ভ😜য় পা😎স!\nতো😆র গে😅মপ্লে দে😜খে শ😎ত্রুরা হা🤣সে! 😂",
    f"[B][C][FF0000]😆 {name} তুই কি😜ল করতে পা😅রিস না!\nতো😎র স্কি😆ল দিয়ে কি😅ছুই হবে না! 🤡",
    f"[B][C][FF0000]🎮 {name} তুই গে😆মের নু😅ব কিং!\nতো😜র হা😎তে হারাই শ😆ত্রুর টিম! 😂",
    f"[B][C][FF0000]🤣 {name} তুই গু😆লি করিস মি😅স!\nতো😜র গে😎মপ্লে দে😆খে শ😅ত্রুর হাসি ফি🤣স! 💀",
    f"[B][C][FF0000]😜 {name} তুই ল😆বিতে গি😅য়ে পা😎লাস!\nতো😆র দ্বারা কি😅ল নয়, শ😜ুধুই হা🤣সাস! 😂",
    f"[B][C][FF0000]🔥 {name} তুই গে😆মে নু😅বের স😜র্দার!\nতো😎র হা😆তে হারাই ট😅িম বার😜বার! 🤡",
    f"[B][C][FF0000]😂 {name} তুই প্রো হও😆য়ার যোগ্য না!\nতো😜র গে😎মপ্লে দিয়ে র😆‍্যাঙ্ক উঠবে না! 💀",
    f"[B][C][FF0000]🎯 {name} তুই এ😆মিংয়ে এক😅দম ক😜াঁচা!\nতো😎র গু😆লি লাগে শ😅ুধু গা😜ছে! 🤣",
    f"[B][C][FF0000]💥 {name} তুই গে😆মে শুধু বো😅ঝা!\nতো😜র জন্য ট😎িমের হার😆তে হয় যে! 🤡",
    f"[B][C][FF0000]😆 {name} তুই গে😜ম খেলিস শ😅খের বসে!\nতো😎র গে😆মপ্লে দে😅খে নু🤣বও কাঁ😆দে! 😂",
    f"[B][C][FF0000]🔥 {name} তুই গে😆মে নু😅ব, এ😜টাই সত্যি!\nতো😎র দ্বারা প্রো হও😆য়া শুধুই স্ব😅প্ন! 💀"
]
                        for m in msgs:
                            P = await SEndMsG(XX, m, uid, chat_id, key, iv)
                            await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                            await asyncio.sleep(1.5)
                    except Exception as e:
                        print(f"RT error: {e}")

                # ═══════════════════════════════════════════════
                # /praisa <name>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/praisa '):
                    try:
                        name = inPuTMsG.strip()[8:].strip()
                        msgs = [
    f"[B][C][FFD700]🌟 {name} তু💖মি এ✨কজন অ💎সাধারণ মা🥰নুষ!\n[FF7F50]তো😎মার ম💚তো অ💫নেক সু🥹ন্দর! 🌟",
    f"[B][C][00CED1]🔥 {name} তো💪মার প💖রিশ্রম এ✨কদিন রং🎨 আনবেই!\n[9370DB]হা🥰র না মে😎নে এ💫গিয়ে চ💎লো! 🔥",
    f"[B][C][FF69B4]💎 {name} তু✨মি ইউ💖নিক, তো🥰মার ম💫তো এ✨কদম আ💪লাদা!\n[00FA9A]নি💎জের ম💖তো ক💫খনো হা🥰রিও না! 💎",
    f"[B][C][FF6347]🚀 {name} তো💖মার স্ব💫প্ন এ✨কদিন স🥰ত্যি হবেই!\n[00BFFF]শু💪ধু হা🔥র না মে💎নে চ💖লো! 🚀",
    f"[B][C][BA55D3]🌈 {name} তু💖মার ম💫তো এ✨কটা শ💎ক্তি!\n[32CD32]নি💪জের ওপর ভ💖রসা রা🥰খো! 🌈",
    f"[B][C][FF8C00]🏆 {name} তো💖মার জী💫বনের হা🥰রগুলোই এ✨কদিন জি💎তের গ💪ল্প হবে!\n[00CED1]চে💖ষ্টা চা🥰লিয়ে যা💫ও! 🏆",
    f"[B][C][1E90FF]✨ {name} তু💖মি য💫তোটা ভা🥰লো, তো💎মার ম💖তো ত💫তোটা সুন্দর!\n[FF1493]নি💪জের আলোয় জ্ব💖লে ওঠো! ✨",
    f"[B][C][FF4500]💪 {name} তো💖মার সাহস তো🥰মার সবচে💫য়ে বড় শ💎ক্তি!\n[00FF7F]এ✨গিয়ে চ💪লো, থে💖মে যেও না! 🔥",
    f"[B][C][9370DB]🌟 {name} তু💖মার প্র💫তিভা এ✨কদিন স🥰বার নজ💎র কাড়বেই!\n[FFD700]শু💪ধু নি💖জের ওপর ভ💫রসা রা🥰খো! 🌟",
    f"[B][C][00FF7F]💖 {name} তো💫মার হা🥰সি তো💎মার সবচে💖য়ে সুন্দর গ💫য়না!\n[FF69B4]সব✨সময় হা🥰সি খু💖শি থে💫কো! 💖",
    f"[B][C][FF1493]🌸 {name} তু💖মি আ✨জ যা🥰, তা💎ই যথে💫ষ্ট অ💖সাধারণ নও!\n[00CED1]নি💪জেকে ভা💖লোবাসতে শি🥰খো! 🌸",
    f"[B][C][FFD700]💫 {name} তো💖মার ছোট্ট চে🥰ষ্টাও এ✨কদিন বড় সা💎ফল্য আনবে!\n[FF6347]শু💪ধু হা💖র না মে🥰নে চ💫লো! ✨",
    f"[B][C][00BFFF]🎯 {name} তো💖মার ল💫ক্ষ্য এ✨কদিন তো🥰মার কা💎ছে ধ💖রা দে💫বেই!\n[FF8C00]নি💪জের স্ব💖প্নকে আঁ🥰কড়ে রা💫খো! 🎯",
    f"[B][C][FF69B4]🌺 {name} তু💖মি এ✨কটা সুন্দর ম💎নের মা🥰নুষ!\n[9370DB]তো💫মার ম💖তো সবসময় অ💖মূল্যবান! 🌺",
    f"[B][C][32CD32]🔥 {name} তো💖মার ই💫চ্ছাশ💪ক্তি তো💎মাকে অ✨প্রতিরোধ্য ক💖রে তো🥰লে!\n[FF4500]হা💪র মে💖নে নি💫জের পথে চ💎লো! 🔥",
    f"[B][C][BA55D3]💖 {name} তু💫মি এ✨কদিন তো💎মার স্ব🥰প্নের কা💖ছে পৌঁছে যাবে!\n[00FA9A]শু💪ধু চে💖ষ্টা চা🥰লিয়ে যা💫ও! 💖",
    f"[B][C][FF8C00]🌟 {name} তো💖মার ম💫তো এ✨কটা উ💎জ্জ্বল ভ🥰বিষ্যৎ!\n[1E90FF]নি💪জের আলোয় প💖থ চি✨নিয়ে নাও! 🌟",
    f"[B][C][FF6347]💎 {name} তু💖মার ধৈ💫র্য এ✨কদিন তো🥰মার সা💎ফল্য আনবেই!\n[9370DB]শু💪ধু অ💖পেক্ষা আর চে🥰ষ্টা করো! 💎",
    f"[B][C][00CED1]🚀 {name} তো💖মার ম💫ধ্যে অ✨নেক স🥰ম্ভাবনা লু💎কিয়ে আছে!\n[FFD700]নি💪জেকে বি💖শ্বাস করো, এ🥰গিয়ে চ💫লো! 🚀",
    f"[B][C][FF1493]❤️ {name} তু💖মি তো💫মার ম💎তোই অ✨নন্য!\n[00FF7F]নি💪জের মতো থে💖কো, এ✨টাই তো🥰মার সৌ💫ন্দর্য! ❤️"
]
                        for m in msgs:
                            P = await SEndMsG(XX, m, uid, chat_id, key, iv)
                            await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                            await asyncio.sleep(0.8)
                    except Exception as e:
                        print(f"Praisa error: {e}")

                # ═══════════════════════════════════════════════
                # /later <name>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/later '):
                    try:
                        name = inPuTMsG.strip()[7:].strip()
                        msgs = [
    f"[B][C][FF0000]💌 প্রিয় {name} 💌\n\nতোমার মায়ায় মনটা হারায়,\nতোমার হাসিতে পৃথিবী সাজায়। 💖",
    f"[B][C][FF0000]🌹 প্রিয় {name} 🌹\n\nতুমি আমার হৃদয়ের গান,\nতুমিই আমার ভালোবাসার প্রাণ। ❤️",
    f"[B][C][FF0000]💞 প্রিয় {name} 💞\n\nতোমার একটু মিষ্টি হাসি,\nআমার মন করে ভালোবাসাবাসি। 🥰",
    f"[B][C][FF0000]🦋 প্রিয় {name} 🦋\n\nতোমার ছোঁয়ায় মন রঙিন,\nতুমি আমার স্বপ্নের রাণী। 💕",
    f"[B][C][FF0000]🌙 প্রিয় {name} 🌙\n\nরাতের চাঁদ তোমার কথা বলে,\nমনটা তোমায় খুঁজে বেড়ায়। 💗",
    f"[B][C][FF0000]💘 প্রিয় {name} 💘\n\nতোমার চোখে মায়া আছে,\nআমার হৃদয় তোমার কাছে। 😍",
    f"[B][C][FF0000]🌸 প্রিয় {name} 🌸\n\nতুমি আমার ফুলের সুবাস,\nতুমিই আমার মনের আকাশ। 💝",
    f"[B][C][FF0000]💓 প্রিয় {name} 💓\n\nতোমার নামেই হৃদয় কাঁপে,\nতোমার স্মৃতি মন জুড়ে থাকে। 🥹",
    f"[B][C][FF0000]💕 প্রিয় {name} 💕\n\nতুমি আমার মিষ্টি সকাল,\nতোমায় নিয়ে স্বপ্ন হাজার। 🌷",
    f"[B][C][FF0000]🥀 প্রিয় {name} 🥀\n\nতোমার অভাবে মনটা একা,\nতোমায় ছাড়া সবই ফাঁকা। 💔",
    f"[B][C][FF0000]💝 প্রিয় {name} 💝\n\nতুমি আমার মনের ঠিকানা,\nতোমায় ছাড়া কিছু চাই না। ❤️",
    f"[B][C][FF0000]✨ প্রিয় {name} ✨\n\nতুমি আমার আকাশের তারা,\nতোমায় ছাড়া লাগে না ভালো। 💫",
    f"[B][C][FF0000]🐦 প্রিয় {name} 🐦\n\nমনটা শুধু তোমায় চায়,\nতোমার কাছেই শান্তি পায়। 💗",
    f"[B][C][FF0000]💗 প্রিয় {name} 💗\n\nতোমার হাসি আমার সুখ,\nতোমায় ভালোবাসি অনেক। 🥰",
    f"[B][C][FF0000]🌺 প্রিয় {name} 🌺\n\nতুমি আমার মনের রানী,\nতোমায় নিয়েই গল্প বুনি। 💞",
    f"[B][C][FF0000]😘 প্রিয় {name} 😘\n\nতোমার কথায় মন ভরে,\nভালোবাসা যায় না ধরে। 💌",
    f"[B][C][FF0000]🫶 প্রিয় {name} 🫶\n\nতুমি আমার হৃদয়জুড়ে,\nথাকো আমার স্বপ্ন ঘিরে। 💖",
    f"[B][C][FF0000]🌷 প্রিয় {name} 🌷\n\nতোমার মায়ায় পড়েছি,\nতোমায় নিজের করে চেয়েছি। ❤️",
    f"[B][C][FF0000]💟 প্রিয় {name} 💟\n\nতুমি আমার মনের আলো,\nতোমায় লাগে ভীষণ ভালো। 🥹",
    f"[B][C][FF0000]💑 প্রিয় {name} 💑\n\nতোমায় নিয়ে স্বপ্ন আঁকি,\nতোমার মাঝেই সুখ খুঁজি। 💕"
]
                        for msg in msgs:
                            P = await SEndMsG(XX, msg, uid, chat_id, key, iv)
                            await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                            await asyncio.sleep(1.5)
                    except Exception as e:
                        print(f"Later error: {e}")

                # ═══════════════════════════════════════════════
                # /sadlater <name>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/sadlater '):
                    try:
                        name = inPuTMsG.strip()[10:].strip()
                        msg = (
                            f"[B][C][FFFFFF]💔 {name} 💔\n\n"
                            f"ভাঙা মনের কথা শোনো,\n"
                            f"প্রতি রাতে তোমার কথা মনে পড়ে।\n\n"
                            f"💔 একা 💔"
                        )
                        P = await SEndMsG(XX, msg, uid, chat_id, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                    except Exception as e:
                        print(f"Sad error: {e}")

                # ═══════════════════════════════════════════════
                # /joke
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/joke':
                    jokes = [
    "এ🤣🥰ক লো😂😍ক ডা💭💖ক্তা কা😜💕ছে গে🤣😎ল।\nলো😂🥰ক: ডা🤣💖ক্তা সা😍💕হে😜🥹ব, আ😂❤️মার স🥰💞বকি🤣😘ছু ভু😂😍লে যা🥹💖ওয়ার রো🤣💕গ হ😂🥰য়েছে।\nডা🤣💖ক্তা: ক😂🥰বে থে😍💕কে হ🤣🥹য়েছে?🤔😜\nলো😂🥰ক: কী🤣💖 কবে😂😍 থেকে🤣🥹 হয়েছে?😵😂\nডা🤣💖ক্তা: এই😂🥰 যে🤣😍 ভুলে😂💕 যাওয়ার🤣💖 রোগ!😆🥹\nলো😂🥰ক: ওহ!🤣💖 আমি😂😍 তো🤣💕 ভুলেই😂🥹 গিয়েছিলাম🤣💖 কেন😂🥰 এসেছি!😜🤣",
    "এ🤣🥰ক ছা😂😍ত্র পরী🤣💖ক্ষায় কিছুই😂🥹 লিখতে পারছে🤣💕 না।\nশি😂🥰ক্ষক: কেন🤣💖 কিছু😂😍 লিখছ না?🤔🥹\nছা🤣🥰ত্র: স্যা😂💖র, প্রশ্নগুলো🤣😍 খুব😂💕 কঠিন।😵🥹\nশি😂🥰ক্ষক: তাহলে🤣💖 সহজটা😂😍 লেখো।✍️🥹\nছা🤣🥰ত্র: স্যা😂💖র, সহজ প্রশ্নটা🤣💕 তো আপনি😂😍 করেননি!😜🤣",
    "এ🤣🥰ক বন😂😍্ধু আরেক🤣💕 বন😂🥹্ধুকে বলল।😜\nআমি🤣💖 কাল😂🥰 থেকে ডায়েট🤣💕 শুরু করব।😎🥹\nবন😂🥰্ধু: কাল🤣💖 কেন?🤔🥹\nসে🤣🥰: আজকে😂💕 ফ্রিজে🤣💖 যত খাবার😂😍 আছে শেষ🤣💕 করতে হবে।😋🥹\nবন😂🥰্ধু: তাহলে🤣💖 তোর ডায়েট😂😍 কখনোই🤣💕 শুরু হবে না!😆🥹",
    "এ🤣🥰ক লো😂😍ক দোকানে🤣💕 গিয়ে বলল।😎🥹\nলো😂🥰ক: ভাই🤣💖, এমন😂😍 একটা ঘড়ি🤣💕 দেখান যেটা😂🥹 পানিতে নষ্ট🤣💖 হবে না।😜🥰\nদোকানদার😂😍 একটা ঘড়ি🤣💕 দেখালেন।😎🥹\nলো😂🥰ক: এটা🤣💖 কি সত্যি😂😍 পানিতে নষ্ট🤣💕 হবে না?🤔🥹\nদোকানদার😂🥰: না🤣💖, কারণ😂😍 এটা আমি🤣💕 কাউকে পানিতে😂🥹 ফেলতে দিই না!😆🤣",
    "শি😂🥰ক্ষক ক্লাসে🤣💖 জিজ্ঞেস করলেন।😎🥹\nশি😂🥰ক্ষক: বল🤣💕 তো, পৃথিবী😂💖 গোল কেন?🤔🥹\nছা🤣🥰ত্র: স্যা😂💖র, যদি পৃথিবী🤣💕 চৌকো হতো…😜🥹\nশি😂🥰ক্ষক: তাহলে🤣💖?🤔🥹\nছা🤣🥰ত্র: তাহলে😂😍 কোণায় বসে🤣💕 আমরা পড়াশোনা😂🥹 এড়িয়ে যেতাম!😆🤣",
    "এ🤣🥰ক লো😂😍ক বন🤣💕্ধুকে বলল।😎🥹\nলো😂🥰ক: আমি🤣💖 গতকাল জিমে😂😍 ভর্তি হয়েছি।💪🥹\nবন😂🥰্ধু: সত্যি🤣💖?😲🥹\nলো😂🥰ক: হ্যাঁ🤣💕, আজকে জিমের😂😍 সামনে দিয়ে হেঁটে🤣💖 এসেছি।😆🥹\nবন😂🥰্ধু: ভিতরে🤣💕 ঢুকলি না?🤔🥹\nলো😂🥰ক: না🤣💖, এত তাড়াহুড়ো😂😍 কেন!😜🤣",
    "এ🤣🥰ক ছা😂😍ত্র বাবাকে🤣💕 বলল।😎🥹\nছা🤣🥰ত্র: বাবা😂💖, পরীক্ষায়🤣💕 আমি পাশ করেছি।😜🥹\nবাবা😂🥰: কত নম্বর🤣💖 পেয়েছ?🤔🥹\nছা🤣🥰ত্র: শিক্ষক😂😍 দয়া করে🤣💕 পাশ করিয়েছেন।😆🥹\nবাবা😂🥰: তাহলে🤣💕 পড়াশোনা কর।📚🥹\nছা🤣🥰ত্র: বাবা😂💖, দয়া থাকলে🤣💕 পড়াশোনা লাগে?😜🤣",
    "এ🤣🥰ক লো😂😍ক রেস্টুরেন্টে🤣💕 গিয়ে বলল।😎🥹\nলো😂🥰ক: ভাই🤣💖, খাবার এত😂😍 দেরি হচ্ছে🤣💕 কেন?🤔🥹\nওয়েটার😂🥰: স্যার🤣💖, আমরা তাজা খাবার😂😍 বানাই।😎🥹\nলো😂🥰ক: তাজা🤣💖 মানে?🤔🥹\nওয়েটার😂🥰: মুরগিটা ধরতে🤣💕 একটু সময়😂😍 লাগে!😆🤣"
]
                    P = await SEndMsG(
                        XX,
                        f"[B][C][FFFFFF]😂 জোকস 😂\n\n{random.choice(jokes)}",
                        uid, chat_id, key, iv
                    )
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /dare
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/dare':
                    dares = [
    '🔥 এ🤣🥰ক মি😂😍নিট চোখ বন্ধ করে🤣💕 বসে থাকো!😜\nকেউ ডাকলে উত্তর দেবে না!😂🤣',
    '😂 পরের ১০ মি🤣🥰নিট শুধু হাসতে😂😍 থাকো!\nকেউ কিছু বললেও হাসি থামানো যাবে না!🤣😜',
    '🐔 মু🤣🥰রগির মতো আও😂😍য়াজ করো!\nতারপর ১০ সেকেন্ড মুরগির মতো হাঁটো!🐔🤣',
    '😎 নিজের নামটা🤣💕 উল্টো করে বলো!\nতারপর ৩ বার দ্রুত বলতে হবে!😂🥹',
    '🎤 একটা গান🤣🥰 গাও ৩০ সেকেন্ড!\nগান ভুল হলেও থামা যাবে না!😂🎶',
    '🤣 ১ মিনিট ধরে😂😍 নিজের সাথে কথা বলো!\nকী বলছ সেটা সবাইকে শুনিয়ে বলো!😜',
    '🤭 তোমার সবচেয়ে মজার🤣💕 মুখটা বানাও!\n১০ সেকেন্ড সেই মুখ ধরে রাখো!😂🥹',
    '😜 ২০ সেকেন্ড রোবটের মতো🤣🥰 কথা বলো!\nপ্রতিটি কথায় রোবটের আওয়াজ দিতে হবে!🤖😂',
    '🎭 একজন শিক্ষকের মতো🤣💕 অভিনয় করো!\nসবাইকে কাল্পনিক হোমওয়ার্ক দিয়ে দাও!😂📚',
    '🙈 নিজের সম্পর্কে🤣🥰 ৩টি মজার কথা বলো!\nএকটি কথা অবশ্যই হাসির হতে হবে!😂😜',
    '💃 ৩০ সেকেন্ড🤣💕 নাচ দেখাও!\nগান না থাকলেও নিজের মতো নাচতে হবে!😂🎶',
    '😆 তোমার প্রিয় বন্ধুর🤣🥰 মতো কথা বলো!\nপরের ১ মিনিট তার স্টাইলেই কথা বলতে হবে!😂🤭'
]
                    P = await SEndMsG(
                        XX,
                        f"[B][C][FFFFFF]🎲 ডেয়ার 🎲\n\n{random.choice(dares)}",
                        uid, chat_id, key, iv
                    )
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /truth
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/truth':
                    truths = [
    '💕 তু😂মি কা🥰কে সব💖চেয়ে বে😍শি ভা💞লোবা💗সো?',
    '🤫 তো😂মার সব🥹চেয়ে বে🤭শি সে💗ক্রেট কী?',
    '💔 তো😍মার ক্রা🥰শ কে?',
    '🎮 ফ্রি🔥 ফায়া😍রে তো😂মার প্রি💗য় প্লে🥰য়ার কে?',
    '🎯 তু🥹মি এক😂 ম্যাচে কম😍সে কম ক🥵তটা হে💥ডশট মা🔥রতে পা💪রো?',
    '😎 তো🔥মার স🥰বচেয়ে বে💥শি হে🎯ডশট ক🥹বে মা😂রার রে💗কর্ড কী?'
]
                    P = await SEndMsG(
                        XX,
                        f"[B][C][FFFFFF]🤔 ট্রুথ 🤔\n\n{random.choice(truths)}",
                        uid, chat_id, key, iv
                    )
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /wyr
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/wyr':
                    a, b = random.choice([
                        ("অদৃশ্য হওয়ার শক্তি", "উড়ার শক্তি"),
                        ("সুপারম্যান হওয়া", "ব্যাটম্যান হওয়া")
                    ])
                    P = await SEndMsG(
                        XX,
                        f"[B][C][FFFFFF]🤔 তুমি কোনটা বেছে নেবে?\n\nA) {a}\n\nB) {b}",
                        uid, chat_id, key, iv
                    )
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /quiz
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/quiz':
                    q, a = random.choice([
                        ("ভারতের রাজধানী?", "নয়াদিল্লি"),
                        ("১ কিলোমিটার = কত মিটার?", "১০০০")
                    ])
                    P = await SEndMsG(
                        XX,
                        f"[B][C][FFFFFF]🧠 কুইজ 🧠\n\n❓ {q}\n\n✅ উত্তর: {a}",
                        uid, chat_id, key, iv
                    )
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /roll
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/roll':
                    d1, d2 = random.randint(1, 6), random.randint(1, 6)
                    faces = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}
                    P = await SEndMsG(
                        XX,
                        f"[B][C][FFFFFF]🎲 ডাইস 🎲\n\n🎯 ডাইস 1: {faces[d1]} {d1}\n🎯 ডাইস 2: {faces[d2]} {d2}\n\n📊 মোট: {d1 + d2}/12",
                        uid, chat_id, key, iv
                    )
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /zodiac  /rashi
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() in ('/zodiac', '/rashi'):
                    signs = {
                        "মেষ ♈": ("লাল", "৯", "মঙ্গলবার"),
                        "বৃষ ♉": ("সবুজ", "৬", "শুক্রবার")
                    }
                    s, d = random.choice(list(signs.items()))
                    P = await SEndMsG(
                        XX,
                        f"[B][C][FFFFFF]🌟 রাশিফল 🌟\n\n🔮 রাশি: {s}\n🎨 রং: {d[0]}\n🔢 নম্বর: {d[1]}\n📅 দিন: {d[2]}\n\n📜 {random.choice(['আজ তোমার দিন দুর্দান্ত হবে!', 'ভালোবাসায় আজ ভালো খবর আসতে পারে!'])}",
                        uid, chat_id, key, iv
                    )
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /weather  /abohawa
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() in ('/weather', '/abohawa'):
                    city = random.choice(["দিল্লি", "মুম্বাই", "কলকাতা", "চেন্নাই"])
                    P = await SEndMsG(
                        XX,
                        f"[B][C][FFFFFF]🌤️ আবহাওয়া 🌤️\n\n📍 শহর: {city}\n🌡️ তাপমাত্রা: {random.randint(20, 40)}°C\n☁️ আবহাওয়া: {random.choice(['☀️ রোদ', '🌤️ হালকা মেঘ', '🌧️ বৃষ্টি'])}",
                        uid, chat_id, key, iv
                    )
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /luck <name>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/luck '):
                    name = inPuTMsG.strip()[6:].strip().title()
                    P = await SEndMsG(
                        XX,
                       f"[B][C][FFFFFF]🔮 ভাগ্য 🔮\n\n👤 নাম: {name}\n\n{random.choice([f'🌟 {name} তুমি শীঘ্রই বড় সফলতা পাবে!', f'💰 {name} তোমার জীবনে অনেক টাকা আসবে!', f'🍀 {name} তোমার ভাগ্য খুব শীঘ্রই বদলে যাবে!', f'💖 {name} তোমার জীবনে নতুন ভালোবাসা আসবে!', f'👑 {name} একদিন অনেক বড় মানুষ হবে!', f'🎯 {name} তোমার লক্ষ্য খুব শীঘ্রই পূরণ হবে!', f'✨ {name} তোমার জীবনে নতুন সুখের সূচনা হবে!', f'😎 {name} তুমি সবার কাছে জনপ্রিয় হয়ে উঠবে!', f'🎁 {name} খুব শীঘ্রই দারুণ একটি উপহার পাবে!', f'🚀 {name} তোমার উন্নতি কেউ আটকাতে পারবে না!'])}",
                        uid, chat_id, key, iv
                    )
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /info <uid>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/info '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        await safe_send_message(
                            XX,
                            f"[B][C][FFFFFF]🔍 {parts[1]} এর তথ্য আনা হচ্ছে...",
                            uid, chat_id, key, iv
                        )
                        try:
                            ok, data = await get_player_info(parts[1])
                            if ok:
                                m1, m2, m3 = format_player_info(data)
                                for m in (m1, m2, m3):
                                    P = await SEndMsG(XX, m, uid, chat_id, key, iv)
                                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                                    await asyncio.sleep(0.5)
                            else:
                                await safe_send_message(
                                    XX, f"[B][C][FF0000]❌ {data}",
                                    uid, chat_id, key, iv
                                )
                        except Exception as e:
                            await safe_send_message(
                                XX, f"[B][C][FF0000]❌ ত্রুটি: {e}",
                                uid, chat_id, key, iv
                            )
                    else:
                        await safe_send_message(
                            XX, "[B][C][FF0000]ব্যবহার: /info <uid>",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /check <uid>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/check '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        try:
                            reply = await check_ban_auto(parts[1])
                        except Exception as e:
                            reply = f"[B][C][FF0000]❌ ত্রুটি: {e}"
                        P = await SEndMsG(XX, reply, uid, chat_id, key, iv)
                        if P:
                            await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                    else:
                        await safe_send_message(
                            XX, "[B][C][FF0000]ব্যবহার: /check <uid>",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /status <uid>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/status'):
                    parts = inPuTMsG.strip().split()
                    if len(parts) < 2 or not parts[1].isdigit():
                        await safe_send_message(
                            XX,
                            "[B][C][FF0000]❌ ব্যবহার: /status <player_uid>\nউদাহরণ: /status 123456789",
                            uid, chat_id, key, iv
                        )
                    else:
                        target_uid = parts[1]
                        debug_file_cache()
                        clear_cache_entry(target_uid)
                        await safe_send_message(
                            XX,
                            f"[B][C][FFFF00]🔍 {fix_num(target_uid)} এর স্ট্যাটাস চেক হচ্ছে...",
                            uid, chat_id, key, iv
                        )
                        try:
                            status_packet = await createpacketinfo(target_uid, key, iv)
                            if not status_packet:
                                await safe_send_message(
                                    XX,
                                    "[B][C][FF0000]❌ স্ট্যাটাস প্যাকেট তৈরি করতে ব্যর্থ!\n",
                                    uid, chat_id, key, iv
                                )
                            else:
                                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', status_packet)
                                response_received = False
                                for attempt in range(12):
                                    cache_data = load_from_cache(target_uid)
                                    if cache_data:
                                        response_received = True
                                        status_msg = (
                                            f"[B][C][FFFF00]📊 PLAYER STATUS\n"
                                            f"────────────────\n"
                                            f"👤 UID: {fix_num(target_uid)}\n"
                                            f"📊 Status: {cache_data['status']}\n"
                                        )
                                        if "IN ROOM" in cache_data['status'] and 'room_id' in cache_data:
                                            status_msg += f"🏠 Room ID: {fix_num(cache_data['room_id'])}\n"
                                        elif "INSQUAD" in cache_data['status'] and 'leader_id' in cache_data:
                                            status_msg += f"👑 Leader: {fix_num(cache_data['leader_id'])}\n"
                                        elif "OFFLINE" in cache_data['status']:
                                            status_msg += "🔴 প্লেয়ার অফলাইন\n"
                                        elif "INGAME" in cache_data['status']:
                                            status_msg += "🎮 প্লেয়ার ম্যাচে আছে\n"
                                        elif "SOLO" in cache_data['status']:
                                            status_msg += "👤 প্লেয়ার সোলো আছে\n"
                                        status_msg += "────────────────\n✅ রিয়েল-টাইম ডেটা\n"
                                        await safe_send_message(XX, status_msg, uid, chat_id, key, iv)
                                        break
                                    await asyncio.sleep(0.5)
                                if not response_received:
                                    error_msg = (
                                        f"[B][C][FF0000]❌ STATUS CHECK FAILED\n"
                                        f"👤 UID: {fix_num(target_uid)}\n"
                                        f"📛 সার্ভার থেকে কোনো উত্তর নেই\n"
                                    )
                                    await safe_send_message(XX, error_msg, uid, chat_id, key, iv)
                        except Exception as e:
                            await safe_send_message(
                                XX, f"[B][C][FF0000]❌ ত্রুটি: {str(e)[:50]}\n",
                                uid, chat_id, key, iv
                            )

                # ═══════════════════════════════════════════════
                # /ai <question>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/ai '):
                    question = inPuTMsG.strip()[4:].strip()
                    if question:
                        await safe_send_message(
                            XX, "[B][C][FFFFFF]🤖 AI ভাবছে...",
                            uid, chat_id, key, iv
                        )
                        try:
                            async with aiohttp.ClientSession() as session:
                                async with session.get(
                                    f"https://9x-ai.vercel.app/ask?key=SUMON9X&message={question}",
                                    timeout=aiohttp.ClientTimeout(total=15)
                                ) as r:
                                    if r.status == 200:
                                        answer = (await r.text()).strip()
                                        msg = f"[B][C][FFFFFF]🤖 AI উত্তর:\n\n[FFFFFF]{answer}"
                                    else:
                                        msg = f"[B][C][FF0000]❌ AI ত্রুটি: {r.status}"
                        except Exception as e:
                            msg = f"[B][C][FF0000]❌ ত্রুটি: {e}"
                        P = await SEndMsG(XX, msg, uid, chat_id, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /mth <expr>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/mth'):
                    parts = inPuTMsG.strip().split(maxsplit=1)
                    if len(parts) < 2:
                        await safe_send_message(
                            XX, "[B][C][FFFFFF]ব্যবহার: /mth 2+2",
                            uid, chat_id, key, iv
                        )
                    else:
                        expr = parts[1].strip().replace("×", "*").replace("÷", "/").replace("x", "*")
                        try:
                            import re as _re
                            if not _re.match(r'^[\d\s\+\-\*\/\.\(\)\%]+$', expr):
                                raise ValueError("Invalid")
                            result = eval(expr)
                            if isinstance(result, float) and result == int(result):
                                result = int(result)
                            P = await SEndMsG(
                                XX,
                                f"[B][C][FFFFFF]🧮 ক্যালকুলেটর\n\nএক্সপ্রেশন: {expr}\nফলাফল: {result}",
                                uid, chat_id, key, iv
                            )
                            await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                        except Exception:
                            await safe_send_message(
                                XX, "[B][C][FF0000]❌ ভুল এক্সপ্রেশন",
                                uid, chat_id, key, iv
                            )

                # ═══════════════════════════════════════════════
                # /add <uid>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith("/add ") and is_admin(uid):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        try:
                            ok, msg = await send_friend_request(parts[1], ToKen, region)
                            reply = f"[B][C]{get_random_color()} {msg}"
                        except Exception as e:
                            reply = f"[B][C][FF0000]ত্রুটি: {e}"
                    else:
                        reply = "[B][C][FF0000]ব্যবহার: /add <uid>"
                    P = await SEndMsG(XX, reply, uid, chat_id, key, iv)
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /remove <uid>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith("/remove ") and is_admin(uid):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        try:
                            ok, msg = await remove_friend(parts[1], ToKen, region)
                            reply = f"[B][C]{get_random_color()} {msg}"
                        except Exception as e:
                            reply = f"[B][C][FF0000]ত্রুটি: {e}"
                    else:
                        reply = "[B][C][FF0000]ব্যবহার: /remove <uid>"
                    P = await SEndMsG(XX, reply, uid, chat_id, key, iv)
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)

                # ═══════════════════════════════════════════════
                # /hi  /mimic_on  /mimic_off
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip() == '/hi':
                    await equip_hi_emote(uid, chat_id, XX, key, iv, region)
                elif inPuTMsG.strip() == '/mimic_on':
                    emote_hijack = True
                    await safe_send_message(
                        XX, "[B][C][FF0000]The Mimic Is Now On",
                        uid, chat_id, key, iv
                    )
                elif inPuTMsG.strip() == '/mimic_off':
                    emote_hijack = False
                    await safe_send_message(
                        XX, "[B][C][FF0000]The Mimic Is Now OFF",
                        uid, chat_id, key, iv
                    )

                # ═══════════════════════════════════════════════
                # /ice <uid|me>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/ice '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 2:
                        tgt = parts[1] if parts[1].lower() not in ('me', 'self') else str(uid)
                        if freeze_task and not freeze_task.done():
                            freeze_running = False
                            freeze_task.cancel()
                            await asyncio.sleep(0.3)
                        freeze_running = True
                        freeze_task = asyncio.create_task(
                            freeze_emote_spam(tgt, key, iv, region, XX, chat_id, uid)
                        )
                        await safe_send_message(
                            XX,
                            f"[B][C][FFFFFF]❄️ {tgt} এ ফ্রিজ শুরু",
                            uid, chat_id, key, iv
                        )

                # ═══════════════════════════════════════════════
                # /room <uid> <room_id>
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().startswith('/room '):
                    parts = inPuTMsG.strip().split()
                    if len(parts) >= 3:
                        tgt, rid = parts[1], parts[2]
                        try:
                            for i in range(3000):
                                spam_p = await Room_Spam(tgt, rid, "welcome to TANBIR YT TCP BOT", key, iv)
                                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', spam_p)
                                if (i + 1) % 50 == 0:
                                    print(f"রুম স্প্যাম অগ্রগতি: {i+1}/3000")
                                await asyncio.sleep(0.05)
                            await safe_send_message(
                                XX,
                                "[B][C][FFFFFF]✅ রুম স্প্যাম সম্পন্ন",
                                uid, chat_id, key, iv
                            )
                        except Exception as e:
                            print(f"Room spam error: {e}")

                # ═══════════════════════════════════════════════
                # Numeric emote
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().isdigit() or (
                    inPuTMsG.strip().count('*') == 1 and
                    all(p.isdigit() for p in inPuTMsG.strip().split('*'))
                ):
                    number_part = inPuTMsG.strip()
                    emote_id = None
                    times = 1
                    if '*' in number_part:
                        parts = number_part.split('*')
                        number = parts[0]
                        times = min(int(parts[1]), 100)
                    else:
                        number = number_part
                    if number in NUMBER_EMOTES:
                        emote_id = NUMBER_EMOTES[number]
                    elif number.isdigit() and 900_000_000 <= int(number) <= 999_999_999:
                        emote_id = int(number)
                    if emote_id:
                        try:
                            await safe_send_message(
                                XX,
                                "[B][C][FAFAFA]Fʜᴀᴀᴀᴀᴀᴀ!!",
                                uid, chat_id, key, iv
                            )
                            for _ in range(times):
                                H = await Emote_k(int(uid), int(emote_id), key, iv, region)
                                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
                                await asyncio.sleep(0.05)
                            print(f"✅ Number emote: {number} → {emote_id} x{times}")
                        except Exception as e:
                            print(f"Number emote error: {e}")

                # ═══════════════════════════════════════════════
                # Name emote
                # ═══════════════════════════════════════════════
                elif inPuTMsG.strip().lower() in NAME_TO_EMOTE_ID:
                    try:
                        emote_id = NAME_TO_EMOTE_ID[inPuTMsG.strip().lower()]
                        H = await Emote_k(int(uid), int(emote_id), key, iv, region)
                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
                        print(f"✅ Name emote: {inPuTMsG.strip()} → {emote_id}")
                    except Exception as e:
                        print(f"Name emote error: {e}")

                else:
                    if inPuTMsG.strip().startswith('/') and len(inPuTMsG.strip()) > 2:
                        pass

            if chat_ka_task:
                chat_ka_task.cancel()
            writer.close()
            await writer.wait_closed()
            whisper_writer = None
        except Exception as e:
            print(f"Chat error: {ip}:{port} - {e}")
            if chat_ka_task:
                chat_ka_task.cancel()
            whisper_writer = None
        await asyncio.sleep(reconnect_delay)


# ═══════════════════════════════════════════════════════════════
# 9bot_core.py — Legacy Squad/Chat Packets
# ═══════════════════════════════════════════════════════════════

async def OpEnSq(K, V, region):
    fields = {
        1: 1,
        2: {
            2: "\u0001", 3: 1, 4: 1, 5: "en",
            9: 1, 11: 1, 13: 1,
            14: {2: 5756, 6: 11, 8: "1.111.5", 9: 2, 10: 4}
        }
    }
    if region.lower() == "ind":
        packet = '0514'
    elif region.lower() == "bd":
        packet = "0519"
    else:
        packet = "0515"
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), packet, K, V)


async def cHSq(Nu, Uid, K, V, region):
    fields = {
        1: 17,
        2: {1: int(Uid), 2: 1, 3: int(Nu - 1), 4: 62, 5: "\u001a", 8: 5, 13: 329}
    }
    if region.lower() == "ind":
        packet = '0514'
    elif region.lower() == "bd":
        packet = "0519"
    else:
        packet = "0515"
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), packet, K, V)


async def SEnd_InV(Nu, Uid, K, V, region):
    fields = {1: 2, 2: {1: int(Uid), 2: region, 4: int(Nu)}}
    if region.lower() == "ind":
        packet = '0514'
    elif region.lower() == "bd":
        packet = "0519"
    else:
        packet = "0515"
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), packet, K, V)


async def GenJoinSquadsPacket(code, K, V):
    fields = {}
    fields[1] = 4
    fields[2] = {}
    fields[2][4] = bytes.fromhex("01090a0b121920")
    fields[2][5] = str(code)
    fields[2][6] = 6
    fields[2][8] = 1
    fields[2][9] = {}
    fields[2][9][2] = 800
    fields[2][9][6] = 11
    fields[2][9][8] = "1.111.1"
    fields[2][9][9] = 5
    fields[2][9][10] = 1
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', K, V)


async def xSEndMsg(Msg, Tp, Tp2, id, K, V):
    feilds = {
        1: id, 2: Tp2, 3: Tp, 4: Msg, 5: 1735129800, 7: 2,
        9: {
            1: "[FFFFFF]welcome to TANBIR YT TCP BOT", 2: int(await xBunnEr()), 3: 901048020, 4: 330,
            5: 1001000001, 8: "TANBIR YT TCP BOT - C4", 10: 1, 11: 1, 13: {1: 2},
            14: {
                1: 12484827014, 2: 8,
                3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"
            },
            12: 0
        },
        10: "en", 13: {3: 1}
    }
    Pk = (await CrEaTe_ProTo(feilds)).hex()
    Pk = "080112" + await EnC_Uid(len(Pk) // 2, Tp='Uid') + Pk
    return await GeneRaTePk(Pk, '1201', K, V)


async def xSEndMsgsQ(Msg, id, K, V, region="BD"):
    avatar = await xBunnEr()

    fields = {
        1: id,
        2: id,
        4: Msg,
        5: 1756580149,
        8: 904990072,
        9: {
            1: "[FFFFFF]welcome to TANBIR YT TCP BOT",
            2: avatar,
            3: 2,
            4: 329,
            5: 1001000001,
            6: 66,
            7: 66,
            8: "TANBIR YT TCP BOT - C4",
            9: 66,
            10: 66,
            11: 66,
            12: 66,
            13: {1: 68, 2: 67},
            14: {
                1: 1158053040,
                2: 8,
                3: b"\x10\x15\x08\x0A\x0B\x15\x0C\x0F\x11\x04\x07\x02\x03\x0D\x0E\x12\x01\x05\x06"
            }
        },
        10: "en",
        13: {66: 66, 66: 66},
        14: {
            11: {
                1: 3, 2: 7, 3: 170, 4: 999, 5: 1,
                6: region, 7: 2, 8: 2, 9: 2
            }
        }
    }

    Pk = (await CrEaTe_ProTo(fields)).hex()
    Pk = "080112" + await EnC_Uid(len(Pk) // 2, Tp='Uid') + Pk
    return await GeneRaTePk(Pk, '1201', K, V)


# ═══════════════════════════════════════════════════════════════
# END OF bot_core.py — TANBIR YT TCP BOT
# © 2025 TANBIR YT TCP BOT — All rights reserved
# ═══════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════
#   ★ MAIN (লগইন + চালু করার অংশ) ★
# ═══════════════════════════════════════════════════════════════

# Login credentials are stored separately in uid-pass-svr.json
CONFIG_FILE = os.environ.get("BOT_CREDENTIALS_FILE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "uid-pass-svr.json"))


def load_login_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as config_file:
            config = json.load(config_file)
    except FileNotFoundError:
        raise RuntimeError("uid-pass-svr.json file not found.")
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON in uid-pass-svr.json: {exc}")

    uid = str(config.get("uid", "")).strip()
    password = str(config.get("pass", "")).strip()
    region_value = str(config.get("region", "")).strip()

    if not uid or not password or not region_value:
        raise RuntimeError("uid-pass-svr.json must contain non-empty uid, pass and region fields.")

    return uid, password, region_value


def log(level, message):
    icons = {
        "INFO":  ("\033[1;36m", "ℹ"),
        "OK":    ("\033[1;32m", "✔"),
        "WAIT":  ("\033[1;33m", "⏳"),
        "WARN":  ("\033[1;33m", "⚠"),
        "ERROR": ("\033[1;31m", "✘"),
        "BOT":   ("\033[1;35m", "★"),
    }
    color, icon = icons.get(level, ("\033[1;37m", "•"))
    reset = "\033[0m"
    ts = time.strftime("%H:%M:%S")
    print(f"\033[1;90m[{ts}]{reset} {color}{icon} {level:<5}{reset} │ {message}")


def print_banner():
    """Display TANBIR YT TCP in large letters with brief information below."""
    os.system("clear")
    print()
    print(render("TANBIR YT", colors=["red", "white"], align="center"))
    print(render("TCP", colors=["yellow", "white"], align="center"))
    print()
    print(f"\033[1;35m{'═' * 60}\033[0m")
    print(f"\033[1;33m{'TCP BOT  •  PREMIUM'.center(60)}\033[0m")
    print(f"\033[1;35m{'═' * 60}\033[0m")
    print(f"\033[1;37m{'EVO  •  TEAM  •  MATCH  •  ONLINE'.center(60)}\033[0m")
    print(f"\033[1;35m{'═' * 60}\033[0m")
    print(f"\033[1;36m{'© TANBIR YT TCP PREMIUM'.center(60)}\033[0m")
    print(f"\033[1;35m{'═' * 60}\033[0m")
    print()


def print_box(title, lines, color="\033[1;35m"):
    width = 58
    reset = "\033[0m"
    print(f"\n{color}┌{'─' * width}┐{reset}")
    print(f"{color}│{reset} {title.center(width - 1)}{color}│{reset}")
    print(f"{color}├{'─' * width}┤{reset}")
    for line in lines:
        print(f"{color}│{reset} {line:<{width - 1}}{color}│{reset}")
    print(f"{color}└{'─' * width}┘{reset}")


def print_line(title, value, icon="➤"):
    print(f"  {icon} \033[1;36m{title:<14}\033[0m : \033[1;33m{value}\033[0m")


async def MaiiiinE():
    global bot_uid, ToKen, region, bot_clan_id

    print_banner()
    try:
        Uid, Pw, REGION_PREF = load_login_config()
    except RuntimeError as e:
        log("ERROR", str(e))
        return

    log("INFO", "Login process is starting...")
    log("INFO", f"Target region: {REGION_PREF}")

    try:
        result = await login_engine.do_login(Uid, Pw, REGION_PREF)
    except Exception as e:
        log("ERROR", f"Login error: {e}")
        return

    if not result:
        log("ERROR", "Login failed.")
        await asyncio.sleep(10)
        return

    bot_uid = result["bot_uid"]
    ToKen = result["token"]
    region = result["region"]

    key         = result["key"]
    iv          = result["iv"]
    timestamp   = result["timestamp"]
    online_ip   = result["online_ip"]
    online_port = result["online_port"]
    chat_ip     = result["chat_ip"]
    chat_port   = result["chat_port"]
    acc_name    = result["account_name"]
    clan_id     = result.get("clan_id")
    bot_clan_id = clan_id
    clan_data   = result.get("clan_data")

    os.system("clear")

    RESET  = "\033[0m"
    CYAN   = "\033[1;36m"
    GREEN  = "\033[1;32m"
    PURPLE = "\033[1;35m"

    # ── Display only your name in large letters ──
    print()
    print(render("TANBIR YT", colors=["red", "white"], align="center"))
    print(render("TCP", colors=["yellow", "white"], align="center"))
    print()
    print(f"{PURPLE}{'═' * 60}{RESET}")
    print(f"\033[1;33m{'BOT ONLINE'.center(60)}\033[0m")
    print(f"{PURPLE}{'═' * 60}{RESET}")
    print()

    print_box("ACCOUNT INFORMATION", [
        f"UID          : {result['bot_uid']}",
        f"NAME         : {acc_name}",
        f"REGION       : {result['region']}",
        f"CLAN ID      : {clan_id or 'None'}",
        f"CHAT SERVER  : {chat_ip}:{chat_port}",
        f"GAME SERVER  : {online_ip}:{online_port}",
    ], GREEN)

    print_box("BOT STATUS", [
        "LOGIN SUCCESSFUL",
        "AUTHENTICATION READY",
        "TCP CONNECTION INITIALIZING",
    ], PURPLE)

    log("INFO", "Generating authentication token...")

    ChatAutH = create_auth_token_chat(
        int(result["bot_uid"]), result["token"],
        int(timestamp), key, iv, result["region"]
    )
    OnlineAutH, _ = build_ob56_online_auth(
        int(result["bot_uid"]), result["token"],
        int(timestamp), key, iv, result["region"]
    )

    log("OK", "Authentication token ready.")
    log("WAIT", "Connecting to chat server...")

    ready_event = asyncio.Event()
    t1 = asyncio.create_task(
        TcPChaT(
            chat_ip, chat_port, ChatAutH, key, iv,
            ready_event, result["region"],
            clan_id=clan_id,
            clan_data=clan_data,
        )
    )

    await ready_event.wait()
    log("OK", "Chat server connected successfully.")
    await asyncio.sleep(1)

    log("WAIT", "Connecting to online server...")
    t2 = asyncio.create_task(
        TcPOnLine(online_ip, online_port, key, iv, OnlineAutH)
    )

    print()
    print(f"{PURPLE}{'═' * 60}{RESET}")
    print(render("TANBIR YT", colors=["red", "white"], align="center"))
    print(render("TCP", colors=["yellow", "white"], align="center"))
    print(f"{PURPLE}{'═' * 60}{RESET}")
    print_line("Owner",   "TANBIR YT")
    print_line("Region",  result['region'])
    print_line("Bot UID", result['bot_uid'])
    print_line("Name",    acc_name)
    print_line("Clan",    str(clan_id) if clan_id else "None")
    print_line("Status",  "\033[1;32m● RUNNING\033[0m")
    print(f"{PURPLE}{'═' * 60}{RESET}")
    print()

    await asyncio.gather(t1, t2)


async def StarTinG():
    attempt = 0
    while True:
        attempt += 1
        try:
            log("BOT", f"Starting session #{attempt}")
            await asyncio.wait_for(MaiiiinE(), timeout=7 * 60 * 60)
        except asyncio.TimeoutError:
            log("WARN", "Session ended. Restarting...")
            await asyncio.sleep(3)
        except KeyboardInterrupt:
            log("WARN", "Bot has been stopped.")
            sys.exit(0)
        except Exception as e:
            log("ERROR", f"Error: {e}")
            await asyncio.sleep(5)


if __name__ == '__main__':
    try:
        asyncio.run(StarTinG())
    except KeyboardInterrupt:
        print("\nBot has been stopped.")
