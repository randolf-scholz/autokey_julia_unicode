"""Exercise collection output and YAML quoting for literal replacements."""

from src.build_espanso import build_espanso


def test_build_preserves_aliases_and_replacement_whitespace(tmp_path):
    data = tmp_path / "data"
    icons = data / "icons" / "custom"
    icons.mkdir(parents=True)
    (icons / "symbols.tsv").write_text(
        "code_points\tchars\ttab_completions\tunicode_name\n"
        "U+0027\t'\t\\quote\tAPOSTROPHE\n"
        "U+0027\t'\t\\quote, \\apostrophe', \\comma,\tAPOSTROPHE\n"
        "U+007F\t\t\\del\tDELETE\n",
        encoding="utf-8",
    )
    snippets = data / "snippets" / "special"
    snippets.mkdir(parents=True)
    (snippets / "multiline.toml").write_text(
        'triggers = ["!multi"]\npayload = "\\n  first\\n\\tsecond\\n\\n"\n',
        encoding="utf-8",
    )
    (snippets / "tab.toml").write_text(
        'triggers = ["!tab"]\npayload = "\\t"\n', encoding="utf-8"
    )

    build = tmp_path / "build"
    build_espanso(data, build)

    assert sorted(
        path.relative_to(build).as_posix() for path in build.rglob("*.yml")
    ) == [
        "match/icons/custom.yml",
        "match/snippets/special.yml",
    ]
    assert (build / "match/icons/custom.yml").read_text(encoding="utf-8") == (
        "matches:\n"
        "  - triggers: ['\\quote ', '\\apostrophe'' ', '\\comma, ']\n"
        "    replace: ''''\n"
        "    label: 'APOSTROPHE'\n"
        "  - trigger: '\\del '\n"
        '    replace: "\\u007f"\n'
        "    label: 'DELETE'\n"
    )
    assert (build / "match/snippets/special.yml").read_text(encoding="utf-8") == (
        "matches:\n"
        "  - trigger: '!multi '\n"
        "    replace: |2+\n"
        "\n"
        "        first\n"
        "      \tsecond\n"
        "\n"
        "  - trigger: '!tab '\n"
        "    replace: '\t'\n"
    )
