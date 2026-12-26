#!/usr/bin/env python3
"""Read-only Graveyard Keeper GJL locale extraction. Requires UnityPy.
Run: python tools/extract_locales.py <Graveyard Keeper_Data> <ignored output dir>
Strictly validate the serialized MonoBehaviour header, GJL script identity, lengths,
UTF-8, unique IDs, parallel arrays, cross-language key/alias alignment, and full consumption.
No game data is edited and no external mod is needed.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import struct

import UnityPy

LOCALES = {"en", "de", "fr", "pt-br", "es", "ru", "it", "pl", "ja", "zh_cn", "ko"}

class Reader:
    def __init__(self, data, pos=0):
        self.data = data
        self.pos = pos

    def integer(self):
        if self.pos + 4 > len(self.data):
            raise ValueError("Truncated int")
        n, = struct.unpack_from("<i", self.data, self.pos)
        self.pos += 4
        return n

    def string(self):
        n = self.integer()
        if not 0 <= n <= len(self.data) - self.pos:
            raise ValueError("Invalid string length")
        end = self.pos + n
        value = self.data[self.pos:end].decode("utf-8")
        self.pos = (end + 3) & ~3
        if self.pos > len(self.data):
            raise ValueError("Truncated alignment")
        return value

    def strings(self):
        n = self.integer()
        if not 0 <= n <= 100000:
            raise ValueError(f"Invalid array count: {n}")
        return [self.string() for _ in range(n)]

def parse_locale(raw):
    # 12-byte GameObject PPtr, 4-byte enabled+padding, 12-byte MonoScript PPtr.
    r = Reader(raw, 28)
    name, locale = r.string(), r.string()
    if locale not in LOCALES or name != "lng_" + locale:
        raise ValueError(f"Unexpected locale name: {name}, {locale}")
    ids, texts, a1, a2 = (r.strings() for _ in range(4))
    if r.pos != len(raw) or len(ids) != len(texts) or len(a1) != len(a2):
        raise ValueError("Locale payload shape mismatch")
    if len(set(ids)) != len(ids) or any(not k for k in ids) or any(not a for a in a1):
        raise ValueError("Duplicate/empty key or alias")
    return locale, ids, texts, list(zip(a1, a2))

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("game_data", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    root = args.game_data.resolve()
    out = args.output.resolve()
    if out == root or root in out.parents:
        raise ValueError("Never write inside the game directory")
    if out.exists() and any(out.iterdir()):
        raise ValueError("Output must be fresh or empty")
    gm, asset = root / "globalgamemanagers.assets", root / "resources.assets"
    scripts = UnityPy.load(str(gm))
    script_ids = []
    for obj in scripts.objects:
        if obj.type.name == "MonoScript":
            script = obj.read()
            if script.m_ClassName == "GJL" and script.m_AssemblyName == "Assembly-CSharp-firstpass.dll":
                script_ids.append(obj.path_id)
    if len(script_ids) != 1:
        raise ValueError(f"Expected one GJL MonoScript, found {script_ids}")
    env = UnityPy.load(str(asset))
    locales = {}
    meta = {}
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour" or obj.byte_size < 28:
            continue
        raw = obj.get_raw_data()
        script_file, script_id = struct.unpack_from("<iq", raw, 16)
        if script_id != script_ids[0] or script_file <= 0:
            continue
        ext = obj.assets_file.externals[script_file - 1]
        if ext.path != gm.name:
            continue
        locale, ids, texts, aliases = parse_locale(raw)
        if locale in locales:
            raise ValueError(f"Duplicate locale: {locale}")
        locales[locale] = (ids, texts, aliases)
        meta[locale] = {"path_id": obj.path_id, "records": len(ids),
                        "empty": sum(not t.strip() for t in texts),
                        "raw_sha256": hashlib.sha256(raw).hexdigest()}
    if set(locales) != LOCALES:
        raise ValueError(f"Locale set mismatch: {set(locales)}")
    ids, en, aliases = locales["en"]
    for code,(keys,_,pairs) in locales.items():
        if keys != ids or pairs != aliases:
            raise ValueError(f"Key or alias order mismatch: {code}")
    refs = sorted(LOCALES - {"en"})
    rows = [{"id":key,"source":en[i],"references":{code:locales[code][1][i] for code in refs},
             "status":"untranslated" if en[i].strip() else "empty_source"}
            for i,key in enumerate(ids)]
    empty = [row for row in rows if row["status"]=="empty_source"]
    # Aliases may refer to other aliases as GJL.L recurses. Resolve all, detect cycles.
    mapping = {}
    conflicts = []
    for alias, target in aliases:
        if alias in mapping and mapping[alias] != target: conflicts.append(alias)
        mapping.setdefault(alias, target)  # GJL uses IndexOf: first occurrence wins
    keys = set(ids)
    dangling, cycles = [], []
    for alias in mapping:
        visited = {alias}; target = mapping[alias]
        while target in mapping:
            if target in visited:
                cycles.append(alias)
                break
            visited.add(target); target = mapping[target]
        else:
            if target not in keys: dangling.append(alias)
    words = collections.Counter(en[i] for i in range(len(en)) if en[i].strip())
    manifest = {
        "engine": "Unity Mono",
        "asset": asset.name, "asset_sha256": sha(asset), "script_asset_sha256": sha(gm),
        "script_path_id": script_ids[0], "locales": meta, "key_order_identical": True,
        "records": len(rows), "nonempty_english": len(rows)-len(empty),
        "empty_english": len(empty),
        "empty_english_with_nonempty_reference": sum(any(v.strip() for v in r["references"].values()) for r in empty),
        "empty_all_languages": sum(not any(v.strip() for v in r["references"].values()) for r in empty),
        "distinct_nonempty_english": len(words),
        "reused_english_values": sum(n>1 for n in words.values()),
        "records_with_reused_english": sum(n for n in words.values() if n>1),
        "english_words": sum(len(t.split()) for t in en),
        "english_characters": sum(len(t) for t in en),
        "aliases": len(aliases), "duplicate_alias_rows": len(aliases)-len(mapping), "conflicting_aliases": conflicts, "alias_shadowing_key": sum(a in keys for a in mapping),
        "dangling_aliases": dangling, "alias_cycles": cycles,
        "structural_markers": {
            "percent_number": sum(bool(re.search(r"%[0-9]+", t)) for t in en),
            "xml_newline_entity": sum("&#xA;" in t for t in en),
            "actual_newline": sum("\n" in t for t in en),
            "bracket_marker": sum(bool(re.search(r"\[[^\]\n]+\]", t)) for t in en),
            "brace_marker": sum(bool(re.search(r"\{[^{}\n]+\}", t)) for t in en),
        }
    }
    out.mkdir(parents=True,exist_ok=True)
    with (out/"source-and-references.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for row in rows: f.write(json.dumps(row, ensure_ascii=False)+"\n")
    (out/"aliases.json").write_text(json.dumps(aliases,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
