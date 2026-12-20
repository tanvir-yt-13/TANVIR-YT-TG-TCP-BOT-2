# ═══════════════════════════════════════════════════════════════
# login_engine.py — TANBIR YT TCP BOT
# OB56 গেস্ট লগইন ইঞ্জিন (OAuth → MajorLogin → GetLoginData)
#
# ইন্টারফেস আগের মতোই: do_login(uid, password, region) → dict
# (main.py, telegram_bot.py কোনো পরিবর্তন ছাড়াই এটা ব্যবহার করে)
# ═══════════════════════════════════════════════════════════════

import asyncio
import time

import httpx
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad


# ───────────────────────── কনসোল লগ ─────────────────────────

def log(level, msg):
    icons = {
        "INFO":  ("\033[1;36m", "ℹ"),
        "OK":    ("\033[1;32m", "✔"),
        "WAIT":  ("\033[1;33m", "⏳"),
        "WARN":  ("\033[1;33m", "⚠"),
        "ERROR": ("\033[1;31m", "✘"),
        "NET":   ("\033[1;36m", "⇄"),
    }
    color, icon = icons.get(level, ("\033[1;37m", "•"))
    ts = time.strftime("%H:%M:%S")
    print(f"\033[1;90m[{ts}]\033[0m {color}{icon} {level:<5}\033[0m │ {msg}")


# ───────────────────────── OB56 কনস্ট্যান্ট ─────────────────────────

# MajorLogin / GetLoginData পেলোড এনক্রিপশনের কী (OB56)
AES_KEY = b'4>!?DMF*4U+:T$.4'
AES_IV = b'tru1*eN!tIC.b}j~'

DEFAULT_RELEASE = "OB56"
DEFAULT_CLIENT_VERSION = "1.135.3"
DEFAULT_SERVER_URL = "https://loginbp.ppmainecoonghj.com"

REGION_LANG = {
    "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id",
    "ME": "ar", "VN": "vi", "TW": "zh", "CIS": "ru", "TH": "th",
    "EU": "en", "US": "en", "SAC": "es", "LK": "en", "BR": "pt",
}

DEFAULT_HEADERS = {
    'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)',
    'Connection': 'Keep-Alive',
    'Accept-Encoding': 'gzip',
    'Content-Type': 'application/x-www-form-urlencoded',
    'Expect': '100-continue',
    'X-Unity-Version': '2018.4.12f1',
    'X-GA': 'v1 1',
    'ReleaseVersion': DEFAULT_RELEASE,
}

FIELD_108_HEX = (
    "474752450101010071020000b71a36d81e6c85948ec6d11e28c3c95d2cc7b43d33face8e41"
    "6473efe9adb8801e96e4c9a4f6bb2ade2e535afca479cad8d5eb3847b4bbf6b43dde8389"
    "00f3e34874c12603ffbe82b5c8a542aad4900986c4a9c87c8d5beeedacc3ff8ec5a8ea69"
    "a255ef8b4b960acf83bb15750798d9ea59f601bf0a13e7f2724ce926ad3b5db819978e56"
    "e12b2fa8a0966828fe242c62417e287fbe4501148b064a25e47fcb34566f656a732d3290"
    "80a35ff3cf4428699b4d7deaccd2b65a1291fea201e7f14a97ec298c424e45c6655d39f7"
    "8de51bc0b8e62c771bb604ebcab4223536a87c08d368fe8c9a3fb3f3a6f41724a0935ca0"
    "c9a1205be59444197cc269a7a440aa11978a3b0b7cab25795350e721386938c0d9e63b83"
    "0db73a77be5df80a2c9cb4f2f6efac24d86f4c404df729cf985e09e1d4df7e24fcd5003e"
    "8e79367d8e16630b36a2485fae2d42df8b828b573df4b9ed3a1af671e8de6add92041fa6"
    "7a4f7f1ce2c7a1409f9c0e69183c49c4c722806c9822ffd022d4ac4a9b0dd5708c3250"
    "02a05726f96297e8f1e32cce4a3f8bf7b56cb17d02d1e62b2047ffac74adbb7f5cafb118"
    "108b7538a6561b8f87594f5480c9561e7a594cd8f4cb1b8abaa198ee175c7a28e7658d67"
    "fea0c782a1c281d4c7b5a61511d3f80007bda0e61319ced80a150e99dde76be294751198"
    "cb7e065d4a54ddfbc6783d339689a3fedeb3d7ecda364780ed44e9cba0acd48d85e5210c"
    "b7f4cf44ea585def989d43897481a2271fa4f13296bf2944afd810cce29e0bfba569a299"
    "4991e9d9dd0f3ddc34484a3bff4bcdc8ef58e971eb207836ace8d4ae137717792938206e"
    "a07d3f534583cb4b69dfe30d025ece5bf8afb4797628513800098aff10a4a382ae521c38"
    "84149ae45e1d0b977a7b2676ce31eb627033a8a64fd9469e1b6ccadbd9"
)


