# Bundled data

| Directory                 | Contents                                                  |
|---------------------------|-----------------------------------------------------------|
| `snippets/`               | Shared TOML snippets for LaTeX, Markdown, and other text  |
| `autokey/`                | AutoKey scripts and JSON metadata templates               |
| `espanso/`                | Espanso script helpers                                    |
| `scipts`                  | Experimental AutoKey subscript and superscript script     |
| [icons/](icons/README.md) | Julia completions and custom Unicode abbreviations        |
| `reference/`              | Generated Unicode and LaTeX reference tables              |
| `schemas/`                | Shared JSON Schema for TSV format specifications          |

The installer uses `icons/` as its default collection root. Each immediate
subdirectory is one collection: `icons/julia/` contains Julia's tables, and
`icons/custom` contains custom abbreviations. All immediate `*.tsv`
files in a collection share an output directory and duplicate checks.

Shared snippets in `snippets/` use a `triggers` list and a `payload` string.
Store trigger strings without the completion character. AutoKey appends Space
by default, or Tab when configured. AutoKey scripts and their TOML metadata
live in `autokey/scripts/`. Espanso regex matches can call
helpers from `espanso/scripts/`.
[AutoKey asset sources](../docs/installation.md#asset-sources) and
[Espanso configuration](../docs/espanso.md)

The UCD importer writes per-block tables to `reference/ucd/blocks/`, a combined
`unicode.tsv`, and a `blocks.tsv` index. The LaTeX importer writes its mappings
to `reference/latex/latex2e.tsv`. The upstream Unicode files live in
`third_party/ucd/`.
[UCD source and export details](../third_party/README.md#unicode-character-database) ·
[LaTeX mappings](reference/latex/README.md)

[icons/schema.toml](icons/schema.toml) defines the format shared by completion
tables and UCD character tables. [reference/latex/schema.toml](reference/latex/schema.toml) defines
the LaTeX mapping format. Both reuse
[tsv-format.schema.json](schemas/tsv-format.schema.json) to validate the schema
files themselves.
