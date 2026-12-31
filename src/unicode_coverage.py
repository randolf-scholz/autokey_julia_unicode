"""Report single-character abbreviation coverage for the bundled Unicode blocks."""

import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
from html import escape
from pathlib import Path
from typing import NamedTuple

if __package__:
    from .import_ucd import PROJECT_DIR, UCD_DIR, UnicodeBlock, read_blocks, write_tsv
    from .install_autokey import load_icons
else:
    from import_ucd import PROJECT_DIR, UCD_DIR, UnicodeBlock, read_blocks, write_tsv
    from install_autokey import load_icons

ICONS_DIR = PROJECT_DIR / "data" / "icons"
DOCS_DIR = PROJECT_DIR / "docs"
CHART_REQUIRED_BLOCKS = frozenset(
    {
        0x0080,  # Latin-1 Supplement
        0x0300,  # Combining Diacritical Marks
        0x0370,  # Greek and Coptic
        0x2000,  # General Punctuation
        0x2070,  # Superscripts and Subscripts
        0x20D0,  # Combining Diacritical Marks for Symbols
        0x2100,  # Letterlike Symbols
        0x2150,  # Number Forms
        0x2190,  # Arrows
        0x2200,  # Mathematical Operators
        0x2300,  # Miscellaneous Technical
        0x2460,  # Enclosed Alphanumerics
        0x25A0,  # Geometric Shapes
        0x2600,  # Miscellaneous Symbols
        0x2700,  # Dingbats
        0x27C0,  # Miscellaneous Mathematical Symbols-A
        0x27F0,  # Supplemental Arrows-A
        0x2900,  # Supplemental Arrows-B
        0x2980,  # Miscellaneous Mathematical Symbols-B
        0x2A00,  # Supplemental Mathematical Operators
        0x2B00,  # Miscellaneous Symbols and Arrows
        0xFE50,  # Small Form Variants
        0xFF00,  # Halfwidth and Fullwidth Forms
        0x1D400,  # Mathematical Alphanumeric Symbols
        0x1F300,  # Miscellaneous Symbols and Pictographs
        0x1F600,  # Emoticons
        0x1F900,  # Supplemental Symbols and Pictographs
        0x1FA70,  # Symbols and Pictographs Extended-A
    }
)


class BlockCoverage(NamedTuple):
    """Counts for a block with at least one abbreviated character."""

    block: UnicodeBlock
    covered: int
    assigned: int

    @property
    def fraction(self) -> float:
        """Return the share of assigned code points with an abbreviation."""
        return self.covered / self.assigned


def read_assigned_points(path: Path) -> list[int]:
    """Read assigned code points in order, expanding compressed UCD ranges."""
    points = []
    range_start: int | None = None
    with path.open(encoding="utf-8") as source:
        for line in source:
            point_text, name, category, _ = line.split(";", maxsplit=3)
            if category in {"Cn", "Co", "Cs"}:
                continue
            point = int(point_text, 16)
            if name.endswith(", First>"):
                range_start = point
            elif name.endswith(", Last>"):
                if range_start is None:
                    raise ValueError(f"{path}: missing range start for U+{point:04X}")
                points.extend(range(range_start, point + 1))
                range_start = None
            else:
                points.append(point)
    return points


def read_aliases(icons_dir: Path) -> dict[int, set[str]]:
    """Collect distinct aliases for single-code-point replacements."""
    aliases: defaultdict[int, set[str]] = defaultdict(set)
    for collection in ("julia", "custom"):
        for table in sorted((icons_dir / collection).glob("*.tsv")):
            for icon in load_icons(table):
                if icon.abbreviations and len(icon.char) == 1:
                    aliases[ord(icon.char)].update(icon.abbreviations.split(", "))
    return dict(aliases)


def points_in_block(points: list[int], block: UnicodeBlock) -> list[int]:
    """Select the assigned code points inside an inclusive block range."""
    return points[bisect_left(points, block.start) : bisect_right(points, block.end)]


def summarize_coverage(
    blocks: list[UnicodeBlock], points: list[int], aliases: dict[int, set[str]]
) -> list[BlockCoverage]:
    """Count coverage in Unicode range order, omitting blocks with zero coverage."""
    coverage = []
    for block in blocks:
        assigned = points_in_block(points, block)
        covered = sum(point in aliases for point in assigned)
        if covered:
            coverage.append(BlockCoverage(block, covered, len(assigned)))
    return coverage


