# Nexus release materials — GK1

- `assets/`: generated header and cover, owner's screenshots in `assets/screenshots/`.
- `nexus-description.bbcode`, `short-description.txt`, `changelog.txt`: page text.

First public beta 0.1.0: owner played for over an hour without observing a concerning issue; full scene coverage remains unverified.
Archive: `build/releases/GraveyardKeeper-Bulgarian-0.1.0.zip`. Only our DLL, Bulgarian labels and installation guide. Reproduce with `py -3 tools/release_base.py package --dll build/production-test-010/GraveyardKeeperBulgarianLocalization.dll`; verify with `py -3 tools/release_base.py verify --archive build/releases/GraveyardKeeper-Bulgarian-0.1.0.zip --tag v0.1.0`.

## Initial Nexus upload (Dispatch pattern)

1. Publish GitHub pre-release `v0.1.0` with the exact verified ZIP. Automatic Nexus update skips if the file-group ID is absent.
2. Prepare the draft Nexus page. Existing secret names: `NEXUS_API_KEY`, `NEXUS_BULGARIAN_LOCALIZATION_MOD_ID`.
3. Manually run **Publish base Bulgarian localization to Nexus** with `v0.1.0`, mode `first`, and exact Nexus page title. The preflight refuses a populated or mismatched page. Alternatively upload the ZIP manually.
4. Verify the permanent file-group ID in Nexus Files > Advanced / Manage Files (not a transient game-scoped file/version ID). Save `NEXUS_BULGARIAN_LOCALIZATION_FILE_ID` and repository variable `NEXUS_BULGARIAN_LOCALIZATION_PAGE_NAME` (exact title). Subsequent base releases update only that file group. Never rerun first mode on a populated page.
5. Finish the Nexus page in its website UI when ready.

## Optional translations

Prefer upstream integration with p1xel8ted once the base page is live. If distributing ourselves, use one optional pack including a guarded installer for installed compatible mods; separate version, tag (e.g. `optional-mods-v0.1.0`), and file group (e.g. `NEXUS_OPTIONAL_MODS_FILE_ID`), no base DLL or labels. A future separate workflow must use category `optional` and `update_mod_version: false`. Existing per-mod pipelines stay disabled pending tests and upstream decision. No need for 39 pages by default.

## Optional Mods Preview — separate file group

Package: `python tools/release_optional_preview.py package`. Tag: `optional-mods-v0.1.0` (prerelease, not latest). First upload: run **Publish optional mods preview to Nexus** manually with mode `first`. It verifies base page/group and creates only the optional group with no mod-version change. After the first upload, verify its permanent group ID in Files > Advanced, then set `NEXUS_OPTIONAL_MODS_FILE_ID` (not the API response ID). Subsequent optional releases update only that group. Never reuse the base file ID. Archive contains 39 compatible BG JSONs, installer and licenses.