# ───────────────────────── protobuf সহায়ক ─────────────────────────

def _pb_varint(n):
    if n < 0:
        n = (1 << 64) + n
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)


def _pb_tag(f, w):
    return _pb_varint((f << 3) | w)


def _pb_field(f, v):
    if isinstance(v, bool):
        v = int(v)
    if isinstance(v, int):
        return _pb_tag(f, 0) + _pb_varint(v)
    if isinstance(v, str):
        d = v.encode('utf-8')
        return _pb_tag(f, 2) + _pb_varint(len(d)) + d
    if isinstance(v, (bytes, bytearray)):
        d = bytes(v)
        return _pb_tag(f, 2) + _pb_varint(len(d)) + d
    return b""


def _read_varint(data, pos):
    r = 0
    s = 0
    while pos < len(data):
        b = data[pos]
        pos += 1
        r |= (b & 0x7F) << s
        if not (b & 0x80):
            break
        s += 7
    return r, pos


def _parse_protobuf(data):
    """সরল protobuf পার্সার → {field_no: [values...]}"""
    fields = {}
    pos = 0
    n = len(data)
    while pos < n:
        try:
            key, pos = _read_varint(data, pos)
        except Exception:
            break
        fn = key >> 3
        wt = key & 7
        if fn == 0:
            break
        try:
            if wt == 0:
                v, pos = _read_varint(data, pos)
            elif wt == 2:
                ln, pos = _read_varint(data, pos)
                if pos + ln > n:
                    break
                v = data[pos:pos + ln]
                pos += ln
            elif wt == 5:
                v = data[pos:pos + 4]
                pos += 4
            elif wt == 1:
                v = data[pos:pos + 8]
                pos += 8
            else:
                break
        except Exception:
            break
        fields.setdefault(fn, []).append(v)
    return fields


def _get_field(fields, n):
    v = fields.get(n)
    if v is None:
        return None
    return v[0] if isinstance(v, list) else v


def _s(v):
    """bytes → str (utf-8), না পারলে None"""
    if v is None:
        return None
    if isinstance(v, (bytes, bytearray)):
        try:
            return bytes(v).decode('utf-8')
        except UnicodeDecodeError:
            return None
    return str(v)


def _norm_key(v, fallback):
    """সার্ভার থেকে আসা key/iv কে ১৬ বাইটে আনে (raw বা hex-text দুটোই চলে)।"""
    if v is None or isinstance(v, int):
        return fallback
    if isinstance(v, str):
        v = v.encode('latin-1', errors='ignore')
    v = bytes(v)
    if len(v) == 32:
        try:
            txt = v.decode('ascii')
            int(txt, 16)
            return bytes.fromhex(txt)
        except Exception:
            pass
    if len(v) in (16, 24, 32):
        return v
    return fallback


# ───────────────────────── AES সহায়ক ─────────────────────────

async def aes_encrypt(payload, key, iv):
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return cipher.encrypt(pad(payload, AES.block_size))


def aes_decrypt(key, iv, cipher_bytes):
    d = AES.new(key, AES.MODE_CBC, iv).decrypt(cipher_bytes)
    pl = d[-1]
    if 1 <= pl <= 16:
        d = d[:-pl]
    return d


# ───────────────────────── ধাপ ১ : ভার্সন কনফিগ ─────────────────────────

