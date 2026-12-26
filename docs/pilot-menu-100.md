# Menu-only pilot: 100 entries (26 December 2026)

Scope amended by owner: exactly 100 menu/UI keys, no dialogue; direct translation by Sia first, preserve independently before querying any local models, then compare BgGPT and Hy-MT3 on identical English strings. No further texts until owner reviews. Glyph test is the separate native language option display, Български (ѝЍ), not an extra translated record.

The 100-key sample is frozen in ignored translation-work/pilot-menu-100/input.jsonl (SHA256 180f2ea0b9e13bb50b7e7e43344f420f99ba8e22cede8a84ad729b84208a97aa). Direct labels frozen before either model (direct-siya.jsonl SHA256 24f45212896c4d3da39953769f5ccf489ca57165e2f2da1a51ac52a2acb5e2ea). Exactly 100 distinct source IDs, no alias shadowing, no broken placeholders or line-end counts. Both model runs used identical system style and ID context, no official references, temperature 0, think false. Direct version used official reference/context. This is a workflow comparison, not an identical-context model benchmark.

| Version | Outputs | Execution errors | Broken markers | Newline count mismatch | Duration |
|---|---:|---:|---:|---:|---:|
| Direct Sia | 100 | 0 | 0 | 0 | ~61 seconds from request to frozen draft, includes source selection and setup; not measured active translation time |
| BgGPT-4 27B IQ3_S | 100 | 0 | 1 | 0 | 45.009 s |
| Hy-MT3 30B-A3B IQ3_S | 100 | 0 | 1 | 0 | 21.109 s |

BgGPT agrees verbatim with Sia on 49 rows; Hy-MT3 on 43, both models agree on 54. These are not a quality score. Both models mishandled (speak). User can review all 100 in comparison.html with independent stable random order and reveal/export ratings; comparison.csv is unblinded.

Plugin 0.0.1: own GJL bg resource clone plus language selector registration. Built net472 against existing game and BepInEx 5.4.21 x86; 0 compiler warnings/errors. Staged package validates all 100 source IDs and matches frozen direct text, no ML output deployed. Test glyph appears only in selector. Installed two files in a new dedicated plugin folder, 26 Dec ~03:14, while game closed. Existing BepInEx/game files/other mods and saves unchanged. DLL SHA256 7B99D043154CEE70FB24B4215533DF5F2600A48B58EE7C1E72CD4DD45F961A02, labels SHA256 3A760FD58270FE1B48E0D9879DC76113539434593292A521A0BD6BFC31314F46.

Runtime acceptance pending: launch, no relevant BepInEx errors, bg option, choose Bulgarian, actual UI renders, ѝ/Ѝ glyphs, switch English or another native language and back, close/restart, settings persist. Do not claim all strings or font coverage based on compilation.