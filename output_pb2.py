# -*- coding: utf-8 -*-
# output_pb2.py — MajorLoginRes protobuf for OB55
# SRC BY: @minister_69 | CHANNEL: @minister_6T9 | LIKE GROUP: @minister_likes

from google.protobuf import descriptor_pb2 as _dpb
from google.protobuf import descriptor_pool as _pool
from google.protobuf import symbol_database as _symdb
from google.protobuf import descriptor as _d
from google.protobuf.internal import builder as _b

_sym_db = _symdb.Default()

_fdp = _dpb.FileDescriptorProto()
_fdp.name = "output.proto"
_fdp.package = ""
_fdp.syntax = "proto3"

# ============ MajorLoginRes ============
_M = _fdp.message_type.add()
_M.name = "MajorLoginRes"

def _f(msg, name, num, ftype, tname=""):
    fd = msg.field.add()
    fd.name = name
    fd.number = num
    fd.label = 1
    fd.type = ftype
    if tname:
        fd.type_name = tname

_f(_M, "account_id", 1, 3)
_f(_M, "lock_region", 2, 9)
_f(_M, "noti_region", 3, 9)
_f(_M, "ip_region", 4, 9)
_f(_M, "agora_environment", 5, 9)
_f(_M, "new_active_region", 6, 9)
_f(_M, "token", 8, 9)
_f(_M, "ttl", 9, 5)
_f(_M, "server_url", 10, 9)
_f(_M, "emulator_score", 12, 3)
_f(_M, "blacklist", 13, 11, ".MajorLoginRes.BlacklistInfoRes")#minister_69
_f(_M, "queue_info", 15, 11, ".MajorLoginRes.LoginQueueInfo")
_f(_M, "tp_url", 16, 9)
_f(_M, "app_server_id", 17, 3)
_f(_M, "ano_url", 18, 9)
_f(_M, "ip_city", 19, 9)
_f(_M, "ip_subdivision", 20, 9)
_f(_M, "kts", 21, 3)
_f(_M, "ak", 22, 12)
_f(_M, "aiv", 23, 12)
_f(_M, "tp_url_2", 24, 9)
_f(_M, "aux", 25, 11, ".MajorLoginRes.AuxInfo")
_f(_M, "auth", 27, 12)

_bl = _M.nested_type.add()
_bl.name = "BlacklistInfoRes"
_f(_bl, "ban_reason", 1, 5)
_f(_bl, "expire_duration", 2, 3)
_f(_bl, "ban_time", 3, 3)

_q = _M.nested_type.add()
_q.name = "LoginQueueInfo"
_f(_q, "allow", 1, 8)
_f(_q, "queue_position", 2, 3)
_f(_q, "need_wait_secs", 3, 3)
_f(_q, "queue_is_full", 4, 8)

_a = _M.nested_type.add()
_a.name = "AuxInfo"
_f(_a, "region", 1, 9)
_f(_a, "f2", 2, 5)
_f(_a, "f3", 3, 5)
_f(_a, "f4", 4, 5)
_f(_a, "f5", 5, 5)
_f(_a, "f6", 6, 5)
_f(_a, "f7", 7, 5)

# ============ Garena_420 (backward compat) ============
_G = _fdp.message_type.add()
_G.name = "Garena_420"
_f(_G, "account_id", 1, 3)
_f(_G, "region", 2, 9)
_f(_G, "place", 3, 9)
_f(_G, "location", 4, 9)
_f(_G, "status", 5, 9)
_f(_G, "token", 8, 9)
_f(_G, "id", 9, 5)#minister_69
_f(_G, "api", 10, 9)
_f(_G, "number", 12, 5)
_f(_G, "area", 16, 9)
_f(_G, "main_area", 18, 9)
_f(_G, "city", 19, 9)
_f(_G, "name", 20, 9)
_f(_G, "timestamp", 21, 3)
_f(_G, "binary", 22, 12)
_f(_G, "binary_data", 23, 12)

DESCRIPTOR = _pool.Default().AddSerializedFile(_fdp.SerializeToString())

_g = globals()
_b.BuildMessageAndEnumDescriptors(DESCRIPTOR, _g)
_b.BuildTopDescriptorsAndMessages(DESCRIPTOR, 'output_pb2', _g)

if not _d._USE_C_DESCRIPTORS:
    DESCRIPTOR._loaded_options = None

# SRC BY: @minister_69 | CHANNEL: @minister_6T9 | LIKE GROUP: @minister_likes