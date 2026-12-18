#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12.3"
# ///
"""Build Espanso match files from the bundled icon and snippet collections."""

import argparse
import json
import re
import shutil
import tomllib
from collections.abc import Iterable, Iterator
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Final, NamedTuple

if __package__:
    from .install_autokey import load_icons, parse_codepoints, str_to_codepoints
else:
    from install_autokey import load_icons, parse_codepoints, str_to_codepoints

PROJECT_DIR: Final[Path] = Path(__file__).resolve().parents[1]
DATA_DIR: Final[Path] = PROJECT_DIR / "data"
BUILD_DIR: Final[Path] = PROJECT_DIR / "build" / "espanso"
YAML_ESCAPED: Final = re.compile(
    r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u2028\u2029\ufffe\uffff]"
)


class Match(NamedTuple):
    """Literal triggers, replacement, and an optional Espanso search label."""

    triggers: list[str]
    replacement: str
    label: str | None = None


def icon_matches(collection: Path) -> Iterable[Match]:
    """Combine aliases for the same Unicode replacement within a collection."""
    matches: dict[str, Match] = {}
    for path in sorted(collection.glob("*.tsv")):
        for icon in load_icons(path):
            if not icon.abbreviations:
                continue
            if parse_codepoints(icon.ucode) != str_to_codepoints(icon.char):
                raise ValueError(f"{icon.source}: code_points do not match chars")
            match = matches.setdefault(
                icon.char, Match([], icon.char, icon.description)
            )
            match.triggers.extend(
                f"{alias} " for alias in icon.abbreviations.split(", ")
            )
    return matches.values()


def snippet_matches(collection: Path) -> Iterator[Match]:
    """Read text snippets and append Space to their triggers."""
    for path in sorted(collection.rglob("*.toml")):
        with path.open("rb") as file:
            data = tomllib.load(file)
        triggers = data.get("triggers")
        replacement = data.get("payload")
        label = data.get("description")
        if not isinstance(triggers, list) or not all(
            isinstance(trigger, str) and trigger for trigger in triggers
        ):
            raise TypeError(f"{path}: triggers must be a list of nonempty strings")
        if not isinstance(replacement, str):
            raise TypeError(f"{path}: payload must be a string")
        if label is not None and not isinstance(label, str):
            raise TypeError(f"{path}: description must be a string")
        if triggers:
            yield Match([f"{trigger} " for trigger in triggers], replacement, label)


def yaml_scalar(value: str, *, indent: int | None = None) -> str:
    """Quote a value, using a literal block for newlines if indentation is supplied."""
    if YAML_ESCAPED.search(value) or (indent is None and "\n" in value):
        # JSON string escapes are also valid in YAML double-quoted scalars.
        return YAML_ESCAPED.sub(
            lambda match: f"\\u{ord(match[0]):04x}",
            json.dumps(value, ensure_ascii=False),
        )
    if indent is not None and "\n" in value:
        trailing_newline = value.endswith("\n")
        indicator = "|2+" if trailing_newline else "|2-"
        lines = value.removesuffix("\n").split("\n")
        padding = " " * (indent + 2)
        return "\n".join(
            [indicator, *(padding + line if line else "" for line in lines)]
        )
    return "'" + value.replace("'", "''") + "'"


def write_match_file(path: Path, matches: Iterable[Match]) -> None:
    """Write one Espanso match set with single-quoted inline values."""
    lines = ["matches:"]
    for match in matches:
        triggers = list(dict.fromkeys(match.triggers))
        if len(triggers) == 1:
            lines.append(f"  - trigger: {yaml_scalar(triggers[0])}")
        else:
            aliases = ", ".join(yaml_scalar(trigger) for trigger in triggers)
            lines.append(f"  - triggers: [{aliases}]")
        lines.append(f"    replace: {yaml_scalar(match.replacement, indent=4)}")
        if match.label is not None:
            lines.append(f"    label: {yaml_scalar(match.label, indent=4)}")

    path.write_text(
        "\n".join(lines) + "\n" if len(lines) > 1 else "matches: []\n", encoding="utf-8"
    )


def build_espanso(data_dir: Path = DATA_DIR, build_dir: Path = BUILD_DIR) -> None:
    """Generate one YAML file per source collection under the build's match folder."""
    match_dir = build_dir / "match"
    if build_dir.is_symlink() or match_dir.is_symlink():
        raise OSError(
            f"Espanso build and match directories must not be symlinks: {match_dir}"
        )
    build_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".matches-", dir=build_dir) as temporary:
        staged = Path(temporary) / "match"
        for family, read_matches in (
            ("icons", icon_matches),
            ("snippets", snippet_matches),
        ):
            (staged / family).mkdir(parents=True)
            for collection in sorted((data_dir / family).iterdir()):
                if collection.is_dir():
                    write_match_file(
                        staged / family / f"{collection.name}.yml",
                        read_matches(collection),
                    )
        if match_dir.exists():
            shutil.rmtree(match_dir)
        staged.rename(match_dir)


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    build_espanso()
    print(f"Built Espanso matches in {BUILD_DIR / 'match'}")
