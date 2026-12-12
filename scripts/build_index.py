#!/usr/bin/env python3
"""Scan ipks/ and regenerate packages.json plus the package table in README.md.

IPK files are `ar` archives holding control.tar.* and data.tar.*. We read the
control file (Package/Version/Description) and, when present, an appinfo.json
(id/title/version) from the data archive. Falls back to the filename.
Standard library only.
"""
import hashlib
import io
import json
import re
import tarfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IPK_DIR = ROOT / "ipks"
START, END = "<!-- PACKAGES:START -->", "<!-- PACKAGES:END -->"


def ar_members(blob):
    if blob[:8] != b"!<arch>\n":
        return
    pos = 8
    while pos + 60 <= len(blob):
        hdr = blob[pos:pos + 60]
        name = hdr[:16].decode("ascii", "replace").strip().rstrip("/")
        size = int(hdr[48:58].decode().strip() or 0)
        pos += 60
        yield name, blob[pos:pos + size]
        pos += size + (size % 2)


def open_tar(data):
    return tarfile.open(fileobj=io.BytesIO(data), mode="r:*")


def parse_control(text):
    out, key = {}, None
    for line in text.splitlines():
        if line[:1] in (" ", "\t") and key:
            out[key] += "\n" + line.strip()
        elif ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            out[key] = val.strip()
    return out


def read_ipk(path):
    blob = path.read_bytes()
    info = {}
    for name, data in ar_members(blob):
        try:
            if name.startswith("control.tar"):
                with open_tar(data) as tf:
                    for m in tf.getmembers():
                        if m.name.lstrip("./") == "control":
                            info["control"] = parse_control(
                                tf.extractfile(m).read().decode("utf-8", "replace"))
            elif name.startswith("data.tar"):
                with open_tar(data) as tf:
                    for m in tf.getmembers():
                        if m.name.endswith("appinfo.json") and m.isfile():
                            info["appinfo"] = json.loads(
                                tf.extractfile(m).read().decode("utf-8", "replace"))
                            break
        except Exception as e:  # keep going on odd archives
            print(f"  warn: {path.name}: {name}: {e}")
    return blob, info


def fallback_name(stem):
    m = re.match(r"^(.*?)[_-]v?(\d[\w.+~-]*?)(?:_[a-z0-9]+)?$", stem)
    return (m.group(1), m.group(2)) if m else (stem, "")


def main():
    packages = []
    for path in sorted(IPK_DIR.rglob("*.ipk")):
        print("indexing", path.relative_to(ROOT))
        blob, info = read_ipk(path)
        ctl, app = info.get("control", {}), info.get("appinfo", {})
        fb_name, fb_ver = fallback_name(path.stem)
        packages.append({
            "file": path.relative_to(ROOT).as_posix(),
            "id": app.get("id") or ctl.get("Package") or fb_name,
            "title": app.get("title") or ctl.get("Package") or fb_name,
            "version": app.get("version") or ctl.get("Version") or fb_ver,
            "description": (ctl.get("Description") or "").split("\n")[0],
            "architecture": ctl.get("Architecture", ""),
            "size": len(blob),
            "sha256": hashlib.sha256(blob).hexdigest(),
        })

    (ROOT / "packages.json").write_text(json.dumps({
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(packages),
        "packages": packages,
    }, indent=2) + "\n")

    rows = ["| Package | Version | Size | Download |", "|---|---|---|---|"]
    for p in packages:
        kb = f"{p['size'] / 1024:.1f} KB"
        rows.append(f"| **{p['title']}** `{p['id']}` | {p['version']} | {kb} | "
                    f"[{Path(p['file']).name}]({p['file']}) |")
    if not packages:
        rows.append("| _none yet_ | | | |")
    table = f"{START}\n" + "\n".join(rows) + f"\n{END}"

    readme = ROOT / "README.md"
    text = readme.read_text()
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: table,
                 text, flags=re.S)
    readme.write_text(new)
    print(f"done: {len(packages)} package(s)")


if __name__ == "__main__":
    main()
