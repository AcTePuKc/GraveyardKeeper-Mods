# Optional translation expansion - candidate inventory (2026-12-26)

The existing 16 validated packages (637 strings) remain unchanged. A pinned public upstream source snapshot supplies another 23 Nexus mods (523 strings) and GYK Configuration Manager (26 strings). The versions reported in the mod changelogs match the author's current versions.json entries for the 23 mods. The new Bulgarian files are local QA candidates only: exact shipped English resource content and runtime rendering must still be checked against the published archive. No source files or binaries from upstream are tracked, and no new Nexus upload mode, release, or page is enabled.

Source: [upstream project](https://github.com/p1xel8ted/Graveyard-Keeper-Mods), commit e1b55cece87bf50735ed7add4bbb2b821b978d05.

## Candidates

| Mod | Nexus ID | Source version | Texts |
|---|---:|---|---:|
| [Add Straight To Table](https://www.nexusmods.com/graveyardkeeper/mods/49) | 49 | 2.4.13 | 3 |
| [Alchemy Research Redux](https://www.nexusmods.com/graveyardkeeper/mods/90) | 90 | 0.1.9 | 14 |
| [Apple Trees Enhanced](https://www.nexusmods.com/graveyardkeeper/mods/54) | 54 | 2.7.15 | 27 |
| [Dead Giveaway](https://www.nexusmods.com/graveyardkeeper/mods/159) | 159 | 0.1.1 | 32 |
| [Decomp Delight](https://www.nexusmods.com/graveyardkeeper/mods/86) | 86 | 0.2.0 | 45 |
| [Fog Be Gone](https://www.nexusmods.com/graveyardkeeper/mods/46) | 46 | 3.4.15 | 10 |
| [Get Outta Ma Way](https://www.nexusmods.com/graveyardkeeper/mods/88) | 88 | 0.1.8 | 19 |
| [Grave Changes Redux](https://www.nexusmods.com/graveyardkeeper/mods/89) | 89 | 0.2.0 | 14 |
| GYK Configuration Manager | separate fork | 0.1.0 | 26 |
| [I Build Where I Want](https://www.nexusmods.com/graveyardkeeper/mods/60) | 60 | 1.7.13 | 25 |
| [I Neeeed Sticks](https://www.nexusmods.com/graveyardkeeper/mods/56) | 56 | 1.6.12 | 4 |
| [Keepers Candles](https://www.nexusmods.com/graveyardkeeper/mods/87) | 87 | 0.2.1 | 32 |
| [Max Buttons Redux](https://www.nexusmods.com/graveyardkeeper/mods/59) | 59 | 1.4.0 | 3 |
| [Misc. Bits and Bobs](https://www.nexusmods.com/graveyardkeeper/mods/55) | 55 | 2.3.7 | 53 |
| [Moar Pallets](https://www.nexusmods.com/graveyardkeeper/mods/157) | 157 | 0.1.1 | 18 |
| [Moar Wells](https://www.nexusmods.com/graveyardkeeper/mods/158) | 158 | 0.1.1 | 8 |
| [New Game At Bottom](https://www.nexusmods.com/graveyardkeeper/mods/43) | 43 | 2.2.11 | 3 |
| [Queue Everything](https://www.nexusmods.com/graveyardkeeper/mods/57) | 57 | 2.2.1 | 52 |
| [Regeneration Reloaded](https://www.nexusmods.com/graveyardkeeper/mods/66) | 66 | 1.1.13 | 12 |
| [Rest In Patches](https://www.nexusmods.com/graveyardkeeper/mods/125) | 125 | 0.1.7 | 20 |
| [Show Me Moar](https://www.nexusmods.com/graveyardkeeper/mods/81) | 81 | 0.2.0 | 58 |
| [Thoughtful Reminders](https://www.nexusmods.com/graveyardkeeper/mods/52) | 52 | 2.3.1 | 38 |
| [Trees No More](https://www.nexusmods.com/graveyardkeeper/mods/50) | 50 | 2.5.15 | 20 |
| [Wheres Ma Veggies](https://www.nexusmods.com/graveyardkeeper/mods/76) | 76 | 0.1.12 | 13 |

## Testing

- A DLL disabled at the loader level does not register its F1 settings. A loaded mod with its internal master/features toggled off may show the settings, but check each mod's implementation: a feature toggle is not the same as a guarantee that no patches run.
- Use isolated batches in a test copy or temporary test plugin profile, start at the main menu, do not load the owner's normal saves with new gameplay mods. Keep a rollback inventory. Never install all gameplay mods just to preview the language files.
- Queue Everything requires Rest In Patches. Rest In Patches replaces the functionality of the installed Fix Player Judder and Footprint Performance; do not co-install blindly.
- GYK Configuration Manager 0.1.0 is an alternate fork, not another language file for the currently installed upstream ConfigurationManager.dll. It disables itself if the upstream version is present. Test the replacement separately.
- Misc. Bits and Bobs overlaps with speed mods; Show Me Moar can write DPI registry and manifest settings only when enabled. Do not apply DPI changes for translation QA.
- Confirm exact shipped English JSON, version, paths and hashes, then inspect F1, selected messages and any formatting/enum labels. Keep untranslated enum labels matched to the UI until verified. Avoid unsupported/obsolete mods from lifetime download rankings.

## Release roadmap: opt-in update check for our main localization

At the first public release, implement a configurable notice about a newer published version in F1 / on the main menu, with a link to the official project download. Compare semantic version numbers against a small public release manifest, only after the public location exists; do not embed Nexus credentials or contact a service while the repository is private. Use an asynchronous, timeout-bounded check, cache the result, and fail silently on network errors. Never replace a loaded DLL or silently install code. The first release only checks and offers a download; an explicit, game-closed update flow can be considered separately. Verify opt-out, prereleases, unreachable server, and version comparison offline before release.

## Installed legacy / non-upstream plugins

The 39 active game mods plus the alternative GYK Configuration Manager are in the p1xel8ted repository. The current installed game also contains SprintOn (Nexus 82), Footprint Performance (83), Player Judder Fix (75), and the standard Configuration Manager (18.4.1), none of which is among the 39 native JSON targets. GYK Helper (80, 3.0.4) is by p1xel8ted but archived upstream; it is retained as a dependency of SprintOn. These are not part of the optional BG JSON ZIPs. Player Judder Fix has no settings; Footprint Performance and Player Judder Fix overlap with Rest In Patches. For other non-native settings, consider a separately tested display-only adapter if needed, not modifications of third-party DLLs or real configuration keys.

## 27 Dec 2026: replacement test

Rest In Patches 0.1.7 (20 keys) and Misc. Bits and Bobs 2.3.7 (53 keys) match their exact published English JSON and the pinned upstream snapshot. Installed matching BG files. Replaced older Player Judder Fix, Footprint Performance, SprintOn and GYK Helper after owner approval; moved old plugin folders outside loader scan and backed up settings/saves. No other installed assembly references GYK Helper. Migrated old Misc settings to current English section names, including player speed multiplier 3. Updated base localization DLL to 0.1.0; labels unchanged. Steam launch completed, BepInEx loaded 18 current upstream mods plus localization and standard Configuration Manager, and logs confirm both new BG files; both F1 menus visibly show Bulgarian. No save loaded by assistant; full gameplay QA pending. The standard Configuration Manager remains because a separate official GYK fork binary has not been located; its localization candidate remains pending. No optional releases published.

27 Dec, second batch: Queue Everything 2.2.1 (52 keys), Max Buttons Redux 1.4.0 (3), Thoughtful Reminders 2.3.1 (38) exact published resources matched. All 93 BG keys loaded and F1 settings visually inspected. Steam launch: 21 current upstream mods, no outdated mods; same game WGO warning as before. No save loaded. The Nexus description remains unchanged pending final optional release/upstream integration.

27 Dec, final reference/archive and startup QA: all 18 remaining Nexus archives verified against exact upstream English JSON. Loaded all 357 keys in four batches (6+6+5+1) with no new plugin errors, F1 opened and translations sampled visually; exact per-mod log showed all BG keys loaded. No owner saves loaded. Show Me Moar tested separately with high-DPI fix and prompt disabled; previous configuration restored. All 39 Nexus mods (1,160 BG keys) now match exact shipped source and have startup/F1 evidence. 21 selected mods remain active; the 18 extra QA plugins were moved outside the BepInEx plugin scan. GYK Configuration Manager (26 keys) remains source-only pending an official compiled package. The handoff archive includes all 40 files, individual evidence and licensing; Nexus description and release are unchanged.
