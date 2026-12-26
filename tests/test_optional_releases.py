"""Offline release tests; no Nexus requests or secret access."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/release_optional_mods.py"

class OptionalReleaseTests(unittest.TestCase):
    def run_script(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=ROOT, capture_output=True, text=True, env={k:v for k,v in os.environ.items() if k != "GITHUB_OUTPUT"})
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout

    def test_all_archives_exactly_one_bg_json(self):
        mods = json.loads((ROOT / "release/mods.json").read_text(encoding="utf-8"))["mods"]
        self.assertTrue(mods)
        self.run_script("package", "--key", "all")
        total = 0
        for mod in mods:
            source = ROOT / mod["sourcePath"]
            meta = json.loads((ROOT / mod["metadataPath"]).read_text(encoding="utf-8"))
            self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), meta["bgSHA256"])
            total += meta["sourceKeyCount"]
            self.assertEqual(len(json.loads(source.read_text(encoding="utf-8-sig"))), meta["sourceKeyCount"])
            archive = ROOT / "dist/optional-mods" / f"{mod['archiveBaseName']}-{meta['translationVersion']}.zip"
            with zipfile.ZipFile(archive) as z:
                target = source.relative_to(ROOT / "mods" / mod["key"]).as_posix()
                self.assertEqual(z.namelist(), [target])
                self.assertEqual(z.read(target), source.read_bytes())
                self.assertIsNone(z.testzip())
        self.assertGreater(total, 0)

    def test_resolve_each_mod_independently(self):
        mods = json.loads((ROOT / "release/mods.json").read_text(encoding="utf-8"))["mods"]
        for mod in mods:
            meta = json.loads((ROOT / mod["metadataPath"]).read_text(encoding="utf-8"))
            out = self.run_script("resolve", "--tag", f"{mod['key']}-v{meta['translationVersion']}")
            fields = dict(line.split("=", 1) for line in out.splitlines())
            self.assertEqual(fields["key"], mod["key"])
            self.assertEqual(fields["nexusModIdSecret"], mod["nexusModIdSecret"])
            self.assertEqual(fields["nexusFileIdSecret"], mod["nexusFileIdSecret"])
            self.assertEqual(fields["nexusPublished"], str(mod["nexusPublished"]).lower())

    def test_reject_invalid_tags_and_paths(self):
        for tag in ("save-now-bg-v999.0.0", "unknown-bg-v0.1.0", "save-now-bg-v0.1.0; bogus"):
            self.run_script("resolve", "--tag", tag, ok=False)
        self.run_script("package", "--key", "../unknown", ok=False)
        self.run_script("package", "--key", "save-now-bg", "--version", "1.0.0", ok=False)

if __name__ == "__main__":
    unittest.main()