async def version_config(client_http, region="BD"):
    lang = REGION_LANG.get(region, "en")
    api_url = (
        f"https://version.ggwhitehawk.com/live/ver.php"
        f"?version={DEFAULT_CLIENT_VERSION}&lang={lang}&device=android&channel=android"
        f"&appstore=googleplay&region={region}"
    )
    try:
        r = await client_http.get(api_url)
        data = r.json()
        rel = data.get("latest_release_version") or DEFAULT_RELEASE
        cver = data.get("remote_version") or DEFAULT_CLIENT_VERSION
        srv = data.get("server_url") or DEFAULT_SERVER_URL
        return rel, cver, srv
    except Exception as e:
        log("WARN", f"ভার্সন কনফিগ আনা যায়নি ({e}) — ডিফল্ট OB56 ব্যবহার হচ্ছে।")
        return DEFAULT_RELEASE, DEFAULT_CLIENT_VERSION, DEFAULT_SERVER_URL


# ───────────────────────── ধাপ ২ : গেস্ট OAuth ─────────────────────────

async def get_access_token(client_http, uid, password):
    url = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    headers = {
        "User-Agent": "GarenaMSDK/4.0.19P4(G011A ;Android 9;en;US;)",
        "Content-Type": "application/json; charset=utf-8",
    }
    payload = {
        "client_id": 100067,
        "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
        "client_type": 2,
        "device_id": "",
        "password": str(password),
        "response_type": "token",
        "uid": int(uid),
    }
    for attempt in range(3):
        try:
            r = await client_http.post(url, headers=headers, json=payload)
            if r.status_code in (200, 201):
                j = r.json()
                if j.get("code") == 0:
                    d = j.get("data", {})
                    if d.get("open_id") and d.get("access_token"):
                        return d.get("open_id"), d.get("access_token"), 4
            log("WARN", f"OAuth চেষ্টা {attempt + 1}: HTTP {r.status_code} {r.text[:160]}")
        except Exception as e:
            log("WARN", f"OAuth চেষ্টা {attempt + 1}: {e}")
        await asyncio.sleep(0.8)
    return None


# ───────────────────────── ধাপ ৩ : MajorLogin পেলোড ─────────────────────────

async def build_majorlogin_payload(open_id, access_token, platform, client_version,
                                   client_ip=None, region="BD"):
    P = {}
    P[3] = time.strftime("%Y-%m-%d %H:%M:%S")
    P[4] = "free fire"
    P[5] = 4
    P[7] = str(client_version)
    P[8] = "Android OS 11 / API-30 (RP1A.200720.012/P7UH_JDC)"
    P[9] = "Handheld"
    P[10] = "Grameenphone" if region == "BD" else "JIO"
    P[11] = "CarrierDataNetwork"
    P[12] = 1080
    P[13] = 2400
    P[14] = "409"
    P[15] = "ARM64 FP ASIMD AES VMH | 3052 | 10"
    P[16] = 4086
    P[17] = "Adreno (TM) 730"
    P[18] = "OpenGL ES 3.2 v1.r42p1"
    P[19] = "Google|34b05560-0abf-4641-bbfa-9f7f494c95ff"
    if client_ip:
        P[20] = str(client_ip)
    P[21] = REGION_LANG.get(region, "en")
    P[22] = str(open_id)
    P[23] = "4"
    P[24] = "Handheld"
    P[25] = _pb_field(6, 55) + _pb_field(8, 81)
    P[29] = str(access_token)
    P[30] = 1
    P[41] = P[10]
    P[42] = "CarrierDataNetwork"
    P[57] = "1ac4b80ecf0478a44203bf8fac6120f5"
    P[60] = 84552
    P[61] = 72757
    P[62] = 4425
    P[63] = 2992
    P[64] = 72757
    P[65] = 84552
    P[66] = 72757
    P[67] = 84552
    P[73] = 2
    P[74] = "/data/app/~~p7Uh_JDc-8hCjRgLvsaRqg==/com.garena.game.ffi-com74619==/lib/arm64"
    P[76] = 2
    P[77] = ("8f5243298552d35a99f44ee9a6bb3b6f|/data/app/~~p7Uh_JDc-8hCjRgLvsaRqg==/"
             "com.garena.game.ffi-com98409==/base.apk")
    P[78] = 2
    P[79] = 2
    P[81] = "64"
    P[83] = "2019118527"
    P[85] = 3
    P[86] = "OpenGLES3"
    P[87] = 8191
    P[88] = 4
    P[89] = b"FwQVTgUPX1UaUllDDwcWCRBpWAUOUgsvA1snWlBaO1kFYg=="
    P[90] = "Dhaka" if region == "BD" else "Mumbai"
    P[92] = 8780
    P[93] = "android"
    P[94] = "dTGvSqQioY7Spebge98lrZ5DcfRsOpJRMeN6AEY6epbS6YzRZ9mJbHYR"
    P[95] = 111207
    P[96] = '{"cur_rate":[60,90,120],"support_etc2":false}'
    P[97] = 1
    P[99] = "4"
    P[100] = "4"
    P[102] = "QlAWEgBdXgBKVw9EXgcWDkpuDwIPXQ99XA98C1NdbQ8CYg=="
    P[103] = 1
    P[104] = 43321
    P[105] = 1
    P[106] = ("https://dl.ak.freefiremobile.com/live/ABHotUpdates/|"
              "https://core-ak.freefiremobile.com/live/ABHotUpdates/|"
              "6a424c8e961f5b2ca2bb70259b5a2685")
    P[107] = "1.108e74e66cea27d2"
    P[108] = bytes.fromhex(FIELD_108_HEX)

    proto_bytes = b"".join(_pb_field(f, v) for f, v in P.items())
    return await aes_encrypt(proto_bytes, AES_KEY, AES_IV)


