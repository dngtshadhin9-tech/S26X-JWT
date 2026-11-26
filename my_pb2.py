# -*- coding: utf-8 -*-
# my_pb2.py — GameData protobuf for Free Fire MajorLogin (OB55)
# SRC BY: @minister_69 | CHANNEL: @minister_6T9 | LIKE GROUP: @minister_likes

from google.protobuf import descriptor_pb2 as _dpb
from google.protobuf import descriptor_pool as _pool
from google.protobuf import symbol_database as _symdb
from google.protobuf import descriptor as _d
from google.protobuf.internal import builder as _b

_sym_db = _symdb.Default()

_fdp = _dpb.FileDescriptorProto()
_fdp.name = "my.proto"
_fdp.package = ""
_fdp.syntax = "proto3"

_M = _fdp.message_type.add()
_M.name = "GameData"

def _f(name, num, ftype):
    fd = _M.field.add()
    fd.name = name
    fd.number = num
    fd.label = 1
    fd.type = ftype

# 5=INT32, 3=INT64, 9=STRING, 12=BYTES
_f("timestamp", 3, 9)
_f("game_name", 4, 9)
_f("game_version", 5, 5)
_f("version_code", 7, 9)
_f("os_info", 8, 9)
_f("device_type", 9, 9)
_f("network_provider", 10, 9)
_f("connection_type", 11, 9)
_f("screen_width", 12, 5)
_f("screen_height", 13, 5)
_f("dpi", 14, 9)#minister_69
_f("cpu_info", 15, 9)
_f("total_ram", 16, 5)
_f("gpu_name", 17, 9)
_f("gpu_version", 18, 9)
_f("user_id", 19, 9)
_f("ip_address", 20, 9)
_f("language", 21, 9)
_f("open_id", 22, 9)
_f("platform_type", 23, 5)
_f("device_form_factor", 24, 9)
_f("device_model", 25, 9)
_f("region", 26, 9)
_f("access_token", 29, 9)
_f("using_version", 30, 5)
_f("secondary_network_provider", 41, 9)
_f("secondary_connection_type", 42, 9)
_f("signature_md5", 57, 9)
_f("field_60", 60, 5)
_f("field_61", 61, 5)
_f("field_62", 62, 5)
_f("field_63", 63, 5)
_f("field_64", 64, 5)
_f("field_65", 65, 5)
_f("field_66", 66, 5)
_f("field_67", 67, 5)
_f("field_70", 70, 5)
_f("field_73", 73, 5)
_f("library_path", 74, 9)
_f("field_76", 76, 5)
_f("apk_info", 77, 9)
_f("field_78", 78, 5)
_f("field_79", 79, 5)
_f("os_architecture", 81, 9)
_f("client_version_code", 83, 9)
_f("field_85", 85, 5)
_f("graphics_backend", 86, 9)
_f("max_texture_units", 87, 5)
_f("rendering_api", 88, 5)
_f("encoded_field_89", 89, 9)
_f("field_92", 92, 5)#minister_69
_f("release_channel", 93, 9)
_f("device_token", 94, 9)
_f("total_storage", 95, 5)
_f("field_96", 96, 9)
_f("field_97", 97, 5)
_f("field_98", 98, 5)
_f("field_99", 99, 9)
_f("field_100", 100, 9)
_f("field_102", 102, 9)
_f("field_104", 104, 5)
_f("field_105", 105, 5)
_f("field_106", 106, 9)
_f("vercfg_sign", 107, 9)

DESCRIPTOR = _pool.Default().AddSerializedFile(_fdp.SerializeToString())

_g = globals()
_b.BuildMessageAndEnumDescriptors(DESCRIPTOR, _g)
_b.BuildTopDescriptorsAndMessages(DESCRIPTOR, 'my_pb2', _g)

if not _d._USE_C_DESCRIPTORS:
    DESCRIPTOR._loaded_options = None

# SRC BY: @minister_69 | CHANNEL: @minister_6T9