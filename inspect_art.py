"""Inspect the V1.0.1 art payload without evaluating any JavaScript. Standard library only."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import struct
import zlib


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def numbers(value):
    if isinstance(value, dict):
        return sum(numbers(v) for v in value.values())
    if isinstance(value, list):
        return sum(numbers(v) for v in value)
    require(type(value) is int, "Unexpected non-integer")
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="Path to the subscribed art.js")
    source = parser.parse_args().file
    require(source.stat().st_size == 1447787, "Not the audited file size")
    raw = source.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == "4c0fa405bc5dfc333bcdaa3ab8ec5634f8e856508b25747800067ca118509393",
            "Not the audited V1.0.1 digest")
    head = b"window.HarborArt="
    art = json.loads(raw[len(head):-3].decode("ascii"))
    encoded = json.dumps(art, separators=(",", ":")).encode("ascii")
    require(raw == head + encoded + b";\r\n", "Unexpected text outside the assignment")
    uri = art.pop("image")
    fields = "w h cels project glass beads water city clear prism lamp".split()
    require(sorted(art) == sorted(fields) and numbers(art) == 48413, "Unexpected data shape")
    prefix = "data:image/png;base64,"
    png = base64.b64decode(uri[len(prefix):], validate=True)
    require(prefix + base64.b64encode(png).decode("ascii") == uri, "Bad data URL")
    require(png[:8] == b"\x89PNG\r\n\x1a\n", "Bad PNG signature")
    pos = 8
    chunks = []
    while pos < len(png):
        size, name = struct.unpack_from(">I4s", png, pos)
        end = pos + 8 + size
        crc = struct.unpack_from(">I", png, end)[0]
        require(crc == zlib.crc32(png[pos+4:end]), "Bad chunk CRC")
        chunks.append(name)
        pos = end + 4
        if name == b"IEND":
            break
    require(chunks == [b"IHDR"] + [b"IDAT"] * 13 + [b"IEND"] and pos == len(png), "Unexpected PNG layout")
    require(struct.unpack_from(">II", png, 16) == (960, 861), "Wrong atlas size")
    print("PASS  Single JSON assignment, 48413 integers, one PNG atlas")
    print("PNG SHA-256", hashlib.sha256(png).hexdigest())
    for group, (_, _, width, height, count, offset) in art["cels"].items():
        print(group, width, height, count, "frames at", offset)


if __name__ == "__main__":
    main()