# ───────────────────────── ধাপ ৪ : MajorLogin কল ─────────────────────────

def _decode_response(raw, need_field):
    """রেসপন্স raw বা AES-encrypted — দুই ভাবেই ডিকোড করার চেষ্টা।"""
    for body in (raw, raw[64:], raw[32:], raw[16:]):
        try:
            parsed = _parse_protobuf(body)
            if need_field in parsed:
                return parsed
        except Exception:
            pass
    for skip in (0, 16, 32, 64):
        try:
            body = raw[skip:]
            if not body or len(body) % 16 != 0:
                continue
            parsed = _parse_protobuf(aes_decrypt(AES_KEY, AES_IV, body))
            if need_field in parsed:
                return parsed
        except Exception:
            pass
    return None


async def send_majorlogin(client_http, data, release_version, server_url):
    try:
        url = server_url.rstrip('/') + "/MajorLogin"
        hdrs = DEFAULT_HEADERS.copy()
        hdrs["ReleaseVersion"] = str(release_version)
        hdrs["X-GA-SV"] = str(int(time.time()))
        r = await client_http.post(url, headers=hdrs, data=data)
        log("NET", f"MajorLogin HTTP {r.status_code} │ {len(r.content)} বাইট")
        if r.status_code not in (200, 201) or len(r.content) < 40:
            log("ERROR", f"MajorLogin ব্যর্থ : {r.text[:240]}")
            return None

        fields = _decode_response(r.content, 8)
        if not fields:
            log("ERROR", "MajorLogin রেসপন্স ডিকোড করা যায়নি।")
            return None

        return {
            "token":      _s(_get_field(fields, 8)),
            "url":        _s(_get_field(fields, 10)),
            "key":        _norm_key(_get_field(fields, 22), AES_KEY),
            "iv":         _norm_key(_get_field(fields, 23), AES_IV),
            "account_id": _get_field(fields, 1),
            "region":     _s(_get_field(fields, 2)),
            "timestamp":  _get_field(fields, 21) or int(time.time()),
        }
    except Exception as e:
        log("ERROR", f"MajorLogin সমস্যা : {e}")
        return None


# ───────────────────────── ধাপ ৫ : GetLoginData কল ─────────────────────────