def render_chart(coverage: list[BlockCoverage]) -> str:
    """Render an SVG chart of the selected blocks."""
    total = sum(row.covered for row in coverage)
    summary = f"{total:,} unique code points across {len(coverage):,} blocks"
    rows = sorted(
        (row for row in coverage if row.block.start in CHART_REQUIRED_BLOCKS),
        key=lambda row: row.block.start,
    )
    remaining_blocks = len(coverage) - len(rows)
    height = 50 + 27 * len(rows) + (24 if remaining_blocks else 0)
    lines = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" width="800" '
            f'height="{height}" viewBox="0 0 800 {height}" role="img" '
            'aria-labelledby="title total description">'
        ),
        '  <title id="title">Unicode abbreviation coverage by block</title>',
        (
            '  <desc id="description">Blocks are shown in Unicode range order. '
            "Bars show the share of assigned characters with an abbreviation.</desc>"
        ),
        (
            f'  <rect x="0.5" y="0.5" width="799" height="{height - 1}" rx="10" '
            'fill="#f8fafc" stroke="#cbd5e1"/>'
        ),
        '  <g font-family="system-ui, sans-serif" font-size="12" fill="#475569">',
        (
            '    <text id="total" x="20" y="24" font-size="14" font-weight="600" '
            f'fill="#0f172a">{summary}</text>'
        ),
        '    <text x="407" y="24">0%</text>',
        '    <text x="539" y="24" text-anchor="middle">50%</text>',
        '    <text x="671" y="24" text-anchor="end">100%</text>',
        "  </g>",
        '  <g font-family="system-ui, sans-serif" font-size="13" fill="#0f172a">',
    ]
    for index, row in enumerate(rows):
        y = 49 + 27 * index
        fill_width = 264 * row.fraction
        if row.covered == row.assigned:
            fill_color = "#15803d"
        elif row.fraction < 0.5:
            fill_color = "#ad7d00"
        else:
            fill_color = "#0369a1"
        block_range = f"[{row.block.start:04X}-{row.block.end:04X}]"
        lines.extend(
            [
                (
                    f'    <text x="20" y="{y}" font-family="monospace" '
                    f'font-size="12" fill="#475569">{block_range}</text>'
                ),
                f'    <text x="137" y="{y}">{escape(row.block.name)}</text>',
                (
                    f'    <rect x="407" y="{y - 11}" width="264" height="12" '
                    'rx="3" fill="#dbe4ed"/>'
                ),
                (
                    f'    <rect x="407" y="{y - 11}" width="{fill_width:.3f}" '
                    f'height="12" rx="3" fill="{fill_color}"/>'
                ),
                (
                    f'    <text x="780" y="{y}" text-anchor="end">'
                    f"{row.covered:,} / {row.assigned:,}</text>"
                ),
            ]
        )
    if remaining_blocks:
        remaining_symbols = total - sum(row.covered for row in rows)
        symbol_label = "symbol" if remaining_symbols == 1 else "symbols"
        block_label = "block" if remaining_blocks == 1 else "blocks"
        lines.extend(
            [
                (f'    <path d="M20 {height - 36}H780" stroke="#cbd5e1" fill="none"/>'),
                (
                    f'    <text x="20" y="{height - 17}" fill="#475569">'
                    f"Plus {remaining_symbols:,} additional {symbol_label} from "
                    f"{remaining_blocks:,} other {block_label}</text>"
                ),
            ]
        )
    return "\n".join([*lines, "  </g>", "</svg>", ""])


def write_reports(output_dir: Path, coverage: list[BlockCoverage]) -> None:
    """Write the full block summary and the README chart."""
    write_tsv(
        output_dir / "unicode-coverage.tsv",
        (
            (
                row.block.name,
                f"U+{row.block.start:04X}",
                f"U+{row.block.end:04X}",
                str(row.covered),
                str(row.assigned),
                f"{row.fraction:.2%}",
            )
            for row in coverage
        ),
        header=("block", "start", "end", "covered", "assigned", "coverage"),
    )
    (output_dir / "unicode-coverage.svg").write_text(
        render_chart(coverage), encoding="utf-8", newline="\n"
    )


def main() -> None:
    """Generate the reports or print a block's abbreviated and uncovered characters."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--block", help="Print aliases for a covered Unicode block.")
    args = parser.parse_args()
    blocks = read_blocks(UCD_DIR / "Blocks.txt")
    points = read_assigned_points(UCD_DIR / "UnicodeData.txt")
    aliases = read_aliases(ICONS_DIR)
    coverage = summarize_coverage(blocks, points, aliases)
    if args.block is None:
        write_reports(DOCS_DIR, coverage)
        return

    block = next(
        (
            row.block
            for row in coverage
            if row.block.name.casefold() == args.block.casefold()
        ),
        None,
    )
    if block is None:
        parser.error(f"no block with abbreviation coverage named {args.block!r}")

    print("code_point\tcharacter\taliases")
    for point in points_in_block(points, block):
        character = chr(point) if point >= 0x20 and not 0x7F <= point <= 0x9F else ""
        completions = ", ".join(sorted(aliases.get(point, ())))
        print(f"U+{point:04X}\t{character}\t{completions}")


if __name__ == "__main__":
    main()
