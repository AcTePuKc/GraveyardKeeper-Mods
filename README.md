# Graveyard Keeper — Bulgarian localization

**English** · [Български](README.bg.md)

Independent localization of the original Graveyard Keeper (not [Graveyard Keeper 2](https://github.com/AcTePuKc/GraveyardKeeper2-Mods)).

The full first Bulgarian text draft is complete for 10,124 eligible native English entries. Direct translation based on English and other official reference languages, with contextual review and automated structural validation. Version 0.1.0 is the first public beta, incorporating the owner review and source-backed technical fixes. The owner played for over an hour without finding a concerning issue; full-coverage in-game validation remains pending. See docs/production-workflow.md.

The Git repository tracks our own code, documentation and approved translation data only. Original game files, third-party mod binaries, decompilation, private dumps, build artifacts and working data stay in ignored local folders. The development repository is public; the localization remains an early beta while in-game testing and redistribution checks are pending.

**Download:** [Nexus Mods](https://www.nexusmods.com/graveyardkeeper/mods/237) or [GitHub Releases](https://github.com/AcTePuKc/GraveyardKeeper-Mods/releases/tag/v0.1.0).

## Windows requirements and installation

- Original Graveyard Keeper (Steam build 26588610 tested; Unity Mono, **32-bit / x86**).
- Recommended and tested: [Graveyard Keeper BepInEx 5 Pack](https://www.nexusmods.com/graveyardkeeper/mods/79), **5.4.23.6, Windows x86**. The earlier 5.4.21.0 x86 installation also worked during development. Use the loader matching the game executable, not your Windows architecture.
- In November 2026 the game reverted from x64 to x86. An old x64 `winhttp.dll` prevents BepInEx from loading. If no plugins start, check the architecture and `BepInEx/LogOutput.log`. The [November loader fix](https://www.nexusmods.com/graveyardkeeper/mods/215) is for an existing 5.4.23.5 install with a mismatched loader; it is not an extra requirement for a working x86 installation.
- BepInEx is not bundled. Close the game, install the correct loader if needed, then extract our package into the game directory and select Bulgarian in the game settings. See [Bulgarian installation instructions](release/README-BASE-BG.txt).

## Main game localization

The checked early-beta Bulgarian output (10,124 keys, version 0.1.0) is tracked in `localization/bg/labels.txt`, with its SHA-256 in `metadata.json`. This is the exact translation tested locally, not the original locale extract. Working source references, drafts, QA evidence and commercial assets remain ignored. To build the plugin with the checked labels, set `GameDir` and `TranslationLabelsPath` to the installed game and the absolute path to this labels file.

## Optional mod translations and recommendations

[**Browse the Bulgarian mod translation catalog / Каталог на преводите на модове**](mods/README.md).

All 40 native Bulgarian language files have been drafted (39 game mods and the alternative GYK Configuration Manager, 1,186 strings). **All 39 published mods / 1,160 strings** match their exact released English resources and their Bulgarian JSON files loaded in controlled main-menu/F1 test batches. Full gameplay coverage remains pending. The remaining GYK Configuration Manager (26 strings) matches upstream source, but no official compiled archive has been located yet. Our normal test profile retains 21 selected mods; the other 18 were checked in isolated batches. A temporary [Optional Mods Preview 0.1.0](https://github.com/AcTePuKc/GraveyardKeeper-Mods/releases/tag/optional-mods-v0.1.0) bundles the 39 tested translations as one download (also available under [Nexus Optional Files](https://www.nexusmods.com/graveyardkeeper/mods/237?tab=files)); its safe installer skips absent/incompatible mods and preserves existing translations. All 40 Bulgarian JSON files have been submitted upstream in [pull request #1](https://github.com/p1xel8ted/Graveyard-Keeper-Mods/pull/1), with no code changes. The PR is open and awaiting review. The translations and Optional Mods Preview remain available in this repository; once an original mod release includes Bulgarian, the separate translation is no longer needed for that mod. The main game translation works independently and does not bundle any other mods.

### Recommended optional mods (tested installation)

Pick only the mods whose gameplay changes you want. Download the originals from their Nexus pages, check versions/dependencies, and back up saves before changing the mod set. These are not requirements.

| Group | Original mods |
|---|---|
| Fixes and interface | [Rest In Patches](https://www.nexusmods.com/graveyardkeeper/mods/125), [Misc. Bits and Bobs](https://www.nexusmods.com/graveyardkeeper/mods/55), [No Intros](https://www.nexusmods.com/graveyardkeeper/mods/47), [Save Now](https://www.nexusmods.com/graveyardkeeper/mods/41) |
| Travel, time and stamina | [Beam Me Up Gerry](https://www.nexusmods.com/graveyardkeeper/mods/61), [Longer Days](https://www.nexusmods.com/graveyardkeeper/mods/53), [Exhaust-less](https://www.nexusmods.com/graveyardkeeper/mods/42) |
| Inventory, loot and trade | [Where’s Ma Storage](https://www.nexusmods.com/graveyardkeeper/mods/62), [Auto-Loot Heavies](https://www.nexusmods.com/graveyardkeeper/mods/51), [Gerry’s Junk Trunk](https://www.nexusmods.com/graveyardkeeper/mods/64), [Economy Reloaded](https://www.nexusmods.com/graveyardkeeper/mods/67) |
| Crafting and resources | [FasterCraft Reloaded](https://www.nexusmods.com/graveyardkeeper/mods/65), [Give Me Moar](https://www.nexusmods.com/graveyardkeeper/mods/70), [The Seed Equalizer](https://www.nexusmods.com/graveyardkeeper/mods/58), [No Time For Fishing](https://www.nexusmods.com/graveyardkeeper/mods/44), [Where’s Ma Points](https://www.nexusmods.com/graveyardkeeper/mods/71), [Queue Everything](https://www.nexusmods.com/graveyardkeeper/mods/57), [Max Buttons Redux](https://www.nexusmods.com/graveyardkeeper/mods/59) |
| Church and morgue | [Pray The Day Away](https://www.nexusmods.com/graveyardkeeper/mods/72), [Bring Out Yer Dead](https://www.nexusmods.com/graveyardkeeper/mods/73) |
| Reminders | [Thoughtful Reminders](https://www.nexusmods.com/graveyardkeeper/mods/52) |

For obsolete and overlapping mods, see [Outdated / Consolidated](mods/README.md#outdated--consolidated--по-стари-и-обединени-модове). In particular, Rest In Patches replaces the main functions of Fix Player Judder and Footprint Performance; Misc. Bits and Bobs offers a constant movement-speed multiplier as an alternative to SprintOn (not equivalent sprint mechanics). A working standard Configuration Manager is still supported.

For maintainers: [packaging and Nexus workflow](release/README.md) and [per-page setup checklist](release/NEXUS-CHECKLIST-BG.md).

## License

Our own code and code documentation: [MIT](LICENSE). Bulgarian text contributions: [CC BY 4.0](LICENSE-TRANSLATIONS.md). Optional mod Bulgarian JSON contributions may also be integrated under GPL-3.0-only, as described in the translation license. Original game assets, third-party mods and dependencies retain their respective rights and licenses.