async def send_getlogin(client_http, data, base_url, token, release_version):
    try:
        url = base_url.rstrip('/') + "/GetLoginData"
        hdrs = DEFAULT_HEADERS.copy()
        hdrs["ReleaseVersion"] = str(release_version)
        hdrs["Authorization"] = f"Bearer {token}"
        hdrs["X-GA-SV"] = str(int(time.time()))
        r = await client_http.post(url, headers=hdrs, data=data)
        log("NET", f"GetLoginData HTTP {r.status_code} │ {len(r.content)} বাইট")
        if r.status_code not in (200, 201):
            return None

        raw = r.content
        fields = None
        for body in (raw, raw[64:], raw[32:]):
            try:
                parsed = _parse_protobuf(body)
                if parsed and len(parsed) > 3:
                    fields = parsed
                    break
            except Exception:
                pass
        if not fields:
            for skip in (0, 16, 32, 64):
                try:
                    body = raw[skip:]
                    if not body or len(body) % 16 != 0:
                        continue
                    parsed = _parse_protobuf(aes_decrypt(AES_KEY, AES_IV, body))
                    if parsed and len(parsed) > 3:
                        fields = parsed
                        break
                except Exception:
                    pass
        if not fields:
            return None

        clan_id = _get_field(fields, 20)
        if not isinstance(clan_id, int):
            clan_id = 0
        clan_data = _get_field(fields, 55)
        if isinstance(clan_data, (bytes, bytearray)):
            clan_data = bytes(clan_data)
        else:
            clan_data = _s(clan_data) or ""

        return {
            "online_addr":  _s(_get_field(fields, 14)) or "0.0.0.0:0",
            "chat_addr":    _s(_get_field(fields, 32)),
            "account_name": _s(_get_field(fields, 4)) or "Unknown",
            "clan_id":      clan_id,
            "clan_data":    clan_data,
        }
    except Exception as e:
        log("ERROR", f"GetLoginData সমস্যা : {e}")
        return None


# ───────────────────────── মূল লগইন প্রক্রিয়া ─────────────────────────

async def do_login(uid, password, region_pref="BD", client_ip=None):
    async with httpx.AsyncClient(verify=False, timeout=20.0) as client_http:

        log("NET", "ভার্সন কনফিগ আনছি ...")
        rel, cver, srv = await version_config(client_http, region_pref)
        log("OK", f"ভার্সন : {cver} │ রিলিজ : {rel}")

        log("NET", "Access Token আনছি ...")
        tg = await get_access_token(client_http, uid, password)
        if not tg:
            log("ERROR", "UID/Password ভুল অথবা OAuth ব্যর্থ।")
            return None
        open_id, access_token, platform = tg
        log("OK", "Access Token OK")

        log("INFO", "MajorLogin পেলোড তৈরি ...")
        payload = await build_majorlogin_payload(
            open_id, access_token, platform, cver,
            client_ip=client_ip, region=region_pref)

        log("NET", "MajorLogin রিকোয়েস্ট ...")
        major = await send_majorlogin(client_http, payload, rel, srv)
        if not major or not major.get("token") or not major.get("account_id"):
            log("ERROR", "MajorLogin ব্যর্থ।")
            return None
        log("OK", f"Bot UID : {major['account_id']}")

        base = major.get("url") or srv
        if not base.startswith("http"):
            base = "https://" + base

        log("NET", "GetLoginData রিকোয়েস্ট ...")
        gl = await send_getlogin(client_http, payload, base, major["token"], rel)
        if not gl:
            log("ERROR", "GetLoginData ব্যর্থ।")
            return None
        log("OK", "GetLoginData OK")

        oa = gl["online_addr"]
        oip, oport = oa.split(":", 1) if ":" in oa else ("0.0.0.0", "0")
        ca = gl["chat_addr"] or oa
        cip, cport = ca.split(":", 1) if ":" in ca else (oip, oport)
        log("OK", f"Online: {oip}:{oport} | Chat: {cip}:{cport}")

        return {
            "bot_uid":      str(major["account_id"]),
            "token":        major["token"],
            "region":       major.get("region") or region_pref,
            "key":          major.get("key") or AES_KEY,
            "iv":           major.get("iv") or AES_IV,
            "timestamp":    major.get("timestamp") or int(time.time()),
            "online_ip":    oip,
            "online_port":  oport,
            "chat_ip":      cip,
            "chat_port":    cport,
            "account_name": gl.get("account_name", "Unknown"),
            "clan_id":      gl.get("clan_id") or 0,
            "clan_data":    gl.get("clan_data") or "",
            "server_url":   base,
        }
