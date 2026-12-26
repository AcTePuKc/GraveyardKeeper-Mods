# Publishing optional mod translations

The layout follows the working Stardew Valley BG release process:
one manifest, one workflow, a separate archive and version per translation.
Original Nexus mod IDs are known and never valid upload destinations.

## Preparation (offline)

- All 16 translation folders are in `mods/<key>/`. Each has the exact Bulgarian JSON, a README, a draft Nexus BBCode description and its changelog.
- `release/mods.json` is the common registry. All 16 have `nexusPublished: false` and `nexusUploadMode: "disabled"`. No Nexus uploads are enabled.
- Build all 16: `py -3 tools/release_optional_mods.py package --key all`. The ZIPs are in `dist/optional-mods`.
- Validate: `py -3 tools/release_optional_mods.py validate`.
- Each archive contains exactly one JSON, under BepInEx/plugins/<Mod>/lang, without original files, DLLs, docs or working data.
- Before making a public repository/release, review rights/credit, test in game, and add the link to the base Bulgarian game localization to each Nexus description. No publicity has been authorized or attempted.

For the current Windows game build, all installation descriptions specify BepInEx 5 x86 (tested with 5.4.23.6). See the [main installation guide](README-BASE-BG.txt).

## First Nexus page for a translation

1. Use `NEXUS-CHECKLIST-BG.md` and the corresponding `nexus-description.bbcode`. Create a **new** Nexus translation page matching the exact configured label. Select the translation category and add the original mod and the base Bulgarian localization as requirements. No original asset is included.
2. Add the single shared `NEXUSMODS_API_KEY` to the eventual GitHub repository. Never place it in a file, chat, commit or log.
3. The new translation page's site-visible mod number, **not** the original mod ID, goes in its `NEXUS_MOD_ID_*` secret.
4. If you already uploaded the first ZIP manually while creating the page, find the actual file-group ID in Nexus Files > Advanced or Manage Files. Set `NEXUS_FILE_ID_*` to it; set `nexusPublished: true` and `nexusUploadMode: "update"` only for the next version. Do not re-upload the first file needlessly.
5. Alternatively, if the page contains no files, leave the file-ID secret absent and use `nexusPublished: true` with `nexusUploadMode: "first"`. Publish the specific GitHub Release with tag `<key>-v0.1.0`. After a successful first upload, verify the actual file-group ID from the Nexus page, save it and switch the mode to `update` before the next release. Never use the temporary game-scoped version ID.
6. The Nexus preflight reads the API page and file-group list. It rejects original mod IDs, a different page title, a group that does not belong to that page, and wrong first/update mode. Only the chosen translation is uploaded.

All secret names are listed in the checklist; IDs are not confidential, but this retains the same scheme as Stardew. No secrets have been copied or created. For convenience, after each page exists we can fill the ID secrets from a reviewed list through `gh secret set`, without asking you to enter 32 values manually. Never read or echo the API key.

## Later updates

Update only the corresponding BG file, validate compared with the same-version original (local source remains ignored), update its metadata hash, source hash, key count and translation version, update changelog, and publish the matching tag (e.g. `save-now-bg-v0.1.1`). The workflow resolves exact key and metadata version. Unrelated mods are not repackaged for that release. Individual release versions are independent from the base game's translation.

The existing Nexus v3 bootstrap and pinned Nexus upload action are reused from Stardew. The preflight verifies file ownership via the official list of files belonging to the mod page. The local packaging and offline workflow checks do not prove a live Nexus upload. First live upload should be performed for one page and verified before enabling the other 15.

Reference: https://github.com/AcTePuKc/stardew-valley-bg/tree/main/release
Reference: https://github.com/Nexus-Mods/upload-action
