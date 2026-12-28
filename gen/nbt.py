"""Minimal NBT writer/reader (stdlib only) for Minecraft structure templates.

Value model used by the writer:
  int        -> TAG_Int
  str        -> TAG_String
  dict       -> TAG_Compound
  list       -> TAG_List (element type inferred from first element; empty -> TAG_End list)
Wrapper classes below force other tag types when needed.
"""
import gzip
import struct
import io

TAG_END, TAG_BYTE, TAG_SHORT, TAG_INT, TAG_LONG = 0, 1, 2, 3, 4
TAG_FLOAT, TAG_DOUBLE, TAG_BYTE_ARRAY, TAG_STRING = 5, 6, 7, 8
TAG_LIST, TAG_COMPOUND, TAG_INT_ARRAY, TAG_LONG_ARRAY = 9, 10, 11, 12


class Byte(int):
    pass


class IntArray(list):
    pass


def _tag_type(v):
    if isinstance(v, Byte):
        return TAG_BYTE
    if isinstance(v, bool):
        return TAG_BYTE
    if isinstance(v, int):
        return TAG_INT
    if isinstance(v, str):
        return TAG_STRING
    if isinstance(v, dict):
        return TAG_COMPOUND
    if isinstance(v, IntArray):
        return TAG_INT_ARRAY
    if isinstance(v, list):
        return TAG_LIST
    raise TypeError(f"unsupported NBT value: {v!r}")


def _write_payload(out, v, ttype):
    if ttype == TAG_BYTE:
        out.write(struct.pack(">b", int(v)))
    elif ttype == TAG_INT:
        out.write(struct.pack(">i", v))
    elif ttype == TAG_STRING:
        raw = v.encode("utf-8")
        out.write(struct.pack(">H", len(raw)))
        out.write(raw)
    elif ttype == TAG_COMPOUND:
        for name, val in v.items():
            vt = _tag_type(val)
            out.write(struct.pack(">b", vt))
            raw = name.encode("utf-8")
            out.write(struct.pack(">H", len(raw)))
            out.write(raw)
            _write_payload(out, val, vt)
        out.write(b"\x00")
    elif ttype == TAG_LIST:
        et = _tag_type(v[0]) if v else TAG_END
        out.write(struct.pack(">bi", et, len(v)))
        for item in v:
            _write_payload(out, item, et)
    elif ttype == TAG_INT_ARRAY:
        out.write(struct.pack(">i", len(v)))
        for item in v:
            out.write(struct.pack(">i", item))
    else:
        raise TypeError(f"unsupported tag type {ttype}")


def write_nbt(path, root: dict):
    buf = io.BytesIO()
    buf.write(struct.pack(">bH", TAG_COMPOUND, 0))  # root: unnamed compound
    _write_payload(buf, root, TAG_COMPOUND)
    with open(path, "wb") as f:
        f.write(gzip.compress(buf.getvalue(), mtime=0))


# ---- reader (for validation) ----

_SHORT, _INT, _LONG = struct.Struct(">H").unpack_from, struct.Struct(">i").unpack_from, struct.Struct(">q").unpack_from


def _read_payload(d, i, ttype):
    """(value, next offset). Works on the whole decompressed file, one field at a time from a stream took most of a build."""
    if ttype == TAG_INT:
        return _INT(d, i)[0], i + 4
    if ttype == TAG_STRING:
        n = _SHORT(d, i)[0]
        return d[i + 2:i + 2 + n].decode("utf-8"), i + 2 + n
    if ttype == TAG_COMPOUND:
        out = {}
        while True:
            t = d[i]
            i += 1
            if t == TAG_END:
                return out, i
            n = _SHORT(d, i)[0]
            name = d[i + 2:i + 2 + n].decode("utf-8")
            out[name], i = _read_payload(d, i + 2 + n, t)
    if ttype == TAG_LIST:
        et, n = d[i], _INT(d, i + 1)[0]
        i += 5
        if et == TAG_INT:
            return list(struct.unpack_from(f">{n}i", d, i)), i + 4 * n
        out = []
        for _ in range(n):
            v, i = _read_payload(d, i, et)
            out.append(v)
        return out, i
    if ttype == TAG_BYTE:
        return struct.unpack_from(">b", d, i)[0], i + 1
    if ttype == TAG_SHORT:
        return struct.unpack_from(">h", d, i)[0], i + 2
    if ttype == TAG_LONG:
        return _LONG(d, i)[0], i + 8
    if ttype == TAG_FLOAT:
        return struct.unpack_from(">f", d, i)[0], i + 4
    if ttype == TAG_DOUBLE:
        return struct.unpack_from(">d", d, i)[0], i + 8
    if ttype in (TAG_BYTE_ARRAY, TAG_INT_ARRAY, TAG_LONG_ARRAY):
        n, i = _INT(d, i)[0], i + 4
        size, fmt = {TAG_BYTE_ARRAY: (1, "B"), TAG_INT_ARRAY: (4, "i"), TAG_LONG_ARRAY: (8, "q")}[ttype]
        return list(struct.unpack_from(f">{n}{fmt}", d, i)), i + size * n
    raise ValueError(f"bad tag type {ttype}")


def read_nbt(path):
    with gzip.open(path, "rb") as f:
        d = f.read()
    assert d[0] == TAG_COMPOUND, "root must be compound"
    return _read_payload(d, 3 + _SHORT(d, 1)[0], TAG_COMPOUND)[0]
