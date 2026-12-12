#!/usr/bin/env python3
"""Generate Homebrew Channel-compatible feeds from IPKs in ipks/."""
from __future__ import annotations
import hashlib
import io
import json
import os
import re
import tarfile
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
IPK_DIR = ROOT / "ipks"
OWNER_REPO = os.environ.get("GITHUB_REPOSITORY", "MrRandomosz/ipkrepos")
BRANCH = os.environ.get("REPO_BRANCH", "main")
RAW = f"https://raw.githubusercontent.com/{OWNER_REPO}/{BRANCH}"
DEFAULT_ICON = f"{RAW}/icons/default-app.svg"
START, END = "<!-- PACKAGES:START -->", "<!-- PACKAGES:END -->"


def ar_members(blob: bytes):
    if not blob.startswith(b"!<arch>\n"):
        raise ValueError("not an ar-format IPK")
    pos = 8
    while pos < len(blob):
        if pos + 60 > len(blob):
            raise ValueError("truncated ar header")
        header = blob[pos:pos + 60]
        if header[58:60] != bytes((96, 10)):
            raise ValueError("invalid ar header")
        name = header[:16].decode("ascii", "replace").strip().rstrip("/")
        size = int(header[48:58].decode("ascii").strip() or "0")
        pos += 60
        end = pos + size
        if end > len(blob):
            raise ValueError(f"truncated ar member: {name}")
        yield name, blob[pos:end]
        pos = end + (size % 2)


def parse_control(text: str) -> dict:
    result, key = {}, None
    for line in text.splitlines():
        if line[:1] in (" ", "\t") and key:
            result[key] += "\n" + line.strip()
        elif ":" in line:
            key, value = line.split(":", 1)
            key = key.strip()
            result[key] = value.strip()
    return result


def read_ipk(path: Path):
    blob = path.read_bytes()
    control, appinfo = {}, {}
    for name, payload in ar_members(blob):
        if name.startswith("control.tar"):
            with tarfile.open(fileobj=io.BytesIO(payload), mode="r:*") as archive:
                member = next((m for m in archive.getmembers()
                               if m.isfile() and m.name.lstrip("./") == "control"), None)
                if member is None:
                    raise ValueError("control.tar has no control file")
                stream = archive.extractfile(member)
                if stream is None:
                    raise ValueError("unable to read control file")
                control = parse_control(stream.read().decode("utf-8", "replace"))
        elif name.startswith("data.tar"):
            with tarfile.open(fileobj=io.BytesIO(payload), mode="r:*") as archive:
                for member in archive.getmembers():
                    if member.isfile() and member.name.endswith("appinfo.json"):
                        stream = archive.extractfile(member)
                        if stream is not None:
                            appinfo = json.loads(stream.read().decode("utf-8"))
                            break

    package_id = control.get("Package") or appinfo.get("id")
    version = control.get("Version") or appinfo.get("version")
    if not control or not appinfo:
        raise ValueError("IPK must contain control and appinfo.json")
    if not package_id or not version:
        raise ValueError("package ID or version is missing")
    if appinfo.get("id") and appinfo["id"] != package_id:
        raise ValueError("control Package does not match appinfo.json id")
    if appinfo.get("version") and appinfo["version"] != version:
        raise ValueError("control Version does not match appinfo.json version")
    return blob, control, appinfo


def build_packages():
    packages, seen = [], set()
    if not IPK_DIR.is_dir():
        raise SystemExit(f"Missing directory: {IPK_DIR}")
    for path in sorted(IPK_DIR.rglob("*.ipk")):
        blob, control, app = read_ipk(path)
        package_id = control.get("Package") or app["id"]
        version = control.get("Version") or app["version"]
        if package_id in seen:
            raise SystemExit(f"Duplicate package ID: {package_id}; remove old IPK versions from ipks/")
        seen.add(package_id)

        title = app.get("title") or package_id
        description = (control.get("Description") or app.get("appDescription") or "").splitlines()[0]
        icon_file = ROOT / "icons" / f"{package_id}.svg"
        icon_uri = (f"{RAW}/icons/{quote(package_id, safe='')}.svg"
                    if icon_file.is_file() else DEFAULT_ICON)
        relative_ipk = path.relative_to(ROOT).as_posix()
        ipk_url = f"{RAW}/{quote(relative_ipk, safe='/')}"
        manifest = {
            "id": package_id,
            "version": version,
            "type": app.get("type", "web"),
            "title": title,
            "appDescription": description,
            "iconUri": icon_uri,
            "sourceUrl": f"https://github.com/{OWNER_REPO}",
            "rootRequired": bool(app.get("rootRequired", False)),
            "ipkUrl": ipk_url,
            "ipkHash": {"sha256": hashlib.sha256(blob).hexdigest()},
        }
        packages.append({
            "id": package_id,
            "title": title,
            "iconUri": icon_uri,
            "manifest": manifest,
        })
    return packages


def write_readme(packages):
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    rows = ["| App | Version | Package ID | Download |", "|---|---:|---|---|"]
    for package in packages:
        manifest = package["manifest"]
        url = manifest["ipkUrl"]
        rows.append(f"| **{package['title']}** | {manifest['version']} | {package['id']} | [Download IPK]({url}) |")
    if not packages:
        rows.append("| _No IPKs uploaded yet_ | | | |")
    table = START + "\n" + "\n".join(rows) + "\n" + END
    if START in text and END in text:
        text = re.sub(re.escape(START) + r".*?" + re.escape(END),
                      lambda _: table, text, flags=re.S)
    else:
        text = text.rstrip() + "\n\n" + table + "\n"
    path.write_text(text, encoding="utf-8")


def main():
    packages = build_packages()
    feed = {
        "paging": {
            "page": 1,
            "count": len(packages),
            "maxPage": 1,
            "itemsTotal": len(packages),
        },
        "packages": packages,
    }
    serialized = json.dumps(feed, indent=2, ensure_ascii=False) + "\n"
    (ROOT / "repo.json").write_text(serialized, encoding="utf-8")
    (ROOT / "packages.json").write_text(serialized, encoding="utf-8")
    api = ROOT / "api"
    api.mkdir(parents=True, exist_ok=True)
    (api / "apps.json").write_text(serialized, encoding="utf-8")
    write_readme(packages)

    checked = json.loads((ROOT / "repo.json").read_text(encoding="utf-8"))
    assert checked["paging"]["itemsTotal"] == len(checked["packages"])
    for item in checked["packages"]:
        manifest = item["manifest"]
        assert manifest["ipkUrl"].startswith("https://raw.githubusercontent.com/")
        assert re.fullmatch(r"[0-9a-f]{64}", manifest["ipkHash"]["sha256"])
    print(f"Generated Homebrew feed with {len(packages)} package(s)")


if __name__ == "__main__":
    main()
