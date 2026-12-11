#!/usr/bin/env python3
"""Generate one blueprint per language from src/blueprint.template.yaml.

Usage:
    python scripts/build.py          # write blueprints/automation/*.yaml and the README tables
    python scripts/build.py --check  # fail if the generated files are stale

The template holds the logic once. Each file in src/i18n/ holds only text,
so every language runs exactly the same automation.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

import yaml

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "src" / "blueprint.template.yaml"
I18N_DIR = ROOT / "src" / "i18n"
OUT_DIR = ROOT / "blueprints" / "automation"
REFERENCE_LANG = "en"
TOKEN = re.compile(r"@@([a-z_]+)@@")
HEADER = (
    "# GENERATED FILE - DO NOT EDIT.\n"
    "# Source: src/blueprint.template.yaml + src/i18n/{lang}.yaml (scripts/build.py)\n"
)
PLACEHOLDERS = ("{installed}", "{latest}", "{required}", "{reasons}", "{sources}")
READMES = (ROOT / "README.md", ROOT / "README.it.md")
TABLE_START = "<!-- languages:start -->"
TABLE_END = "<!-- languages:end -->"
REPO_BLOB = "https://github.com/thekoma/ha-security-auto-update/blob/main/blueprints/automation"
IMPORT_URL = "https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url="


class _BlueprintLoader(yaml.SafeLoader):
    """SafeLoader that accepts Home Assistant's !input tag."""


_BlueprintLoader.add_constructor("!input", lambda loader, node: loader.construct_scalar(node))


def load_strings(path: Path) -> dict[str, str]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not all(isinstance(v, str) for v in data.values()):
        raise ValueError(f"{path.name}: every value must be a string")
    return data


def placeholders_in(text: str) -> list[str]:
    return sorted(p for p in PLACEHOLDERS if p in text)


def validate(lang: str, strings: dict[str, str], reference: dict[str, str]) -> None:
    missing = reference.keys() - strings.keys()
    extra = strings.keys() - reference.keys()
    if missing or extra:
        raise ValueError(f"{lang}: missing keys {sorted(missing)}, unknown keys {sorted(extra)}")
    for key, ref_text in reference.items():
        if placeholders_in(strings[key]) != placeholders_in(ref_text):
            raise ValueError(f"{lang}.{key}: placeholders differ from {REFERENCE_LANG}")
        if key.startswith("msg_") and ("{{" in strings[key] or "{%" in strings[key]):
            raise ValueError(f"{lang}.{key}: template syntax is not allowed in messages")


def render(template: str, lang: str, strings: dict[str, str]) -> str:
    def substitute(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in strings:
            raise KeyError(f"{lang}: template token @@{key}@@ has no translation")
        return json.dumps(strings[key], ensure_ascii=False)

    body = TOKEN.sub(substitute, template).replace("%%lang%%", lang)
    output = HEADER.format(lang=lang) + body
    yaml.load(output, Loader=_BlueprintLoader)  # must stay valid YAML
    return output


def language_table(languages: dict[str, str]) -> str:
    rows = ["| Language | Code | Import | File |", "|---|---|---|---|"]
    for lang, label in languages.items():
        blob = f"{REPO_BLOB}/security_auto_update_{lang}.yaml"
        rows.append(f"| {label} | `{lang}` | [Import]({IMPORT_URL}{quote(blob, safe='')}) | [YAML]({blob}) |")
    return "\n".join(rows)


def with_table(readme: str, table: str) -> str:
    start, end = readme.index(TABLE_START), readme.index(TABLE_END)
    return f"{readme[: start + len(TABLE_START)]}\n{table}\n{readme[end:]}"


def build() -> dict[Path, str]:
    template = TEMPLATE.read_text(encoding="utf-8")
    reference = load_strings(I18N_DIR / f"{REFERENCE_LANG}.yaml")
    outputs: dict[Path, str] = {}
    languages: dict[str, str] = {}
    for path in sorted(I18N_DIR.glob("*.yaml"), key=lambda p: (p.stem != REFERENCE_LANG, p.stem)):
        lang = path.stem
        strings = load_strings(path)
        validate(lang, strings, reference)
        outputs[OUT_DIR / f"security_auto_update_{lang}.yaml"] = render(template, lang, strings)
        languages[lang] = strings["language"]
    table = language_table(languages)
    for readme in READMES:
        outputs[readme] = with_table(readme.read_text(encoding="utf-8"), table)
    return outputs


def main() -> int:
    check = "--check" in sys.argv[1:]
    outputs = build()
    orphans = sorted(set(OUT_DIR.glob("*.yaml")) - outputs.keys())
    if check:
        stale = [p for p, text in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        for path in stale + orphans:
            print(f"out of date: {path.relative_to(ROOT)}", file=sys.stderr)
        if stale or orphans:
            print("Run: python scripts/build.py", file=sys.stderr)
            return 1
        print(f"{len(outputs) - len(READMES)} blueprints and {len(READMES)} READMEs up to date")
        return 0
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for path in orphans:
        path.unlink()
    for path, text in outputs.items():
        path.write_text(text, encoding="utf-8")
    print(f"wrote {len(outputs) - len(READMES)} blueprints and {len(READMES)} READMEs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
