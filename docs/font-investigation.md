# Font investigation, after pilot visual test

User confirmed the Bulgarian menu displays correctly. Screenshot of the language option shows Български () with both missing glyphs; main menu displays Cyrillic normally. No actual font fix has been installed.

The original game uses NGUI UIFont/BMFont, not the GK2 TTF runtime. Original atlas is gui_atlas (resources.assets path ID 5972, 1024 × 1024 RGBA32, runtime texture not readable). Shared UIAtlas path ID 151321, material gui_atlas path ID 2. Six native Latin/Cyrillic bitmap font sprites have И/и and Ё/ё, й/Й and Latin grave accents è/È, but lack U+045D and U+040D. The header font object also lacks them; its spriteName is empty and UVRect differs from dimensions; determine live usage before changing it. Micro font and East Asian fonts lack most Cyrillic and are not the normal Bulgarian UI fonts.

Read-only occupancy scans verified enough transparent, unoccupied space in each six sprite rectangles for the two proposed glyph rectangles (one-pixel margin). Coordinates are font-local, top-left origin; not asserted for any future build:

| Font | ѝ rect (x,y,w,h) | Ѝ rect (x,y,w,h) |
|---|---|---|
| small_font | 7,1,5,9 | 14,1,6,11 |
| tiny_font | 141,1,4,8 | 147,1,5,10 |
| big_font_bold | 36,1,7,10 | 45,1,7,12 |
| big_font | 60,1,5,9 | 67,1,6,11 |
| small_font_bold | 233,1,6,9 | 241,1,6,11 |
| gothic_font | 120,1,8,10 | 130,1,8,14 |

Recommended approach: derive grave accents from original glyph pixels and keep original base И/и, offsets, advance and size; generate a small deterministic runtime-only patch using a cloned atlas texture/material, no whole original atlas distributed or game asset modified. Validate transparent region and expected atlas dimensions, font IDs and original glyph metrics before applying. Visual proof against original pixels and runtime tests for all active fonts; keep English/Russian unchanged. User's BMFont tools may be useful if native atlas extension is not sufficient, but replacing with GK2 TTF changes layout and rendering style.

Screenshot also showed Fullscreen, Disabled and Hardware untranslated despite keys in the 100-entry pilot. OptionsMenuGUI uses hardcoded English arrays for screen/cursor modes and GJL-based keys for vsync; inspect setup/change callbacks, localize display labels only where bg selected, keep indices and behavior unchanged. These are technical UI paths rather than new translated text. No extra translation beyond the 100 until approved.
## Implementation 0.0.2 (26 Dec)

The generator tools/plan_native_font_patch.py verified the original resources.assets SHA256, all occupied glyph rectangles, transparent destinations and exact original base pixels. It emits 12 metadata-only copy operations for six fonts. Preview under ignored translation-work/font-patch is diagnostic only and must never be committed. Gothic uppercase uses four new rows (three accent rows, one gap) rather than the initial one-row estimate; slot (130,1) fits the final 8×17 rectangle. The plugin clones the native texture and material, copies original base and grave accent regions on the GPU, prepares independent cloned BMFont dictionaries (all existing glyphs/metrics/kerning preserved), and applies only after validating source geometry and keys. It rolls back the font/material references on failure while leaving translation active. Original assets and existing BepInEx unchanged. No original images or pixel bytes in the committed patch plan.

User confirmed previously English settings values translate when changed; this is menu refresh, not untranslated labels, deferred.
Built 0.0.2 with 0 warnings/errors; verified staged and installed DLL hash F07D46D575C1CB344A2897C88D91EE2935FB8AC4C37EE610EC4158E01D3B0AA4, labels unchanged hash 3A760FD58270FE1B48E0D9879DC76113539434593292A521A0BD6BFC31314F46. Need in-game confirmation of GPU copying, UI refresh and both glyphs; no claim yet of visual success. The header font (spriteName empty) is deliberately not modified until live usage is known.

### 0.0.2 runtime failure and 0.0.3 correction

User-provided BepInEx log confirms Unity 2020 cannot instantiate the non-readable gui_atlas Texture2D: “No texture data available”, then destination dimension 0×0 and negative destination coordinates. This was our code, not existing mods. The original game assets remain untouched; the prior runtime clone was invalid. Version 0.0.3 allocates Texture2D with exact native dimensions/graphicsFormat, marks CPU copy non-readable before GPU transfer, and preserves filter/wrap/aniso settings. It performs GPU readback of original and patched atlas and compares every expected RGBA32 pixel (both possible readback row orientations); aborts before swapping material if readback or expected delta fails. This prevents false success even if Graphics.CopyTexture logs instead of throwing. Compiled and installed while game closed; original 100 labels are byte-identical. DLL SHA256 5BA9EFE686B0DC25F7BBD2E45835BB3E3BE932E04610068997F7425BC2166EC4. User retest pending.

## Runtime acceptance and clean selector (0.0.4)

0.0.3 log (26 Dec 03:39–03:40): Verified complete GPU atlas pixel diff before swapping material; Native Bulgarian glyph extension applied: 12 glyphs / 6 bitmap fonts (6 instances); Loaded bg pilot 100/10961. Owner provided a screenshot confirming both ѝ and Ѝ in the selector, normal original artwork and fully translated visible settings after refresh. Visual acceptance of the menu font achieved. 0.0.4 removes the diagnostic suffix from the native selector; original glyph extension code and the frozen 100 labels remain unchanged. Built and installed with old game closed. DLL SHA256 E0A8B1CDA119F72BCA6CC2E90A37CEA189486747C38E0C67DE714EEAA8233F8A. No original assets modified.
