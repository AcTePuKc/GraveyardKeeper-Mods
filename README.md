# Graveyard Keeper — Bulgarian localization

Independent localization of the original Graveyard Keeper (not [Graveyard Keeper 2](https://github.com/AcTePuKc/GraveyardKeeper2-Mods)).

The full first Bulgarian text draft is complete for 10,124 eligible native English entries. Direct translation based on English and other official reference languages, with contextual review and automated structural validation. Version 0.0.12 is the staged early-beta candidate, incorporating the owner review and source-backed technical fixes. Full-coverage in-game validation remains pending. See docs/production-workflow.md.

The Git repository tracks our own code, documentation and approved translation data only. Original game files, third-party mod binaries, decompilation, private dumps, build artifacts and working data stay in ignored local folders. The development repository is private while in-game testing and redistribution checks are pending.

## Main game localization

The checked early-beta Bulgarian output (10,124 keys, version 0.0.12) is tracked in `localization/bg/labels.txt`, with its SHA-256 in `metadata.json`. This is the exact translation tested locally, not the original locale extract. Working source references, drafts, QA evidence and commercial assets remain ignored. To build the plugin with the checked labels, set `GameDir` and `TranslationLabelsPath` to the installed game and the absolute path to this labels file.

## Optional mod translations

16 standalone Bulgarian translation packages (637 strings) are prepared under \`mods/\`. See [release/README.md](release/README.md) for packaging and the disabled-by-default Nexus workflow, and [NEXUS-CHECKLIST-BG.md](release/NEXUS-CHECKLIST-BG.md) for per-page setup. No Nexus pages or public releases have been created.
