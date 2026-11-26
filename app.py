import asyncio
import binascii
import base64
import os
import random
import re
import sys
import time
import uuid
from datetime import datetime

import httpx
import uvicorn
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from fastapi import FastAPI, Query, HTTPException, Request
from fastapi.responses import HTMLResponse
from google.protobuf.descriptor import FieldDescriptor
from google.protobuf.message import Message

import my_pb2
import output_pb2

if sys.platform == "win32":
    os.system("")

# =============================================================
#  CONSOLE UI
# =============================================================
class C:
    R    = "\033[0m"
    B    = "\033[1m"
    D    = "\033[2m"
    K    = "\033[30m"; RED  = "\033[31m"; GRN  = "\033[32m"; YEL  = "\033[33m"
    BLU  = "\033[34m"; MAG  = "\033[35m"; CYN  = "\033[36m"; WHT  = "\033[37m"
    BK   = "\033[90m"; BRED = "\033[91m"; BGRN = "\033[92m"; BYEL = "\033[93m"
    BBLU = "\033[94m"; BMAG = "\033[95m"; BCYN = "\033[96m"; BWHT = "\033[97m"
    BGRED = "\033[41m"; BGGRN = "\033[42m"; BGYEL = "\033[43m"
    BGBLU = "\033[44m"; BGMAG = "\033[45m"; BGCYN = "\033[46m"


def _ts(): return datetime.now().strftime("%H:%M:%S")

def log_info(msg):    print(f"{C.D}{C.CYN}[{_ts()}]{C.R} {C.BCYN}ℹ{C.R}  {msg}")
def log_success(msg): print(f"{C.D}{C.CYN}[{_ts()}]{C.R} {C.BGRN}✔{C.R}  {C.BGRN}{msg}{C.R}")
def log_warn(msg):    print(f"{C.D}{C.CYN}[{_ts()}]{C.R} {C.BYEL}⚠{C.R}  {C.BYEL}{msg}{C.R}")
def log_error(msg):   print(f"{C.D}{C.CYN}[{_ts()}]{C.R} {C.BRED}✘{C.R}  {C.BRED}{msg}{C.R}")

def log_step(step, msg):
    print(f"{C.D}{C.CYN}[{_ts()}]{C.R} {C.BMAG}▸{C.R}  {C.BMAG}{step:<16}{C.R} {msg}")

def log_request(method, path, uid, status_code, elapsed):
    ok = status_code < 400
    badge = f"{C.BGGRN}{C.K} OK {C.R}" if ok else f"{C.BGRED}{C.WHT} ERR {C.R}"
    color = C.BGRN if ok else C.BRED
    print(f"{C.D}{C.CYN}[{_ts()}]{C.R} {C.BBLU}➜{C.R} {C.B}{method:<4}{C.R} "
          f"{C.WHT}{path:<22}{C.R} {C.D}uid={C.R}{C.BCYN}{(uid or '-'):<14}{C.R} "
          f"{badge} {color}{status_code:<3}{C.R} {C.D}{elapsed*1000:.0f}ms{C.R}")


def banner():
    B, W, R, D = C.BBLU, C.BWHT, C.R, C.D
    M1, M2, M3 = C.BCYN, C.BBLU, C.BRED
    stripe = f"{M1}▐██████▌{R} {M2}▐██████▌{R} {M3}▐██████▌{R}"
    print(f"\n{B}{'═' * 74}{R}\n")
    print(f"{' ' * 12}{W} █████╗ ██████╗  █████╗ ███████╗ █████╗ ████████╗{R}")
    print(f"{' ' * 12}{W}██╔══██╗██╔══██╗██╔══██╗██╔════╝██╔══██╗╚══██╔══╝{R}")
    print(f"{' ' * 12}{W}███████║██████╔╝███████║█████╗  ███████║   ██║   {R}")
    print(f"{' ' * 12}{W}██╔══██║██╔══██╗██╔══██║██╔══╝  ██╔══██║   ██║   {R}")
    print(f"{' ' * 12}{W}██║  ██║██║  ██║██║  ██║██║     ██║  ██║   ██║   {R}")
    print(f"{' ' * 12}{W}╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝  ╚═╝   ╚═╝   {R}\n")
    print(f"{' ' * 24}{stripe}")
    print(f"{' ' * 25}{D}{W}THE ULTIMATE TOKEN MACHINE{R}\n")
    print(f"{B}{'═' * 74}{R}")
    print(f"{' ' * 15}{W}OB55{R} {D}•{R} {W}ARAFAT TOKEN GENERATOR{R} {D}•{R} {W}v5.1{R} {D}•{R} {W}2026-11-26{R}")
    print(f"{B}{'═' * 74}{R}")
    print(f"  {D}SRC: @arafatpramaniksiam  •  CHANNEL: @arafatcodex  {R}")
    print(f"{B}{'═' * 74}{R}\n")


# =============================================================
#  STATS
# =============================================================
STATS = {"start_time": time.time(), "http_requests": 0, "http_errors": 0,
         "logins_ok": 0, "logins_fail": 0, "tokens_ok": 0, "tokens_fail": 0}

