#!/usr/bin/env python3
"""Scan ipks/ and write packages.json at the repo root."""
import hashlib, io, json, os, sys, tarfile, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IPK_DIR = os.path.join(ROOT, "ipks")
OWNER_REPO = os.environ.get("GITHUB_REPOSITORY", "MrRandomosz/ipkrepos")
BRANCH = os.environ.get("REPO_BRANCH", "main")
BASE = f"https://raw.githubusercontent.com/{OWNER_REPO}/{BRANCH}/ipks/"


def ar_members(data):
    """Yield (name, bytes) from an ar archive."""
    pos = 8
    while pos + 60 <= len(data):
        name = data[pos:pos + 16].decode().strip().rstrip("/")
        size = int(data[pos + 48:pos + 58].decode().strip())
        pos += 60
        yield name, data[pos:pos + size]
        pos += size + (size % 2)


def read_control(data):
    """Return the text of the control file inside an .ipk."""
    if data.startswith(b"!<arch>\n"):
        members = dict(ar_members(data))
    else:  # outer tar.gz style ipk
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as t:
            members = {m.name.lstrip("./"): t.extractfile(m).read()
                       for m in t.getmembers() if m.isfile()}
    for name, blob in members.items():
        if name.startswith("control.tar"):
            with tarfile.open(fileobj=io.BytesIO(blob), mode="r:*") as t:
                for m in t.getmembers():
                    if m.name.lstrip("./") == "control":
                        return t.extractfile(m).read().decode("utf-8", "replace")
    raise ValueError("no control file found")


def parse_control(text):
    fields, last = {}, None
    for line in text.splitlines():
        if line[:1] in " \t" and last:
            fields[last] += "\n" + line.strip()
        elif ":" in line:
            last, v = line.split(":", 1)
            fields[last.strip()] = v.strip()
    return fields


def main():
    packages = []
    for fn in sorted(os.listdir(IPK_DIR)):
        if not fn.lower().endswith(".ipk"):
            continue
        path = os.path.join(IPK_DIR, fn)
        with open(path, "rb") as f:
            data = f.read()
        try:
            c = parse_control(read_control(data))
        except Exception as e:
            print(f"WARN {fn}: {e} (using filename only)", file=sys.stderr)
            c = {}
        packages.append({
            "id": c.get("Package", fn[:-4]),
            "name": c.get("Package", fn[:-4]),
            "version": c.get("Version", ""),
            "description": c.get("Description", ""),
            "maintainer": c.get("Maintainer", ""),
            "architecture": c.get("Architecture", ""),
            "filename": fn,
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "url": BASE + urllib.parse.quote(fn),
        })
    out = {"name": "homeosbrew", "packages": packages}
    with open(os.path.join(ROOT, "packages.json"), "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(f"Wrote packages.json with {len(packages)} package(s)")


if __name__ == "__main__":
    main()
