# Graveyard Keeper — Bulgarian localization

Independent localization of the original Graveyard Keeper (not [Graveyard Keeper 2](https://github.com/AcTePuKc/GraveyardKeeper2-Mods)).

The full first Bulgarian text draft is complete for 10,124 eligible native English entries. Direct translation based on English and other official reference languages, with contextual review and automated structural validation. Version 0.1.0 is the first public beta candidate, incorporating the owner review and source-backed technical fixes. The owner played for over an hour without finding a concerning issue; full-coverage in-game validation remains pending. See docs/production-workflow.md.

The Git repository tracks our own code, documentation and approved translation data only. Original game files, third-party mod binaries, decompilation, private dumps, build artifacts and working data stay in ignored local folders. The development repository is public; the localization remains an early beta while in-game testing and redistribution checks are pending.

## Windows requirements and installation

- Original Graveyard Keeper (Steam build 26588610 tested; Unity Mono, **32-bit / x86**).
- Recommended and tested: [Graveyard Keeper BepInEx 5 Pack](https://www.nexusmods.com/graveyardkeeper/mods/79), **5.4.23.6, Windows x86**. The earlier 5.4.21.0 x86 installation also worked during development. Use the loader matching the game executable, not your Windows architecture.
- In November 2026 the game reverted from x64 to x86. An old x64 `winhttp.dll` prevents BepInEx from loading. If no plugins start, check the architecture and `BepInEx/LogOutput.log`. The [November loader fix](https://www.nexusmods.com/graveyardkeeper/mods/215) is for an existing 5.4.23.5 install with a mismatched loader; it is not an extra requirement for a working x86 installation.
- BepInEx is not bundled. Close the game, install the correct loader if needed, then extract our package into the game directory and select Bulgarian in the game settings. See [Bulgarian installation instructions](release/README-BASE-BG.txt).

## Main game localization

The checked early-beta Bulgarian output (10,124 keys, version 0.1.0) is tracked in `localization/bg/labels.txt`, with its SHA-256 in `metadata.json`. This is the exact translation tested locally, not the original locale extract. Working source references, drafts, QA evidence and commercial assets remain ignored. To build the plugin with the checked labels, set `GameDir` and `TranslationLabelsPath` to the installed game and the absolute path to this labels file.

## Optional mod translations

[**Browse the Bulgarian mod translation catalog / Каталог на преводите на модове**](mods/README.md).

The catalog lists the original mods, compatible/reference versions, individual installation instructions, translation status and download links when published. The 16 prepared early-beta packages contain 637 strings; another 23 mods (523 strings) and the alternative GYK Configuration Manager (26 strings) are pending archive verification and in-game testing. Install only translations for mods you actually use; the translations do not include the original mods.

For maintainers: [packaging and Nexus workflow](release/README.md) and [per-page setup checklist](release/NEXUS-CHECKLIST-BG.md). No optional translation pages or public releases have been published yet.