def _uptime():
    s = int(time.time() - STATS["start_time"])
    h, r = divmod(s, 3600); m, s = divmod(r, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


# =============================================================
#  CONSTANTS
# =============================================================
MAJOR_LOGIN_URL = "https://loginbp.ppmainecoonghj.com/MajorLogin"
OAUTH_URL = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
FREEFIRE_VERSION = "OB55"
API_KEY = "ARAFAT1211"

KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
IV  = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

SIGNATURE_MD5 = "7428b253defc164018c604a1ebbfebdf"
CLIENT_VERSION_CODE = "2019121229"
RELEASE_CHANNEL = "android"
DEVICE_TOKEN = "KqsHT5aT677bUCpXT6y6PNcxRGX5oXHHq+ezy7ZeNiTi0mv/mSRccRPA80LUXn/ArGYY3N3ZAOnHVscNDvu0aQyLnXgA/KTtadiNOQ+3Yukb2lo+"
VERCFG_SIGN = "1.27aa7af0fc56d172"

MAX_WORKERS = 10
MAX_RETRIES = 3
RETRY_DELAY = 1.5
WORKER_SEM = asyncio.Semaphore(MAX_WORKERS)

PLATFORM_FAST = 1
RESPONSE_PREFIX_LEN = 64

client = httpx.AsyncClient(
    http2=True, verify=False,
    timeout=httpx.Timeout(20.0, connect=6.0),
    limits=httpx.Limits(max_keepalive_connections=40, max_connections=100),
)

app = FastAPI(title="ARAFAT JWT Generator API (OB55)",
              description="Bulk JWT Generator", version="5.1")


@app.middleware("http")
async def log_middleware(request: Request, call_next):
    t0 = time.time()
    try:
        response = await call_next(request)
    except Exception as e:
        STATS["http_requests"] += 1
        STATS["http_errors"] += 1
        log_error(f"unhandled: {request.method} {request.url.path} — {e}")
        raise
    dt = time.time() - t0
    STATS["http_requests"] += 1
    if response.status_code >= 400:
        STATS["http_errors"] += 1
    uid = (request.query_params.get("uid")
           or request.query_params.get("access_token", "")[:10] or "-")
    log_request(request.method, request.url.path, uid, response.status_code, dt)
    return response


# =============================================================
#  DEVICE FINGERPRINT
# =============================================================
_DEVICE_POOL = [
    ("SM-S928B",      "samsung", "arm64-v8a | 2800 | 8", "Adreno (TM) 750", 12288),
    ("Pixel 8 Pro",   "google",  "arm64-v8a | 2800 | 8", "Mali-G715",       12288),
    ("ASUS_AI2401_A", "asus",    "arm64-v8a | 3200 | 8", "Adreno (TM) 750", 16384),
    ("23127PN0CC",    "xiaomi",  "arm64-v8a | 3200 | 8", "Adreno (TM) 750", 12288),
    ("V2307A",        "vivo",    "arm64-v8a | 3250 | 8", "Immortalis-G720", 12288),
]

def get_random_device():
    model, brand, cpu, gpu, ram = random.choice(_DEVICE_POOL)
    return {"model": model, "brand": brand, "android": "14", "api": "34",
            "cpu": cpu, "gpu": gpu, "width": 1920, "height": 1080, "dpi": "280",
            "ram": ram, "build": "UQ1A.240205.08180011/lyb.20260818.001116"}

def encrypt_data(b): return AES.new(KEY, AES.MODE_CBC, IV).encrypt(pad(b, AES.block_size))

def decrypt_data(b):
    try:
        c = AES.new(KEY, AES.MODE_CBC, IV).decrypt(b)
        p = c[-1]
        if 1 <= p <= 16 and all(x == p for x in c[-p:]):
            c = c[:-p]
        return c
    except Exception:
        return b""


# =============================================================
#  PROTOBUF DUMPER
# =============================================================
def _bytes_full(v: bytes):
    out = {"length": len(v), "hex": binascii.hexlify(v).decode(),
           "base64": base64.b64encode(v).decode()}
    try:
        u = v.decode("utf-8"); out["utf8"] = u; out["printable"] = u.isprintable()
    except Exception:
        out["utf8"] = None; out["printable"] = False
    try:
        t = v.decode("latin-1", errors="ignore")
        m = re.search(r"eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+", t)
        if m: out["jwt_found"] = m.group(0)
    except Exception:
        pass
    return out


def dump_unknown_fields(unknown: bytes):
    results = []; data = unknown; n = len(data)
    def read_varint(p):
        s = 0; r = 0
        while p < n:
            b = data[p]; r |= (b & 0x7F) << s; p += 1
            if not (b & 0x80): break
            s += 7
        return r, p
    i = 0
    while i < n:
        try:
            tag, i = read_varint(i)
            fn = tag >> 3; wt = tag & 0x7
            e = {"field_number": fn, "wire_type": wt}
            if wt == 0: e["value"], i = read_varint(i)
            elif wt == 1: e["value"] = int.from_bytes(data[i:i+8], "little"); i += 8
            elif wt == 2:
                ln, i = read_varint(i); c = data[i:i+ln]; i += ln
                e["value"] = _bytes_full(c)
            elif wt == 5: e["value"] = int.from_bytes(data[i:i+4], "little"); i += 4
            else: e["error"] = f"unsupported wire_type {wt}"; results.append(e); break
            results.append(e)
        except Exception as ex:
            results.append({"error": str(ex), "offset": i}); break
    return results


def full_protobuf_dump(msg: Message):
    out = {}; declared = {}
    for f in msg.DESCRIPTOR.fields:
        try: v = getattr(msg, f.name)
        except Exception: continue
        e = {"number": f.number, "type": f.type,
             "label": "repeated" if f.label == FieldDescriptor.LABEL_REPEATED else "singular"}
        if f.label == FieldDescriptor.LABEL_REPEATED:
            if f.type == FieldDescriptor.TYPE_MESSAGE:
                e["value"] = [full_protobuf_dump(x) for x in v]
            elif f.type == FieldDescriptor.TYPE_BYTES:
                e["value"] = [_bytes_full(x) for x in v]
            else: e["value"] = list(v)
            e["count"] = len(v); declared[f.name] = e; continue
        if f.type == FieldDescriptor.TYPE_MESSAGE:
            h = False
            try: h = msg.HasField(f.name)
            except Exception: pass
            e["present"] = h
            if h: e["value"] = full_protobuf_dump(v)
            declared[f.name] = e; continue
        if f.type == FieldDescriptor.TYPE_BYTES:
            e["value"] = _bytes_full(v) if v else None; e["present"] = bool(v)
            declared[f.name] = e; continue
        e["value"] = v; declared[f.name] = e
    out["declared_fields"] = declared; out["declared_field_count"] = len(declared)
    try:
        sf = {}
        for f, v in msg.ListFields():
            if f.label == FieldDescriptor.LABEL_REPEATED:
                if f.type == FieldDescriptor.TYPE_MESSAGE:
                    sf[f.name] = [full_protobuf_dump(x) for x in v]
                elif f.type == FieldDescriptor.TYPE_BYTES:
                    sf[f.name] = [_bytes_full(x) for x in v]
                else: sf[f.name] = list(v)
            elif f.type == FieldDescriptor.TYPE_MESSAGE: sf[f.name] = full_protobuf_dump(v)
            elif f.type == FieldDescriptor.TYPE_BYTES: sf[f.name] = _bytes_full(v)
            else: sf[f.name] = v
        out["set_fields"] = sf; out["set_field_count"] = len(sf)
    except Exception as ex:
        out["set_fields"] = {"_error": str(ex)}
    try:
        u = msg.UnknownFields()
        if u:
            out["unknown_fields_raw_hex"] = binascii.hexlify(u).decode()
            out["unknown_fields_decoded"] = dump_unknown_fields(u)
    except Exception:
        pass
    try: out["serialized_size"] = len(msg.SerializeToString())
    except Exception: pass
    return out


# =============================================================
#  TOKEN EXTRACTOR — hardened for latest MajorLogin response
#  Response layout (OB55): 64-byte prefix + MajorLoginRes where field 8 = JWT
# =============================================================
JWT_RE = re.compile(r"eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+")
NEW_TOKEN_RE = re.compile(r"[A-Za-z0-9_\-]{200,}\.[A-Za-z0-9_\-]{20,}")

# Fields inside MajorLoginRes that may carry a token.
#   8  = the JWT (observed in OB55 sample)
#   27 = 32-byte session token (fallback)
TOKEN_FIELD_NUMBERS = (8, 27, 9, 10, 1, 2)
TOKEN_FIELD_NAMES   = ("token", "jwt", "access_token", "major_token", "auth_token")


def _valid_token(t: str) -> bool:
    if not t or len(t) < 50: return False
    if t.startswith("eyJ") and t.count(".") >= 2: return True
    if "." in t and len(t) > 200:
        before, _, after = t.partition(".")
        if len(before) >= 200 and len(after) >= 20: return True
    return False


def _read_varint(buf: bytes, p: int):
    n = len(buf); s = 0; r = 0
    while p < n:
        b = buf[p]; r |= (b & 0x7F) << s; p += 1
        if not (b & 0x80): break
        s += 7
    return r, p


def _scan_field_from_bytes(buf: bytes, want_fields):
    """Walk a protobuf wire-format blob, return (field_number, raw_bytes)
    for the first length-delimited field in `want_fields`."""
    try:
        n = len(buf); i = 0
        while i < n:
            tag, i = _read_varint(buf, i)
            fn = tag >> 3; wt = tag & 0x7
            if wt == 0:
                _, i = _read_varint(buf, i)
            elif wt == 1:
                i += 8
            elif wt == 2:
                ln, i = _read_varint(buf, i)
                content = buf[i:i + ln]; i += ln
                if fn in want_fields and ln > 50:
                    return fn, content
            elif wt == 5:
                i += 4
            else:
                break
    except Exception:
        pass
    return None, None


def _get_field_by_number(msg: Message, field_number: int):
    """Get field value from parsed message by field NUMBER, whether the pb2
    descriptor exposes it under a friendly name or not."""
    try:
        for f in msg.DESCRIPTOR.fields:
            if f.number == field_number:
                return getattr(msg, f.name)
    except Exception:
        pass
    try:
        u = msg.UnknownFields()
        if u:
            _, content = _scan_field_from_bytes(u, {field_number})
            return content
    except Exception:
        pass
    return None


def _try_extract_from_msg(m: Message):
    # 1) Named fields (fastest when pb2 exposes them)
    for name in TOKEN_FIELD_NAMES:
        try: v = getattr(m, name)
        except Exception: continue
        if isinstance(v, str) and _valid_token(v): return v
        if isinstance(v, bytes):
            try: v = v.decode("utf-8", "ignore")
            except Exception: continue
            if _valid_token(v): return v
    # 2) Field-number lookup (handles pb2 storing token as unknown/raw)
    for fn in TOKEN_FIELD_NUMBERS:
        v = _get_field_by_number(m, fn)
        if isinstance(v, bytes):
            try: v = v.decode("utf-8", "ignore")
            except Exception: continue
        if isinstance(v, str) and _valid_token(v):
            return v
    return None


def _parse_major_login_res(body: bytes):
    """Try parsing MajorLoginRes body — with and without the 64-byte prefix —
    via (a) real protobuf parse, (b) raw wire-format scan for field 8."""
    candidates = []
    if len(body) > RESPONSE_PREFIX_LEN:
        candidates.append(body[RESPONSE_PREFIX_LEN:])
    candidates.append(body)

    for cand in candidates:
        if not cand: continue
        try:
            m = output_pb2.MajorLoginRes(); m.ParseFromString(cand)
            t = _try_extract_from_msg(m)
            if t: return t
        except Exception:
            pass
        _, content = _scan_field_from_bytes(cand, set(TOKEN_FIELD_NUMBERS))
        if content:
            try:
                s = content.decode("utf-8", "ignore")
                if _valid_token(s): return s
            except Exception:
                pass
    return None


def extract_token_only(raw: bytes):
    # 1) Primary — protobuf, prefix-aware, field-8 aware
    t = _parse_major_login_res(raw)
    if t: return t
    # 2) If response itself is AES-CBC encrypted, decrypt then retry
    if len(raw) >= 16 and len(raw) % 16 == 0:
        dec = decrypt_data(raw)
        if dec:
            t = _parse_major_login_res(dec)
            if t: return t
    # 3) Last resort: regex over raw bytes
    try:
        text = raw.decode("latin-1", errors="ignore")
        m = JWT_RE.search(text)
        if m: return m.group(0)
        m = NEW_TOKEN_RE.search(text)
        if m: return m.group(0)
    except Exception:
        pass
    return None


# =============================================================
#  CORE FLOW
# =============================================================
async def get_name_region_from_reward(access_token):
    try:
        url = "https://prod-api.reward.ff.garena.com/redemption/api/auth/inspect_token/"
        headers = {"accept": "application/json, text/plain, */*",
                   "access-token": access_token,
                   "user-agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36"}
        async with WORKER_SEM:
            resp = await client.get(url, headers=headers)
        d = resp.json()
        return d.get("uid"), d.get("name"), d.get("region")
    except Exception as e:
        log_warn(f"reward lookup failed: {e}")
        return None, None, None


async def get_openid_from_shop2game(uid):
    if not uid: return None
    try:
        url = "https://topup.pk/api/auth/player_id_login"
        headers = {"Content-Type": "application/json",
                   "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36"}
        async with WORKER_SEM:
            resp = await client.post(url, headers=headers,
                                     json={"app_id": 100067, "login_id": str(uid)})
        return resp.json().get("open_id")
    except Exception as e:
        log_warn(f"open_id fetch failed for {uid}: {e}")
        return None


def build_game_data(access_token, open_id, platform_type, device, user_id=None):
    g = my_pb2.GameData()
    g.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    g.game_name = "free fire"; g.game_version = 1; g.version_code = "1.132.8"
    g.os_info = f"Android OS {device['android']} / API-{device['api']} ({device['build']})"
    g.device_type = "Handheld"; g.network_provider = "Verizon"; g.connection_type = "WIFI"
    g.screen_width = int(device["width"]); g.screen_height = int(device["height"])
    g.dpi = device["dpi"]; g.cpu_info = device["cpu"]; g.total_ram = int(device["ram"])
    g.gpu_name = device["gpu"]; g.gpu_version = "OpenGL ES 3.1 v1"
    g.user_id = user_id or f"Google|{uuid.uuid4()}"
    g.ip_address = "160.250.197.213"; g.language = "en"
    g.open_id = open_id; g.platform_type = platform_type
    g.device_form_factor = "Handheld"; g.device_model = device["model"]
    g.region = "BD"; g.access_token = access_token
    g.using_version = 1; g.secondary_network_provider = "Verizon"
    g.secondary_connection_type = "WIFI"; g.signature_md5 = SIGNATURE_MD5
    g.client_version_code = CLIENT_VERSION_CODE; g.release_channel = RELEASE_CHANNEL
    g.device_token = DEVICE_TOKEN; g.vercfg_sign = VERCFG_SIGN
    g.field_60 = 50503; g.field_61 = 47888; g.field_62 = 2519
    try: g.field_63 = 70
    except Exception: pass
    g.field_64 = 23840; g.field_65 = 25131; g.field_66 = 50126; g.field_67 = 50503
    g.field_73 = 3
    g.library_path = "/data/app/XFw-50VFV5vkJH8k6qZrPg==/com.dts.freefireth-p7fJEmq0qPVtYvA_avXfHA==/lib/arm64"
    g.field_76 = 1
    g.apk_info = "b8e0cd5e295eee42f5860d3c86e483dd|/data/app/XFw-50VFV5vkJH8k6qZrPg==/com.dts.freefireth-p7fJEmq0qPVtYvA_avXfHA==/base.apk"
    g.field_78 = 3; g.field_79 = 2; g.os_architecture = "64"; g.field_85 = 3
    g.graphics_backend = "OpenGLES2"; g.max_texture_units = 8191; g.rendering_api = 4
    g.field_92 = 11343; g.total_storage = 111207
    g.field_96 = '{"cur_rate":null,"support_etc2":false}'; g.field_97 = 1
    try: g.field_98 = 1
    except Exception: pass
    g.field_99 = "4"; g.field_100 = "4"
    g.field_102 = "45074c4458585b57180158455d02150a403a56070f065e2e030a7c58530f610b0266"
    g.field_104 = 23342; g.field_105 = 1
    g.field_106 = "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|211c933168f55902c7dfbfd8c4e2957d"
    return g


async def attempt_major_login_light(access_token, open_id, platform_type):
    try:
        dev = get_random_device()
        gd = build_game_data(access_token, open_id, platform_type, dev)
        ed = encrypt_data(gd.SerializeToString())
        hdrs = {
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*", "Accept-Encoding": "deflate, gzip",
            "Authorization": "Bearer", "X-Ga": "v1 1",
            "X-Ga-Sv": str(int(time.time())),
            "Releaseversion": FREEFIRE_VERSION,
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": "2018.4.12f1",
        }
        async with WORKER_SEM:
            resp = await client.post(MAJOR_LOGIN_URL, content=ed, headers=hdrs)
        if resp.status_code != 200: return None
        return extract_token_only(resp.content)
    except Exception:
        return None


async def get_token_light(access_token, open_id):
    log_step("major_login", "guest path (platform 1)")
    for attempt in range(1, MAX_RETRIES + 1):
        t = await attempt_major_login_light(access_token, open_id, PLATFORM_FAST)
        if t:
            STATS["tokens_ok"] += 1
            log_success(f"token obtained (attempt {attempt})")
            return t
        if attempt < MAX_RETRIES:
            await asyncio.sleep(RETRY_DELAY)
    STATS["tokens_fail"] += 1
    log_error("token generation failed after retries")
    return None


async def perform_guest_login(uid, password):
    payload = {"client_id": 100067,
               "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
               "client_type": 2, "password": password, "response_type": "token",
               "uid": int(uid)}
    headers = {"User-Agent": "GarenaMSDK/4.0.42(M2006C3LII ;Android 10;en;IN;app 1.126.2 2019120816;)",
               "Accept": "application/json",
               "Content-Type": "application/json; charset=utf-8", "Connection": "Keep-Alive"}
    try:
        async with WORKER_SEM:
            resp = await client.post(OAUTH_URL, json=payload, headers=headers)
        d = resp.json()
        if d.get("code") == 0:
            inner = d.get("data", {})
            STATS["logins_ok"] += 1
            log_step("guest_login", f"uid={C.BCYN}{uid}{C.R} {C.BGRN}OK{C.R}")
            return inner.get("access_token"), inner.get("open_id")
        STATS["logins_fail"] += 1
        log_step("guest_login", f"uid={C.BCYN}{uid}{C.R} {C.BRED}fail{C.R} (code={d.get('code')})")
    except Exception as e:
        STATS["logins_fail"] += 1
        log_error(f"GuestLogin exception for uid={uid}: {e}")
    return None, None


async def attempt_major_login(access_token, open_id, platform_type, full_dump=True):
    dev = get_random_device()
    info = {"platform_type": platform_type, "device": dev,
            "request": None, "response": None, "error": None, "token": None}
    try:
        gd = build_game_data(access_token, open_id, platform_type, dev)
        raw = gd.SerializeToString()
        ed = encrypt_data(raw)
        if full_dump:
            info["request"] = {"plaintext_length": len(raw), "encrypted_length": len(ed),
                               "plaintext_hex": binascii.hexlify(raw).decode(),
                               "encrypted_hex": binascii.hexlify(ed).decode(),
                               "encrypted_base64": base64.b64encode(ed).decode(),
                               "game_data_protobuf": full_protobuf_dump(gd)}
        hdrs = {"User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
                "Accept": "*/*", "Accept-Encoding": "deflate, gzip",
                "Authorization": "Bearer", "X-Ga": "v1 1",
                "X-Ga-Sv": str(int(time.time())),
                "Releaseversion": FREEFIRE_VERSION,
                "Content-Type": "application/x-www-form-urlencoded",
                "X-Unity-Version": "2018.4.12f1"}
        t0 = time.time()
        async with WORKER_SEM:
            resp = await client.post(MAJOR_LOGIN_URL, content=ed, headers=hdrs)
        elapsed = round(time.time() - t0, 4)
        rdup = {"http_status": resp.status_code, "reason": resp.reason_phrase,
                "http_version": resp.http_version, "elapsed_seconds": elapsed,
                "headers": dict(resp.headers), "content_length": len(resp.content),
                "content_hex": binascii.hexlify(resp.content).decode(),
                "content_base64": base64.b64encode(resp.content).decode()}
        if resp.status_code == 200:
            tok = extract_token_only(resp.content)
            if tok:
                info["token"] = tok; rdup["token"] = tok
                log_step("major_login", f"plat={platform_type} {C.BGRN}✔{C.R} {C.D}{elapsed}s{C.R}")
            else:
                log_step("major_login", f"plat={platform_type} {C.BYEL}no-token{C.R} {C.D}{elapsed}s{C.R}")
        else:
            try: rdup["text_body"] = resp.text
            except Exception: pass
            log_step("major_login", f"plat={platform_type} {C.BRED}HTTP {resp.status_code}{C.R}")
        info["response"] = rdup
        return info
    except Exception as e:
        info["error"] = str(e)
        log_error(f"MajorLogin plat={platform_type} exception: {e}")
        return info


async def perform_major_login(access_token, open_id, full_dump=True):
    attempts_log = []
    for attempt in range(1, MAX_RETRIES + 1):
        win = await attempt_major_login(access_token, open_id, PLATFORM_FAST, full_dump)
        attempts_log.append({
            "attempt": attempt,
            "http_status": (win.get("response") or {}).get("http_status"),
            "token_found": bool(win.get("token")),
            "error": win.get("error"),
        })
        if win.get("token"):
            win["all_platforms_attempted"] = attempts_log
            return win
        if attempt < MAX_RETRIES:
            await asyncio.sleep(RETRY_DELAY)
    return {"token": None, "response": None, "request": None,
            "all_platforms_attempted": attempts_log}


def _parse_list(list_str: str):
    cleaned = list_str.replace("{", "").replace("}", "")
    items = [i.strip() for i in cleaned.split(",") if i.strip()]
    if not items: raise HTTPException(400, "Empty list")
    if len(items) > 10: raise HTTPException(400, "Max 10 accounts per request")
    return items


# =============================================================
#   UI (no API key, right-click disabled)
# =============================================================
INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en" oncontextmenu="return false">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>ARAFAT JWT Generator — Special Web</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{
  --m1:#00b8ff; --m2:#0066ff; --m3:#ff0040;
  --glass:rgba(255,255,255,.045);
  --stroke:rgba(255,255,255,.12);
  --txt:#eaf2ff; --mut:#8ea3c9;
}
*{box-sizing:border-box;margin:0;padding:0;-webkit-user-select:none;-moz-user-select:none;-ms-user-select:none;user-select:none;-webkit-touch-callout:none}
html,body{height:100%}
body{
  font-family:'Inter',system-ui,sans-serif; color:var(--txt);
  background:
    radial-gradient(circle at 12% 8%, rgba(0,184,255,.28) 0%, transparent 45%),
    radial-gradient(circle at 88% 92%, rgba(255,0,64,.22) 0%, transparent 45%),
    radial-gradient(circle at 50% 50%, rgba(0,102,255,.18) 0%, transparent 65%),
    #05080f;
  min-height:100vh; overflow-x:hidden; padding:40px 20px;
}
.input, .textarea, .result-box { -webkit-user-select:text; -moz-user-select:text; user-select:text; }

