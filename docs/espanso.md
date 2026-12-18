# Espanso

## Configuration

Run `espanso path` to locate the configuration directory. Espanso 2 uses
`config/default.yml` for global options such as the expansion backend and
shortcuts. Other files under `config/` can override those options for specific
apps. The default snippet file is `match/base.yml`, which `espanso edit` opens.
[Espanso configuration basics](https://espanso.org/docs/configuration/basics/)

Each match set has a top-level `matches` list. A basic entry has a `trigger`
and a `replace` string. Use `triggers` for aliases and a YAML block scalar for
multiline replacements. Espanso loads `.yml` files under `match/` by default.
Files whose names begin with `_` can be loaded explicitly with `imports`.
[Match syntax](https://espanso.org/docs/matches/basics/),
[organizing matches](https://espanso.org/docs/matches/organizing-matches/)

Python helpers invoked by regex matches belong in `data/espanso/scripts/`.
Espanso can pass named regex captures to a helper and use its standard output
as the replacement. [Script directory](../data/espanso/scripts/README.md),
[Espanso regex arguments](https://espanso.org/docs/matches/regex-triggers/#arguments)

## Building matches

Run `just build-espanso` from the repository root, or run
`python src/build_espanso.py` with Python 3.12.3 or later. The build writes
one YAML file per icon or snippet collection under `build/espanso/match/`.
It appends Space to each trigger and combines icon aliases that expand to the
same replacement within a collection.

The generated files use inline arrays for trigger aliases, single quotes for
inline text, and literal YAML blocks for multiline replacements. Characters
such as DEL use double-quoted YAML escapes. The build writes files locally,
including the optional newline and tab snippets, without changing your Espanso
configuration.

## Espanso Hub package coverage

Three packages cover broad sets of Unicode math symbols and use different
trigger conventions. Install one with `espanso install <package>`.
[Espanso package commands](https://espanso.org/docs/packages/basics/)

- `julia-completions` 1.12.0 publishes Julia REPL LaTeX and emoji completions
  with a literal trailing space in each trigger. [Hub listing](https://hub.espanso.org/julia-completions/),
  [match YAML](https://github.com/espanso/hub/blob/c00b6c5f5392438ecf57e747ffecc906526ae4da/packages/julia-completions/1.12.0/package.yml)
- `espanso-latex` 0.2.1 maps LaTeX commands from `unicode-math` and uses
  Espanso's `word: true` setting. [Hub listing](https://hub.espanso.org/espanso-latex/),
  [match YAML](https://github.com/espanso/hub/blob/c00b6c5f5392438ecf57e747ffecc906526ae4da/packages/espanso-latex/0.2.1/package.yml)
- `lean-symbols` 1.0.0 uses Lean 4's VS Code abbreviations with Space, Tab,
  or a trailing backslash. [Hub listing](https://hub.espanso.org/lean-symbols/),
  [match YAML](https://github.com/espanso/hub/blob/c00b6c5f5392438ecf57e747ffecc906526ae4da/packages/lean-symbols/1.0.0/package.yml)

Other Hub packages include `lean` for space-terminated Lean abbreviations,
`math-symbols` and `tholzschuh-maths` for curated math sets, and
`arrows-and-pointers` for directional symbols.
[Lean](https://hub.espanso.org/lean/),
[Math symbols based on Latex](https://hub.espanso.org/math-symbols/),
[Tim's math snippets](https://hub.espanso.org/tholzschuh-maths/),
[Arrows and Pointers](https://hub.espanso.org/arrows-and-pointers/)

✅️ means every assigned code point in the range is covered, ⚠️ means some
are covered, and ❌️ means none are covered. Counts show distinct code points
produced by the published `replace` strings out of the assigned code points in
Unicode 17.0. A standalone character counts with or without a text or emoji
presentation selector. A space echoed by a Lean trigger is ignored. The emoji
rows measure single-character coverage. Multi-character emoji sequences, such
as flags and skin tone combinations, are outside that count.
[Unicode 17.0 blocks](https://www.unicode.org/Public/17.0.0/ucd/Blocks.txt),
[Unicode 17.0 character data](https://www.unicode.org/Public/17.0.0/ucd/UnicodeData.txt)

| Range                                                  | `julia-completions` | `espanso-latex` | `lean-symbols` |
|--------------------------------------------------------|---------------------|-----------------|----------------|
| U+02B0–U+02FF Spacing Modifier Letters                 | ⚠️ 21/80            | ❌️              | ⚠️ 14/80       |
| U+0300–U+036F Combining Diacritical Marks              | ⚠️ 27/112           | ⚠️ 20/112       | ⚠️ 1/112       |
| U+0370–U+03FF Greek and Coptic                         | ⚠️ 68/135           | ⚠️ 59/135       | ⚠️ 85/135      |
| U+1D00–U+1D7F Phonetic Extensions                      | ⚠️ 46/128           | ❌️              | ⚠️ 57/128      |
| U+1D80–U+1DBF Phonetic Extensions Supplement           | ⚠️ 6/64             | ❌️              | ⚠️ 36/64       |
| U+2000–U+206F General Punctuation                      | ⚠️ 33/111           | ⚠️ 23/111       | ⚠️ 33/111      |
| U+2070–U+209F Superscripts and Subscripts              | ✅️ 42/42            | ❌️              | ⚠️ 41/42       |
| U+20D0–U+20FF Combining Diacritical Marks for Symbols  | ⚠️ 20/33            | ⚠️ 20/33        | ❌️             |
| U+2100–U+214F Letterlike Symbols                       | ⚠️ 57/80            | ⚠️ 52/80        | ⚠️ 47/80       |
| U+2150–U+218F Number Forms                             | ⚠️ 17/60            | ❌️              | ⚠️ 13/60       |
| U+2190–U+21FF Arrows                                   | ⚠️ 103/112          | ⚠️ 103/112      | ⚠️ 75/112      |
| U+2200–U+22FF Mathematical Operators                   | ⚠️ 251/256          | ✅️ 256/256      | ⚠️ 214/256     |
| U+2300–U+23FF Miscellaneous Technical                  | ⚠️ 56/256           | ⚠️ 76/256       | ⚠️ 13/256      |
| U+2460–U+24FF Enclosed Alphanumerics                   | ⚠️ 2/160            | ❌️              | ⚠️ 1/160       |
| U+2500–U+257F Box Drawing                              | ⚠️ 4/128            | ⚠️ 1/128        | ⚠️ 4/128       |
| U+2580–U+259F Block Elements                           | ⚠️ 8/32             | ⚠️ 8/32         | ❌️             |
| U+25A0–U+25FF Geometric Shapes                         | ✅️ 96/96            | ✅️ 96/96        | ⚠️ 33/96       |
| U+2600–U+26FF Miscellaneous Symbols                    | ⚠️ 84/256           | ⚠️ 40/256       | ⚠️ 20/256      |
| U+2700–U+27BF Dingbats                                 | ⚠️ 35/192           | ⚠️ 8/192        | ⚠️ 10/192      |
| U+27C0–U+27EF Miscellaneous Mathematical Symbols-A     | ⚠️ 17/48            | ⚠️ 43/48        | ⚠️ 11/48       |
| U+27F0–U+27FF Supplemental Arrows-A                    | ⚠️ 13/16            | ✅️ 16/16        | ⚠️ 6/16        |
| U+2900–U+297F Supplemental Arrows-B                    | ⚠️ 93/128           | ✅️ 128/128      | ⚠️ 2/128       |
| U+2980–U+29FF Miscellaneous Mathematical Symbols-B     | ⚠️ 56/128           | ✅️ 128/128      | ⚠️ 4/128       |
| U+2A00–U+2AFF Supplemental Mathematical Operators      | ⚠️ 217/256          | ✅️ 256/256      | ⚠️ 11/256      |
| U+2B00–U+2BFF Miscellaneous Symbols and Arrows         | ⚠️ 68/254           | ⚠️ 64/254       | ⚠️ 2/254       |
| U+1D400–U+1D7FF Mathematical Alphanumeric Symbols      | ✅️ 996/996          | ✅️ 996/996      | ⚠️ 360/996     |
| U+1EE00–U+1EEFF Arabic Mathematical Alphabetic Symbols | ❌️                  | ⚠️ 2/143        | ❌️             |
| U+1F1E6–U+1F1FF Regional Indicator Symbols             | ❌️                  | ❌️              | ❌️             |
| U+1F300–U+1F5FF Miscellaneous Symbols and Pictographs  | ⚠️ 559/768          | ❌️              | ❌️             |
| U+1F600–U+1F64F Emoticons                              | ✅️ 80/80            | ❌️              | ❌️             |
| U+1F650–U+1F67F Ornamental Dingbats                    | ❌️                  | ❌️              | ❌️             |
| U+1F680–U+1F6FF Transport and Map Symbols              | ⚠️ 92/119           | ❌️              | ⚠️ 3/119       |
| U+1F780–U+1F7FF Geometric Shapes Extended              | ⚠️ 13/103           | ❌️              | ❌️             |
| U+1F800–U+1F8FF Supplemental Arrows-C                  | ❌️                  | ❌️              | ❌️             |
| U+1F900–U+1F9FF Supplemental Symbols and Pictographs   | ⚠️ 238/256          | ❌️              | ❌️             |
| U+1FA00–U+1FA6F Chess Symbols                          | ❌️                  | ❌️              | ❌️             |
| U+1FA70–U+1FAFF Symbols and Pictographs Extended-A     | ⚠️ 107/120          | ❌️              | ❌️             |
