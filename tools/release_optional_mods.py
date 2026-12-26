#!/usr/bin/env python3
"""Package only the authored Bulgarian JSON for an optional mod."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "release/mods.json"
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?")
KEY = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SECRET = re.compile(r"NEXUS_(?:MOD|FILE)_ID_[A-Z0-9_]+")

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)

def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result

def digest(data):
    return hashlib.sha256(data).hexdigest()

def locate(relative):
    path = (ROOT / relative).resolve()
    require(path.is_relative_to(ROOT), "Path escapes repository")
    return path

def catalog():
    rows = read_json(CONFIG)["mods"]
    require(bool(rows), "No mods configured")
    for field in ("key", "sourcePath", "nexusModIdSecret", "nexusFileIdSecret", "originalNexusModId"):
        require(len({r[field] for r in rows}) == len(rows), f"Duplicate {field}")
    for m in rows:
        require(KEY.fullmatch(m["key"]), "Invalid release key")
        require(m["nexusGameDomain"] == "graveyardkeeper", "Wrong game domain")
        require(all(SECRET.fullmatch(m[f]) for f in ("nexusModIdSecret", "nexusFileIdSecret")), "Invalid secret name")
        mode = m["nexusUploadMode"]
        require(mode in ("disabled", "first", "update"), "Invalid upload mode")
        require(m["nexusPublished"] is (mode != "disabled"), "Conflicting publication flags")
        require(isinstance(m["originalNexusModId"], int) and m["originalNexusModId"] > 0, "Invalid original mod ID")
        require(re.fullmatch(r"[A-Za-z0-9_.-]+", m["archiveBaseName"]), "Unsafe archive name")
        require(re.fullmatch(r"[A-Za-z0-9 _().'-]+", m["fileName"]), "Unsafe Nexus display name")
        source = locate(m["sourcePath"])
        prefix = ROOT / "mods" / m["key"] / "BepInEx" / "plugins"
        relative = source.relative_to(prefix)
        require(len(relative.parts) == 3 and relative.parts[1] == "lang" and relative.name == relative.parts[0] + ".bg.json", "Unexpected package path")
        metadata = read_json(locate(m["metadataPath"]))
        require(metadata["originalNexusModId"] == m["originalNexusModId"] and metadata["originalVersion"] == m["originalVersion"], "Original mod mismatch")
        require(VERSION.fullmatch(metadata["translationVersion"]), "Invalid translation version")
        require(digest(source.read_bytes()) == metadata["bgSHA256"], f"Unexpected BG hash for {m['key']}")
        values = read_json(source)
        require(len(values) == metadata["sourceKeyCount"] and all(isinstance(x,str) and x.strip() for x in values.values()), f"Invalid translation data for {m['key']}")
        require(locate(m["changelogPath"]).is_file() and locate(m["nexusDescriptionPath"]).is_file(), "Missing release metadata")
    return rows

def version_for(m):
    return read_json(locate(m["metadataPath"]))["translationVersion"]

def lookup(rows, key):
    matches = [r for r in rows if r["key"] == key]
    require(len(matches) == 1, "Unknown release key")
    return matches[0]

def emit(name, value):
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            out.write(f"{name}={value}\n")
    else:
        print(f"{name}={value}")

def package(m, version):
    require(VERSION.fullmatch(version) and version == version_for(m), "Tag version must match translation metadata")
    source = locate(m["sourcePath"])
    arcname = source.relative_to(ROOT / "mods" / m["key"]).as_posix()
    outdir = ROOT / "dist" / "optional-mods"
    outdir.mkdir(parents=True, exist_ok=True)
    out = outdir / f"{m['archiveBaseName']}-{version}.zip"
    info = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    data = source.read_bytes()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr(info, data)
    with zipfile.ZipFile(out) as z:
        require(z.namelist() == [arcname] and z.read(arcname) == data and z.testzip() is None, "Archive integrity failure")
    return out

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    resolve = sub.add_parser("resolve")
    resolve.add_argument("--tag", required=True)
    pack = sub.add_parser("package")
    pack.add_argument("--key", required=True)
    pack.add_argument("--version")
    args = p.parse_args()
    rows = catalog()
    if args.command == "validate":
        print(f"Validated {len(rows)} mods")
    elif args.command == "resolve":
        matches = [m for m in rows if args.tag == f"{m['key']}-v{version_for(m)}"]
        require(len(matches) == 1, "Unknown release tag or version mismatch")
        m = matches[0]
        for field in ("key", "label", "nexusGameDomain", "nexusModIdSecret", "nexusFileIdSecret", "nexusUploadMode", "originalNexusModId", "fileName", "category"):
            emit(field, m[field])
        emit("version", version_for(m))
        emit("nexusPublished", str(m["nexusPublished"]).lower())
        emit("original_ids", ",".join(str(r["originalNexusModId"]) for r in rows))
    elif args.key == "all":
        require(not args.version, "Use independently recorded versions for all")
        for m in rows:
            print(package(m, version_for(m)))
    else:
        m = lookup(rows, args.key)
        out = package(m, args.version or version_for(m))
        emit("archive_path", out.as_posix())
        emit("archive_name", out.name)
        changelog = locate(m["changelogPath"]).read_text(encoding="utf-8-sig")
        emit("description", next((line.strip() for line in changelog.splitlines() if line.strip()), m["description"]))

if __name__ == "__main__":
    main()