.orb{position:fixed;border-radius:50%;filter:blur(90px);opacity:.55;pointer-events:none;z-index:0;animation:float 18s ease-in-out infinite}
.orb-1{width:520px;height:520px;background:var(--m1);top:-180px;left:-160px}
.orb-2{width:480px;height:480px;background:var(--m3);bottom:-180px;right:-160px;animation-delay:-6s}
.orb-3{width:380px;height:380px;background:var(--m2);top:45%;left:55%;animation-delay:-12s}
@keyframes float{
  0%,100%{transform:translate(0,0) scale(1)}
  33%{transform:translate(60px,-40px) scale(1.15)}
  66%{transform:translate(-40px,50px) scale(.9)}
}

.wrap{position:relative;z-index:1;max-width:1100px;margin:0 auto}
.hero{text-align:center;margin-bottom:36px}
.hero h1{
  font-weight:800;font-size:clamp(28px,5vw,52px);letter-spacing:-.03em;
  background:linear-gradient(135deg,#fff 0%,var(--m1) 45%,var(--m3) 100%);
  -webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;
  margin-bottom:14px;
}
.hero p{color:var(--mut);font-size:15px;letter-spacing:.3px}
.hero .trio{display:inline-flex;gap:8px;margin-bottom:18px;padding:6px 10px;border-radius:99px;
  background:rgba(255,255,255,.04);border:1px solid var(--stroke);
  backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);}
