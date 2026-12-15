"""Read-only verification. Python 3.9+, standard library only. No wallpaper code is run."""
import argparse
import hashlib
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
MANIFESTS = {
    "steam": ("audit/Steam_SHA256SUMS.txt", "181b395114f61945792cc0520d66ab3d8c3b4d9bb3260d4c1d699daf616143ac"),
    "local": ("SHA256SUMS.txt", "41ce36a1b63a458c68c9654b1a211d65ed66dd3df380fa0b5754d564586eb262"),
}
RUNTIME = {"art.js", "index.html", "scene.js", "terminal.js", "player.js", "project.json"}


def expected(mode):
    filename, pinned = MANIFESTS[mode]
    data = (HERE / filename).read_bytes()
    if hashlib.sha256(data).hexdigest() != pinned:
        raise ValueError("Unexpected checklist bytes. Check source and line endings.")
    out = {}
    for line in data.decode("ascii").splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  ([a-z]+\.[a-z]+)", line)
        if match is None or match[2] in out:
            raise ValueError("Malformed checklist")
        out[match[2]] = match[1]
    preview = "preview.gif" if mode == "steam" else "preview.png"
    if set(out) != RUNTIME | {preview}:
        raise ValueError("Unexpected checklist contents")
    return out


def linked(st):
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(131072), b""):
            result.update(block)
    return result.hexdigest()


def verify(folder, mode):
    root = folder.absolute()
    info = root.lstat()
    if linked(info) or not stat.S_ISDIR(info.st_mode):
        raise ValueError("Select an ordinary directory, not a link or reparse point.")
    want = expected(mode)
    seen = set()
    good = 0
    # Both audited releases are flat. Flag every subfolder without following it.
    for item in sorted(root.iterdir(), key=lambda p: p.name):
        name = item.name
        seen.add(name)
        info = item.lstat()
        if linked(info) or not stat.S_ISREG(info.st_mode):
            print("UNEXPECTED TYPE", ascii(name))
        elif name not in want:
            print("EXTRA", ascii(name))
        else:
            actual = digest(item)
            if actual == want[name]:
                good += 1
                print("OK", name, actual)
            else:
                print("CHANGED", name, actual, "expected", want[name])
    for name in sorted(set(want) - seen):
        print("MISSING", name)
    ok = seen == set(want) and good == len(want)
    print("PASS" if ok else "FAIL", mode, f"{good}/{len(want)} matching files")
    return 0 if ok else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Folder containing the wallpaper index.html")
    parser.add_argument("--local", action="store_true", help="Check the author's V1.0.1 build instead of Steam")
    args = parser.parse_args()
    try:
        return verify(args.folder, "local" if args.local else "steam")
    except (ValueError, OSError) as error:
        print("ERROR", error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

