# Initial investigation and implementation plan

## Current scope (26 December 2026)

Original Graveyard Keeper, Steam app 599140, local build ID 26588610. Unity 2020.3.17f1 / Mono; game executable and UnityPlayer.dll are x86. The existing installation has x86 BepInEx 5.4.21.0 and many BepInEx/QMod mods. Do not install any of the supplied x64 BepInEx archives. Do not remove existing mods, change saves, or replace game assemblies. No game files were changed during this investigation.

## Localization inventory

Static inspection of GJL (Assembly-CSharp-firstpass) confirms native GJL resources stored in resources.assets with script identity GJL from globalgamemanagers.assets (path ID 259). Eleven official locales: English, German, French, Spanish, Russian, Brazilian Portuguese, Italian, Polish, Japanese, Simplified Chinese, Korean. All have the same 10,961 unique IDs and identical order and alias lists; the custom serialized payload was parsed and consumed completely, no guess based on visible strings.

- 10,222 nonempty English records, 9,589 distinct nonempty English values, 84,225 words.
- 739 empty English records, including 727 empty in every official language, 12 with nonempty references. Preserve empty values until contextual evidence warrants otherwise.
- 370 duplicated nonempty English values across 1,003 IDs; translation by English text is unsafe.
- 918 alias rows, one duplicate with identical target, no conflicting aliases or cycles; 104 alias keys shadow canonical keys, 28 aliases resolve to absent targets. Existing runtime uses first-match recursive alias lookup. Preserve and report these original quirks rather than “repairing” them blindly.
- 45 entries with numbered % placeholders; 1,675 entries with <...> highlight spans (1,943 spans); 2 with ((...)) icon syntax. Highlight text is translatable; preserve angle brackets. Preserve actual placeholder/icon identity and line breaks. Inspect further markup and UI behavior before full translation.

The reproducible extractor, tools/extract_locales.py, reads only game assets and writes private source-and-references.jsonl, aliases.json, manifest.json under ignored translation-work. The English source plus all ten official reference languages are aligned by stable ID. No machine translation was invoked.

## What the Indonesian reference mod actually does

A static, read-only inspection of GK1BahasaIndonesia.dll shows it loads pairs from a text file using the displayed source string as a key, patches the current GJL dictionary by matching values, and postfixes GJL.L(string). It does not register an Indonesian language in the native selector. It includes a 64-bit BepInEx proxy, incompatible with our x86 executable. We will not use its loader, DLL, translations or code in our implementation. It was used only to confirm the relevant class/function. The reference archive's 9,586 assignment lines (9,437 effective distinct changed pairs) match 9,929/10,222 nonempty English records through exact source-value lookup, not reliable coverage of actual key semantics. Do not infer complete localization from that figure.

## Proposed architecture (not yet installed)

1. Write our own small BepInEx plugin, compiled against the existing local BepInEx and game assemblies (references ignored; no binaries committed). Test against current BepInEx 5.4.21.0 first; do not change the loader solely for version novelty.
2. Register bg as a separate option in the real OptionsMenuGUI.Open path (GJL.LANGUAGES and GJL.AVAILABLE_LOCALES / AVAILABLE_LOCALE_NAMES). The game's GameSettings.ApplyLanguageChange calls GJL.LoadLanguageResource and refreshes GUI, item/tech language caches and label sizes. Already-installed mods remain unchanged. Use cautious initialization, verify arrays and avoid duplicates; if readonly array extension is unreliable, use an isolated menu hook. No changes to other language choices.
3. For bg, load a clone of the original English GJL resource into memory, retain all IDs and alias lists and apply reviewed Bulgarian values by ID to its localization dictionary. Do not mutate the original asset or shared English resource; preserve English fallback for unreviewed keys. Avoid global matching on English value. Keep runtime state separate and clean switching between English, Bulgarian, and native languages. Validate restart with the language saved; uninstall fallback to English needs explicit testing.
4. Font: the game already supports Russian Cyrillic in its native NGUI fonts. That is promising, but not proof of Bulgarian glyph coverage. Test both uppercase/lowercase, especially ѝ/Ѝ, layout and accented characters; add a compatible font only if needed. Also verify hardcoded / other UI sources through runtime diagnostics; static GJL coverage is not proof of all on-screen texts.
5. First translate 100 representative records directly by Sia, with no local MT or other translation service: menu/UI, items, tutorial, quest/dialogue and DLC, coherent scenes where available. Compare English to relevant official references (especially Russian, German/French/Polish); use contextual judgement for speaker/register/terminology, not majority voting. Record exact active elapsed time where measurable, number of changed entries after human playtest, uncertainty and technical errors. Do not compare a cherry-picked sample to the earlier I Am Future dataset as if it were the same benchmark.
6. Build a small staged, non-installed proof-of-concept with the pilot only; structural QA for unique IDs, placeholders/icons, markup structure, punctuation and line breaks; then ask for the intended installation/test. Continue in bounded thematic batches only after the pilot validates rendering and workflow. No model-generated draft; scripts perform deterministic extraction, audit and packaging only.

## Repository and safety

.gitignore excludes references/, translation-work/, .work/, dumps/, extracted/, decompiled/, builds, binaries, archive files, save/log and private configuration. Commit only our own code and documentation at this stage. No GitHub remote until owner asks. Keep source, translations and generated output separate; decide which reviewed BG-only data to publish later. Never commit other authors' mods or original game assets.