.hero .trio i{width:26px;height:10px;border-radius:3px;display:block}
.hero .trio i:nth-child(1){background:var(--m1)}
.hero .trio i:nth-child(2){background:var(--m2)}
.hero .trio i:nth-child(3){background:var(--m3)}

.glass{
  background:var(--glass);border:1px solid var(--stroke);border-radius:24px;
  backdrop-filter:blur(28px) saturate(160%);-webkit-backdrop-filter:blur(28px) saturate(160%);
  box-shadow:0 20px 60px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.08),inset 0 -1px 0 rgba(0,0,0,.2);
  padding:32px;margin-bottom:24px;position:relative;overflow:hidden;
}
.glass::before{
  content:"";position:absolute;inset:0;border-radius:24px;padding:1px;
  background:linear-gradient(135deg,rgba(0,184,255,.4),transparent 40%,transparent 60%,rgba(255,0,64,.3));
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);
  -webkit-mask-composite:xor;mask-composite:exclude;pointer-events:none;opacity:.7;
}

.tabs{display:flex;gap:8px;margin-bottom:26px;padding:5px;background:rgba(0,0,0,.28);
  border-radius:14px;border:1px solid var(--stroke);width:fit-content}
.tab{padding:10px 22px;border-radius:10px;border:none;cursor:pointer;background:transparent;
  color:var(--mut);font-weight:600;font-size:14px;font-family:inherit;letter-spacing:.3px;transition:.25s;}
