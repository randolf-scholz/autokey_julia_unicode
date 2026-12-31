"""Verify that abbreviation coverage counts assigned single-character replacements."""

import pytest
from src.import_ucd import UnicodeBlock
from src.unicode_coverage import (
    BlockCoverage,
    read_aliases,
    read_assigned_points,
    render_chart,
    summarize_coverage,
    write_reports,
)


def test_coverage_counts_unique_assigned_characters(tmp_path):
    unicode_data = tmp_path / "UnicodeData.txt"
    unicode_data.write_text(
        "0370;GREEK CAPITAL LETTER HETA;Lu;0;L\n"
        "0371;GREEK SMALL LETTER HETA;Ll;0;L\n"
        "3400;<CJK Ideograph Extension A, First>;Lo;0;L\n"
        "3402;<CJK Ideograph Extension A, Last>;Lo;0;L\n"
        "D800;<High Surrogate, First>;Cs;0;L\n"
        "DB7F;<High Surrogate, Last>;Cs;0;L\n"
        "E000;<Private Use, First>;Co;0;L\n"
        "F8FF;<Private Use, Last>;Co;0;L\n",
        encoding="utf-8",
    )
    header = "code_points\tchars\ttab_completions\tunicode_name\n"
    julia = tmp_path / "julia"
    julia.mkdir()
    (julia / "icons.tsv").write_text(
        header
        + "U+03401\t㐁\t\\ideograph\tTEST IDEOGRAPH\n"
        + "U+0370\tͰ\t\tGREEK CAPITAL LETTER HETA\n",
        encoding="utf-8",
    )
    custom = tmp_path / "custom"
    custom.mkdir()
    (custom / "icons.tsv").write_text(
        header
        + "U+3401\t\t\\ideograph, \\another\tTEST IDEOGRAPH\n"
        + "U+0371, U+FE0F\tͱ️\t\\hetaemoji\tTEST SEQUENCE\n",
        encoding="utf-8",
    )
    greek = UnicodeBlock("Greek and Coptic", 0x370, 0x3FF)
    ideographs = UnicodeBlock("CJK Ideographs", 0x3400, 0x4DBF)

    points = read_assigned_points(unicode_data)
    aliases = read_aliases(tmp_path)
    coverage = summarize_coverage([greek, ideographs], points, aliases)

    assert points == [0x370, 0x371, 0x3400, 0x3401, 0x3402]
    assert aliases == {0x3401: {r"\ideograph", r"\another"}}
    assert coverage == [BlockCoverage(ideographs, covered=1, assigned=3)]


def test_reports_are_deterministic(tmp_path):
    block = UnicodeBlock("Test & Symbols", 0x2200, 0x22FF)
    later_block = UnicodeBlock("More Symbols", 0xFF00, 0xFFEF)
    coverage = [
        BlockCoverage(block, covered=3, assigned=4),
        BlockCoverage(later_block, covered=5, assigned=8),
    ]
    summary = tmp_path / "unicode-coverage.tsv"
    chart = tmp_path / "unicode-coverage.svg"

    write_reports(tmp_path, coverage)
    first_chart = chart.read_bytes()
    first_summary = summary.read_bytes()
    write_reports(tmp_path, coverage)

    assert summary.read_bytes() == first_summary
    assert chart.read_bytes() == first_chart
    assert first_summary.splitlines()[1] == (
        b"Test & Symbols\tU+2200\tU+22FF\t3\t4\t75.00%"
    )
    assert first_chart.index(b"[2200-22FF]") < first_chart.index(b"[FF00-FFEF]")
    assert b"8 unique code points across 2 blocks" in first_chart
    assert b"additional symbols" not in first_chart
    assert b"Test &amp; Symbols" in first_chart
    assert b'width="198.000"' in first_chart


@pytest.mark.parametrize(
    ("covered", "color"),
    [(49, "#ad7d00"), (50, "#0369a1"), (99, "#0369a1"), (100, "#15803d")],
)
def test_chart_colors_at_coverage_thresholds(covered, color):
    block = UnicodeBlock("Test Symbols", 0x2200, 0x22FF)
    chart = render_chart([BlockCoverage(block, covered=covered, assigned=100)])

    assert f'fill="{color}"' in chart


def test_chart_shows_only_selected_blocks_in_range_order():
    punctuation = UnicodeBlock("General Punctuation", 0x2000, 0x206F)
    number_forms = UnicodeBlock("Number Forms", 0x2150, 0x218F)
    box_drawing = UnicodeBlock("Box Drawing", 0x2500, 0x257F)
    chart = render_chart(
        [
            BlockCoverage(number_forms, covered=49, assigned=60),
            BlockCoverage(box_drawing, covered=60, assigned=128),
            BlockCoverage(punctuation, covered=43, assigned=111),
        ]
    )

    assert chart.index("[2000-206F]") < chart.index("[2150-218F]")
    assert "[2500-257F]" not in chart
    assert "Plus 60 additional symbols from 1 other block" in chart
