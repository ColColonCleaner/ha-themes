"""Write tools/frontend_light_defaults.json from a checkout of home-assistant/frontend.

    python tools/extract_light_defaults.py <frontend checkout> <frontend tag>

For each variable that a dark block sets, the table holds its light-block value. The dark blocks
are in src/resources/theme/color/color.globals.ts, color/semantic.globals.ts and semantic.globals.ts.
The script prints each dark-block name that no light block defines, because an always-light theme
has no light value to set for it.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

OUT = pathlib.Path(__file__).resolve().parent / "frontend_light_defaults.json"
PAIRS = [  # (file under src/resources/theme, light block, dark block)
    ("color/color.globals.ts", "colorStyles", "darkColorStyles"),
    ("color/semantic.globals.ts", "semanticColorStyles", "darkSemanticColorStyles"),
    ("semantic.globals.ts", "semanticStyles", "darkSemanticStyles"),
]


def block(text: str, name: str) -> dict[str, str]:
    """Return each "--name: value" declaration in one css`...` block, with the value on one line."""
    m = re.search(r"export const " + re.escape(name) + r" = css`(.*?)`;", text, re.S)
    if not m:
        raise ValueError(f"block {name} not found")
    body = re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S)
    out = {}
    for decl in body.split(";"):
        mm = re.match(r"^(?:html\s*\{\s*)?--([a-zA-Z0-9_-]+)\s*:\s*(.*)$", decl.strip(), re.S)
        if mm:
            out[mm.group(1)] = " ".join(mm.group(2).split())
    return out


def extract(theme_dir: pathlib.Path) -> tuple[dict[str, str], list[str]]:
    """Return the light value for each dark-block variable, and the dark-block names with none."""
    result, missing = {}, []
    for rel, light_name, dark_name in PAIRS:
        text = (theme_dir / rel).read_text(encoding="utf-8")
        light, dark = block(text, light_name), block(text, dark_name)
        for key in dark:
            if key in light:
                result[key] = light[key]
            else:
                missing.append(f"{rel}:{key}")
    return dict(sorted(result.items())), missing


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    checkout, tag = pathlib.Path(argv[0]), argv[1]
    variables, missing = extract(checkout / "src" / "resources" / "theme")
    for name in missing:
        print("no light value:", name)
    doc = {
        "source": f"home-assistant/frontend tag {tag}: src/resources/theme/"
                  "color/color.globals.ts, color/semantic.globals.ts and semantic.globals.ts",
        "purpose": "Each variable that a dark block sets, with its light-block value. In dark mode the frontend "
                   "applies the dark blocks before a theme's own variables, so an always-light theme sets each one.",
        "variables": variables,
    }
    OUT.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT.name}: {len(variables)} variables, {len(missing)} with no light value")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