.tab.active{background:linear-gradient(135deg,var(--m2),var(--m1));color:#fff;box-shadow:0 6px 20px rgba(0,102,255,.45);}
.tab:hover:not(.active){color:#fff}

.field{margin-bottom:18px}
.field label{display:block;font-size:12px;font-weight:600;letter-spacing:.6px;
  text-transform:uppercase;color:var(--mut);margin-bottom:8px;}
.input, .textarea{
  width:100%;padding:14px 16px;background:rgba(0,0,0,.32);
  border:1px solid var(--stroke);border-radius:12px;color:#fff;
  font-family:'JetBrains Mono',monospace;font-size:13.5px;transition:.22s;outline:none;
  backdrop-filter:blur(8px);
}
.textarea{min-height:110px;resize:vertical;line-height:1.55}
.input:focus,.textarea:focus{border-color:var(--m1);background:rgba(0,184,255,.06);
  box-shadow:0 0 0 4px rgba(0,184,255,.14);}
.input::placeholder,.textarea::placeholder{color:rgba(142,163,201,.5)}

.btn{
  width:100%;padding:16px;border-radius:14px;border:none;cursor:pointer;
  font-family:inherit;font-weight:700;font-size:15px;letter-spacing:.4px;
  background:linear-gradient(135deg,var(--m2) 0%,var(--m1) 100%);
  color:#fff;position:relative;overflow:hidden;
  box-shadow:0 12px 40px rgba(0,102,255,.35);
  transition:transform .18s,box-shadow .25s;
}
.btn:hover{transform:translateY(-1px);box-shadow:0 16px 50px rgba(0,102,255,.5)}
.btn:active{transform:translateY(0)}
.btn:disabled{opacity:.55;cursor:not-allowed;transform:none}

.result{margin-top:22px;display:none}
.result.show{display:block;animation:fadeIn .4s}
@keyframes fadeIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.result-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
.result-head h3{font-size:14px;font-weight:600;letter-spacing:.3px;color:var(--mut);text-transform:uppercase}
.copy-btn{padding:8px 16px;border-radius:9px;font-size:12px;font-weight:600;
  background:rgba(0,184,255,.15);border:1px solid rgba(0,184,255,.3);
  color:var(--m1);cursor:pointer;font-family:inherit;transition:.2s;}
.copy-btn:hover{background:rgba(0,184,255,.28)}
.result-box{
  background:rgba(0,0,0,.4);border:1px solid var(--stroke);border-radius:14px;padding:16px;
  font-family:'JetBrains Mono',monospace;font-size:12.5px;
  color:#a6ffb2;word-break:break-all;line-height:1.7;
  max-height:340px;overflow:auto;
}
.result-box.error{color:#ff7a94;border-color:rgba(255,0,64,.4);background:rgba(255,0,64,.06)}
.result-box::-webkit-scrollbar{width:8px}
.result-box::-webkit-scrollbar-track{background:transparent}
.result-box::-webkit-scrollbar-thumb{background:rgba(255,255,255,.15);border-radius:4px}

.spin{display:inline-block;width:16px;height:16px;margin-right:10px;
  border:2px solid rgba(255,255,255,.3);border-top-color:#fff;
  border-radius:50%;animation:rot .8s linear infinite;vertical-align:middle;}
@keyframes rot{to{transform:rotate(360deg)}}

.progress{display:none;margin-top:16px}
.progress.show{display:block}
.pbar{height:8px;background:rgba(0,0,0,.4);border-radius:5px;overflow:hidden;border:1px solid var(--stroke)}
.pbar>div{height:100%;width:0%;background:linear-gradient(90deg,var(--m2),var(--m1),var(--m3));
  border-radius:5px;transition:width .4s}
.pinfo{margin-top:8px;font-size:12px;color:var(--mut);text-align:center;font-family:'JetBrains Mono',monospace}

.meta{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-bottom:24px}
.stat{background:rgba(255,255,255,.03);border:1px solid var(--stroke);border-radius:16px;
  padding:18px;text-align:center;backdrop-filter:blur(14px);}
.stat b{display:block;font-size:22px;font-weight:800;
  background:linear-gradient(135deg,var(--m1),var(--m3));
  -webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.stat span{font-size:11px;color:var(--mut);letter-spacing:.8px;text-transform:uppercase;font-weight:600}

footer{text-align:center;color:var(--mut);font-size:12px;margin-top:40px;letter-spacing:.4px}
footer a{color:var(--m1);text-decoration:none}
</style>
</head>
<body>
<div class="orb orb-1"></div>
<div class="orb orb-2"></div>
<div class="orb orb-3"></div>

<div class="wrap">
  <div class="hero">
    <div class="trio"><i></i><i></i><i></i></div>
    <h1>ARAFAT JWT Generator</h1>
    <p>OB55 · Special Web · Only Guest Accounts</p>
  </div>

  <div class="meta">
    <div class="stat"><b>OB55</b><span>Release</span></div>
    <div class="stat"><b>10</b><span>Workers</span></div>
    <div class="stat"><b>Guest</b><span>Auth Mode</span></div>
    <div class="stat"><b>v5.1</b><span>Version</span></div>
  </div>

  <div class="glass">
    <div class="tabs">
      <button class="tab active" data-mode="single">Single</button>
      <button class="tab" data-mode="bulk">Bulk (max 10)</button>
    </div>

    <div id="singlePane">
      <div class="field">
        <label>UID</label>
        <input class="input" id="uid" placeholder="e.g. 1234567890"/>
      </div>
      <div class="field">
        <label>Password</label>
        <input class="input" id="pwd" type="password" placeholder="Account password"/>
      </div>
      <button class="btn" id="btnSingle">Generate Token</button>
    </div>

    <div id="bulkPane" style="display:none">
      <div class="field">
        <label>Accounts — uid:password, comma separated</label>
        <textarea class="textarea" id="list" placeholder="1234567890:password1, 0987654321:password2"></textarea>
      </div>
      <button class="btn" id="btnBulk">Generate Bulk Tokens</button>
      <div class="progress" id="prog">
        <div class="pbar"><div id="pfill"></div></div>
        <div class="pinfo" id="pinfo">Processing...</div>
      </div>
    </div>

    <div class="result" id="result">
      <div class="result-head">
        <h3 id="rTitle">Result</h3>
        <button class="copy-btn" onclick="copyResult()">📋 Copy</button>
      </div>
      <div class="result-box" id="rBox"></div>
    </div>
  </div>

  <footer>
    Powered by <a href="#">@arafatcodex</a> · OB55 · Glass Special Edition
  </footer>
</div>

<script>
/* ================== PROTECTION ================== */
document.addEventListener('contextmenu', e => e.preventDefault());
document.addEventListener('dragstart',  e => e.preventDefault());
document.addEventListener('selectstart', e => {
  const t = e.target;
  if (!(t.classList.contains('input') || t.classList.contains('textarea') || t.classList.contains('result-box'))) {
    e.preventDefault();
  }
});
document.addEventListener('keydown', e => {
  const k = e.key.toUpperCase();
  const blocked =
    e.key === 'F12' ||
    (e.ctrlKey && e.shiftKey && ['I','J','C','K'].includes(k)) ||
    (e.ctrlKey && k === 'U') ||
    (e.metaKey && e.altKey && ['I','J','C'].includes(k)); /* mac */
  if (blocked) { e.preventDefault(); e.stopPropagation(); return false; }
});
/* ================== END PROTECTION ================== */

let mode = 'single';
let lastResult = '';

document.querySelectorAll('.tab').forEach(t => t.onclick = () => {
  document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
  t.classList.add('active');
  mode = t.dataset.mode;
  document.getElementById('singlePane').style.display = mode === 'single' ? 'block' : 'none';
  document.getElementById('bulkPane').style.display   = mode === 'bulk'   ? 'block' : 'none';
  hideResult();
});

function showResult(text, isError = false, title = 'Result') {
  lastResult = text;
  const r = document.getElementById('result');
  const b = document.getElementById('rBox');
  document.getElementById('rTitle').textContent = title;
  b.classList.toggle('error', isError);
  b.textContent = text;
  r.classList.add('show');
}
function hideResult() { document.getElementById('result').classList.remove('show'); }

async function copyResult() {
  try { await navigator.clipboard.writeText(lastResult); }
  catch(e) {
    const el = document.getElementById('rBox');
    const range = document.createRange();
    range.selectNode(el); window.getSelection().removeAllRanges();
    window.getSelection().addRange(range);
    document.execCommand('copy');
  }
}

document.getElementById('btnSingle').onclick = async () => {
  const uid = document.getElementById('uid').value.trim();
  const pwd = document.getElementById('pwd').value.trim();
  if (!uid || !pwd) return showResult('Please fill both fields.', true, 'Validation');
  const btn = document.getElementById('btnSingle');
  btn.disabled = true; btn.innerHTML = '<span class="spin"></span>Generating...';
  try {
    const r = await fetch(`/web/token?uid=${encodeURIComponent(uid)}&password=${encodeURIComponent(pwd)}`);
    const data = await r.json();
    if (r.ok && data.token) showResult(JSON.stringify(data, null, 2), false, 'Token Generated');
    else                    showResult(JSON.stringify(data, null, 2), true, `Error ${r.status}`);
  } catch(e) {
    showResult('Network error: ' + e.message, true, 'Error');
  } finally {
    btn.disabled = false; btn.innerHTML = 'Generate Token';
  }
};

document.getElementById('btnBulk').onclick = async () => {
  const list = document.getElementById('list').value.trim();
  if (!list) return showResult('Please enter uid:password list.', true, 'Validation');
  const btn = document.getElementById('btnBulk');
  btn.disabled = true; btn.innerHTML = '<span class="spin"></span>Processing batch...';
  const prog = document.getElementById('prog');
  const fill = document.getElementById('pfill');
  const info = document.getElementById('pinfo');
  prog.classList.add('show'); fill.style.width = '20%';
  info.textContent = 'Submitting batch...';
  try {
    const r = await fetch(`/web/multi_token?list=${encodeURIComponent(list)}`);
    fill.style.width = '100%'; info.textContent = 'Completed ✔';
    const data = await r.json();
    if (r.ok) showResult(JSON.stringify(data, null, 2), false, 'Bulk Result');
    else      showResult(JSON.stringify(data, null, 2), true, `Error ${r.status}`);
  } catch(e) {
    showResult('Network error: ' + e.message, true, 'Error');
  } finally {
    setTimeout(() => prog.classList.remove('show'), 1500);
    btn.disabled = false; btn.innerHTML = 'Generate Bulk Tokens';
  }
};
</script>
</body>
</html>"""


# =============================================================
#  ENDPOINTS
# =============================================================
@app.get("/", response_class=HTMLResponse)
async def root_ui():
    return HTMLResponse(INDEX_HTML)


@app.get("/api")
async def api_info():
    return {
        "api": "ARAFAT JWT Generator API (OB55)",
        "credit": "@arafatcodex",
        "status": "running ✅",
        "release": FREEFIRE_VERSION,
        "version": "5.1",
        "patch": "2026-11-26",
        "auth_mode": "guest (platform 1) only",
        "token_format": "JWT + base64.sig (auto-detect)",
        "workers": MAX_WORKERS,
        "ui": "/  (ARAFAT glass special edition)",
        "endpoints": {
            "/": "ARAFAT Glass UI (no key needed)",
            "/web/token": "🔓 Single token (web, key hidden)",
            "/web/multi_token": "🔓 Bulk token (web, key hidden, max 10)",
            "/token": "🔒 Single token (API key required)",
            "/access": "🔒 Single access token (API key required)",
            "/major_login": "🔒 Full debug dump (API key required)",
            "/multi_jwt": "🔒 Bulk JWT with debug (API key required)",
            "/multi_access": "🔒 Bulk access (API key required)",
            "/multi_token": "🔒 Bulk JWT (API key required)",
            "/stats": "Runtime statistics",
            "/health": "Liveness probe",
        },
    }


@app.get("/health")
async def health():
    return {"status": "ok", "uptime": _uptime()}


@app.get("/stats")
async def stats():
    return {"uptime": _uptime(), "workers": MAX_WORKERS, "stats": STATS}


# ---- 🔓 WEB ROUTES (key hidden, server-side only) ----
@app.get("/web/token")
async def web_token(
    uid: str = Query(None),
    password: str = Query(None),
    access_token: str = Query(None),
    target: str = Query("jwt"),
    full: bool = Query(False),
):
    return await get_token(key=API_KEY, uid=uid, password=password,
                           access_token=access_token, target=target, full=full)


@app.get("/web/multi_token")
async def web_multi_token(list: str = Query(..., description="Comma-separated uid:password pairs")):
    return await multi_token(key=API_KEY, list=list)


# ---- 🔒 PROTECTED API ROUTES ----
@app.get("/token")
async def get_token(
    key: str = Query(...),
    uid: str = Query(None),
    password: str = Query(None),
    access_token: str = Query(None),
    target: str = Query("jwt"),
    full: bool = Query(False),
):
    start_time = time.time()
    if key != API_KEY: raise HTTPException(401, "Invalid API Key")

    if access_token:
        log_step("inspect_token", f"{access_token[:14]}…")
        uid_found, name, region = await get_name_region_from_reward(access_token)
        if not uid_found: raise HTTPException(400, "Invalid access_token")
        log_step("inspect_token", f"uid={C.BCYN}{uid_found}{C.R} name={C.BWHT}{name}{C.R} region={C.BWHT}{region}{C.R}")
        open_id = await get_openid_from_shop2game(uid_found)
        if not open_id: raise HTTPException(400, "OpenID fetch failed")
        log_step("open_id", f"{C.BCYN}{open_id[:20]}…{C.R}")
        if not full:
            token = await get_token_light(access_token, open_id)
            if not token: raise HTTPException(500, "Token generation failed")
            rt = round(time.time() - start_time, 4)
            resp = {"status": "success", "token": token, "uid": uid_found,
                    "open_id": open_id, "region": region, "response_time": rt,
                    "token_format": "jwt" if token.startswith("eyJ") else "base64.sig"}
            if target == "both": resp["access_token"] = access_token
            return resp
        info = await perform_major_login(access_token, open_id, full_dump=True)
        if not info.get("token"):
            raise HTTPException(500, detail={"message": "Token generation failed",
                                             "attempts": info.get("all_platforms_attempted")})
        rt = round(time.time() - start_time, 4)
        resp = {"status": "success", "token": info["token"], "uid": uid_found,
                "open_id": open_id, "region": region, "response_time": rt,
                "major_login": info}
        if target == "both": resp["access_token"] = access_token
        return resp

    elif uid and password:
        acc_token, open_id = await perform_guest_login(uid, password)
        if not acc_token: raise HTTPException(401, "Guest login failed")
        if target == "access":
            return {"status": "success", "access_token": acc_token, "open_id": open_id,
                    "response_time": round(time.time() - start_time, 4)}
        if not full:
            token = await get_token_light(acc_token, open_id)
            if not token: raise HTTPException(500, "Token generation failed")
            rt = round(time.time() - start_time, 4)
            resp = {"status": "success", "token": token, "uid": uid,
                    "open_id": open_id, "response_time": rt,
                    "token_format": "jwt" if token.startswith("eyJ") else "base64.sig"}
            if target == "both": resp["access_token"] = acc_token
            return resp
        info = await perform_major_login(acc_token, open_id, full_dump=True)
        if not info.get("token"):
            raise HTTPException(500, detail={"message": "Token generation failed",
                                             "attempts": info.get("all_platforms_attempted")})
        rt = round(time.time() - start_time, 4)
        resp = {"status": "success", "token": info["token"], "uid": uid,
                "open_id": open_id, "response_time": rt, "major_login": info}
        if target == "both": resp["access_token"] = acc_token
        return resp

    raise HTTPException(400, "Provide access_token or uid+password")


@app.get("/access")
async def get_access(key: str = Query(...), uid: str = Query(...), password: str = Query(...)):
    start_time = time.time()
    if key != API_KEY: raise HTTPException(401, "Invalid API Key")
    acc_token, open_id = await perform_guest_login(uid, password)
    if not acc_token: raise HTTPException(401, "Guest login failed")
    return {"status": "success", "access_token": acc_token, "open_id": open_id,
            "uid": uid, "response_time": round(time.time() - start_time, 4)}


@app.get("/major_login")
async def major_login_full(
    key: str = Query(...),
    uid: str = Query(None),
    password: str = Query(None),
    access_token: str = Query(None),
):
    start_time = time.time()
    if key != API_KEY: raise HTTPException(401, "Invalid API Key")
    result = {"status": "pending", "input": {}, "guest_login": None,
              "reward_lookup": None, "major_login": None, "response_time": None}
    acc_token = open_id = None
    if access_token:
        result["input"] = {"mode": "access_token"}
        uid_found, name, region = await get_name_region_from_reward(access_token)
        if not uid_found: raise HTTPException(400, "Invalid access_token")
        result["reward_lookup"] = {"uid": uid_found, "name": name, "region": region}
        open_id = await get_openid_from_shop2game(uid_found)
        if not open_id: raise HTTPException(400, "OpenID fetch failed")
        acc_token = access_token
        result["guest_login"] = {"open_id": open_id, "uid": uid_found, "source": "provided access_token"}
    elif uid and password:
        result["input"] = {"mode": "guest_login", "uid": uid}
        acc_token, open_id = await perform_guest_login(uid, password)
        if not acc_token: raise HTTPException(401, "Guest login failed")
        result["guest_login"] = {"uid": uid, "open_id": open_id, "access_token": acc_token}
    else:
        raise HTTPException(400, "Provide access_token OR uid+password")

    info = await perform_major_login(acc_token, open_id, full_dump=True)
    block = {"winning_platform": info.get("platform_type"),
             "device_fingerprint": info.get("device"),
             "request": info.get("request"), "response": info.get("response"),
             "error": info.get("error"),
             "all_platforms_attempted": info.get("all_platforms_attempted")}
    if not info.get("token"):
        result["status"] = "error"; result["major_login"] = block
        result["response_time"] = round(time.time() - start_time, 4)
        raise HTTPException(500, detail=result)
    result["status"] = "success"; result["token"] = info["token"]
    result["major_login"] = block
    result["response_time"] = round(time.time() - start_time, 4)
    return result


def _multi_block(info):
    if not info: return None
    return {"winning_platform": info.get("platform_type"),
            "device_fingerprint": info.get("device"),
            "request": info.get("request"), "response": info.get("response"),
            "error": info.get("error"),
            "all_platforms_attempted": info.get("all_platforms_attempted")}


def _progress(done, total, status):
    pct = done / total * 100 if total else 100
    bar_len = 22
    filled = int(bar_len * done / total) if total else bar_len
    bar = "█" * filled + "░" * (bar_len - filled)
    col = C.BGRN if status == "success" else C.BRED
    print(f"    {C.D}{C.CYN}┃{C.R} {C.BCYN}[{bar}]{C.R} "
          f"{C.BWHT}{done:>2}/{total:<2}{C.R} "
          f"{col}{status:<8}{C.R} {C.D}{pct:5.1f}%{C.R}")


@app.get("/multi_jwt")
async def multi_jwt(key: str = Query(...), list: str = Query(...), raw: bool = Query(True)):
    if key != API_KEY: raise HTTPException(401, "Invalid API Key")
    items = _parse_list(list)
    log_info(f"batch {C.BMAG}/multi_jwt{C.R} — {C.BWHT}{len(items)}{C.R} account(s)")
    start = time.time(); lock = asyncio.Lock(); completed = 0

    async def process(item):
        nonlocal completed
        try: uid, password = item.split(":", 1)
        except ValueError:
            async with lock: completed += 1; _progress(completed, len(items), "invalid")
            return {"uid": item, "status": "error", "message": "Invalid format"}
        last_err = "Unknown error"
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                acc_token, open_id = await perform_guest_login(uid, password)
                if not acc_token:
                    last_err = "Login failed"
                    if attempt < MAX_RETRIES: await asyncio.sleep(RETRY_DELAY)
                    continue
                info = await perform_major_login(acc_token, open_id, full_dump=True)
                if not info.get("token"):
                    last_err = "Token failed"
                    if attempt < MAX_RETRIES: await asyncio.sleep(RETRY_DELAY)
                    continue
                block = _multi_block(info)
                if not raw and block:
                    if block.get("request"):
                        block["request"].pop("plaintext_hex", None)
                        block["request"].pop("encrypted_hex", None)
                        block["request"].pop("encrypted_base64", None)
                    if block.get("response"):
                        block["response"].pop("content_hex", None)
                        block["response"].pop("content_base64", None)
                async with lock: completed += 1; _progress(completed, len(items), "success")
                return {"uid": uid, "status": "success",
                        "data": {"token": info["token"], "major_login": block}}
            except Exception as e:
                last_err = str(e)
                if attempt < MAX_RETRIES: await asyncio.sleep(RETRY_DELAY)
        async with lock: completed += 1; _progress(completed, len(items), "error")
        return {"uid": uid, "status": "error", "message": last_err}

    results = await asyncio.gather(*[process(i) for i in items])
    elapsed = round(time.time() - start, 4)
    log_success(f"batch /multi_jwt done in {C.B}{elapsed}s{C.R}")
    return {"total_processed": len(results), "total_response_time": elapsed, "results": results}


@app.get("/multi_access")
async def multi_access(key: str = Query(...), list: str = Query(...), raw: bool = Query(True)):
    if key != API_KEY: raise HTTPException(401, "Invalid API Key")
    items = _parse_list(list)
    log_info(f"batch {C.BMAG}/multi_access{C.R} — {C.BWHT}{len(items)}{C.R} account(s)")
    start = time.time(); lock = asyncio.Lock(); completed = 0

    async def process(item):
        nonlocal completed
        try: uid, password = item.split(":", 1)
        except ValueError:
            async with lock: completed += 1; _progress(completed, len(items), "invalid")
            return {"uid": item, "status": "error", "message": "Invalid format"}
        last_err = "Unknown error"
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                acc_token, open_id = await perform_guest_login(uid, password)
                if acc_token:
                    async with lock: completed += 1; _progress(completed, len(items), "success")
                    return {"uid": uid, "status": "success",
                            "data": {"access_token": acc_token, "open_id": open_id}}
                last_err = "Login failed"
            except Exception as e: last_err = str(e)
            if attempt < MAX_RETRIES: await asyncio.sleep(RETRY_DELAY)
        async with lock: completed += 1; _progress(completed, len(items), "error")
        return {"uid": uid, "status": "error", "message": last_err}

    results = await asyncio.gather(*[process(i) for i in items])
    elapsed = round(time.time() - start, 4)
    log_success(f"batch /multi_access done in {C.B}{elapsed}s{C.R}")
    return {"total_processed": len(results), "total_response_time": elapsed, "results": results}


async def process_account_with_retry(uid: str, password: str):
    last_err = "Unknown error"
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            acc_token, open_id = await perform_guest_login(uid, password)
            if not acc_token:
                last_err = "Login failed"
                if attempt < MAX_RETRIES: await asyncio.sleep(RETRY_DELAY)
                continue
            token = await get_token_light(acc_token, open_id)
            if not token:
                last_err = "Token failed"
                if attempt < MAX_RETRIES: await asyncio.sleep(RETRY_DELAY)
                continue
            return {"uid": uid, "status": "success", "token": token}
        except Exception as e:
            last_err = str(e)
            if attempt < MAX_RETRIES: await asyncio.sleep(RETRY_DELAY)
    return {"uid": uid, "status": "error", "message": last_err}


@app.get("/multi_token")
async def multi_token(key: str = Query(...), list: str = Query(..., description="Comma-separated uid:password pairs")):
    if key != API_KEY: raise HTTPException(401, "Invalid API Key")
    items = _parse_list(list)
    log_info(f"batch {C.BMAG}/multi_token{C.R} — {C.BWHT}{len(items)}{C.R} account(s), "
             f"{C.BWHT}{MAX_WORKERS}{C.R} workers, {C.BWHT}{MAX_RETRIES}{C.R} retries")
    start = time.time(); lock = asyncio.Lock(); completed = 0

    async def process(item):
        nonlocal completed
        try: uid, password = item.split(":", 1)
        except ValueError:
            async with lock: completed += 1; _progress(completed, len(items), "invalid")
            return {"uid": item, "status": "error", "message": "Invalid format (use uid:password)"}
        r = await process_account_with_retry(uid, password)
        async with lock: completed += 1; _progress(completed, len(items), r["status"])
        return r

    results = await asyncio.gather(*[process(i) for i in items])
    elapsed = time.time() - start
    ok = sum(1 for r in results if r["status"] == "success")
    log_success(f"batch /multi_token done — {C.BWHT}{ok}/{len(results)}{C.R} in {C.B}{elapsed:.2f}s{C.R}")
    return {"total_processed": len(results), "total_response_time": f"{elapsed:.4f} seconds",
            "workers": MAX_WORKERS, "results": results}


# =============================================================
#  STARTUP / SHUTDOWN
# =============================================================
@app.on_event("startup")
async def _startup():
    banner()
    log_info(f"release  : {C.BWHT}{FREEFIRE_VERSION}{C.R}")
    log_info(f"version  : {C.BWHT}5.1{C.R}")
    log_info(f"workers  : {C.BWHT}{MAX_WORKERS}{C.R}")
    log_info(f"token fmt: {C.BWHT}JWT + base64.sig (auto-detect, field-8 aware){C.R}")
    log_info(f"platform : {C.BWHT}guest (platform {PLATFORM_FAST}) — single path{C.R}")
    log_info(f"retries  : {C.BWHT}{MAX_RETRIES} × {RETRY_DELAY}s{C.R}")
    log_success(f"server ready — open {C.BCYN}http://localhost:{os.environ.get('PORT', 5590)}/{C.R} for the Glass UI (no key needed)")
    print()


@app.on_event("shutdown")
async def _shutdown():
    await client.aclose()
    print()
    log_info(f"shutdown after {C.BWHT}{_uptime()}{C.R}")
    log_info(f"  http={STATS['http_requests']}  err={STATS['http_errors']}  "
             f"login={STATS['logins_ok']}/{STATS['logins_ok']+STATS['logins_fail']}  "
             f"token={STATS['tokens_ok']}/{STATS['tokens_ok']+STATS['tokens_fail']}")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5590))
    try:
        uvicorn.run(app, host="0.0.0.0", port=port, reload=False, log_level="warning")
    except KeyboardInterrupt:
        print(); log_warn("interrupted by user")