"""Build themes/ha-themes.yaml from the palette tables in this file.

The repository holds one generated file, so that the Marketplace installs every theme into one
folder, /config/themes/ha-themes/. Each theme family is a set of palette tables here.

    python tools/build_theme.py            write the theme file
    python tools/build_theme.py --check    exit 1 when the theme file differs from a fresh build

The file holds two themes:
- "Sage and Linen" follows the user's or the device's light or dark setting. Its dark mode is
  "Evening Fern".
- "Sage and Linen Day" is always light, also on a dashboard view whose user has dark mode on.

A view theme takes the user's dark setting (src/panels/lovelace/views/hui-view-container.ts and
src/common/dom/apply_themes_on_element.ts in home-assistant/frontend 20261125.4). In dark mode the
frontend applies its own dark variables first, then the theme's base and its "dark" mode. So the
Day theme's "dark" mode holds the light values of each variable that a frontend dark block sets,
from tools/frontend_light_defaults.json, and then the theme's own light colors.

Each mode sets the 23 named colors twice: as "<name>-color", which tiles, badges and Home
Assistant's state colors read, and as "mush-rgb-<name>", which Mushroom cards read. Mushroom
never reads "<name>-color" (src/utils/theme.ts in piitaya/lovelace-mushroom v5.4.0), so a theme
that sets only one set leaves the other card family in its default colors.

Only the Python standard library is needed.
"""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "themes" / "ha-themes.yaml"
LIGHT_DEFAULTS = pathlib.Path(__file__).resolve().parent / "frontend_light_defaults.json"

# A dark block sets --map-filter, and no light block does. ha-map.ts sets its own value for its
# mode, so this value only keeps the dark filter away from a map in the Day theme.
DAY_EXTRA = {"map-filter": "invert(0)"}

NAMES = ["red", "pink", "purple", "deep-purple", "indigo", "blue", "light-blue", "cyan", "teal",
         "green", "light-green", "lime", "yellow", "amber", "orange", "deep-orange", "brown",
         "light-grey", "grey", "dark-grey", "blue-grey", "black", "white"]

# The named colors. Each one is a muted earth or plant tone that replaces a bright Material color.
NAMED = {
    "light": {
        "red": "#B4533C", "pink": "#C0807F", "purple": "#8C789E", "deep-purple": "#6E5A85",
        "indigo": "#5A678A", "blue": "#5B819E", "light-blue": "#7FA4B8", "cyan": "#6E9E99",
        "teal": "#4C8579", "green": "#6A8756", "light-green": "#93A86E", "lime": "#AEB15F",
        "yellow": "#D6B65A", "amber": "#D29A3C", "orange": "#C98445", "deep-orange": "#B9653D",
        "brown": "#86674B", "light-grey": "#CBC4B6", "grey": "#9E9789", "dark-grey": "#67625A",
        "blue-grey": "#788688", "black": "#2F2B25", "white": "#FFFDF7",
    },
    "dark": {
        "red": "#D07058", "pink": "#D49A98", "purple": "#A895B8", "deep-purple": "#9A86B3",
        "indigo": "#8693B3", "blue": "#84A5BE", "light-blue": "#A2C0CF", "cyan": "#8DB8B2",
        "teal": "#79A89D", "green": "#8FAA78", "light-green": "#A9BE84", "lime": "#C4C680",
        "yellow": "#E3C66E", "amber": "#E0AA52", "orange": "#D99A62", "deep-orange": "#D07E5A",
        "brown": "#B08B6A", "light-grey": "#D9D2C4", "grey": "#A8A193", "dark-grey": "#8C867B",
        "blue-grey": "#9AA8A9", "black": "#1A1814", "white": "#F5F1E8",
    },
}

# Each mode's base colors. Light is "Sage and Linen", dark is "Evening Fern".
BASE = {
    "light": {
        "primary-color": "#5F7651",
        "accent-color": "#A06A45",
        "primary-background-color": "#F2EDE2",
        "secondary-background-color": "#E9E2D3",
        "card-background-color": "#FBF8F1",
        "clear-background-color": "#FBF8F1",
        "primary-text-color": "#3B382F",
        "secondary-text-color": "#6F685B",
        "text-primary-color": "#FBF8F1",
        "text-light-primary-color": "#3B382F",
        "disabled-text-color": "#ADA595",
        "disabled-color": "#CBC4B6",
        "divider-color": "rgba(59, 56, 47, 0.12)",
        "outline-color": "rgba(59, 56, 47, 0.12)",
        "outline-hover-color": "rgba(59, 56, 47, 0.24)",
        "shadow-color": "rgba(59, 56, 47, 0.14)",
        "scrollbar-thumb-color": "#CBC4B6",
        "ha-card-border-color": "#E4DCCB",
        "state-icon-color": "#5F7651",
    },
    "dark": {
        "primary-color": "#A3B892",
        "accent-color": "#CFA27A",
        "primary-background-color": "#1E221B",
        "secondary-background-color": "#252A21",
        "card-background-color": "#2A3026",
        "clear-background-color": "#2A3026",
        "primary-text-color": "#ECE6D8",
        "secondary-text-color": "#B4AD9C",
        "text-primary-color": "#1E221B",
        "text-light-primary-color": "#ECE6D8",
        "disabled-text-color": "#6F6A5E",
        "disabled-color": "#4A4A40",
        "divider-color": "rgba(236, 230, 216, 0.12)",
        "outline-color": "rgba(236, 230, 216, 0.12)",
        "outline-hover-color": "rgba(236, 230, 216, 0.24)",
        "shadow-color": "rgba(0, 0, 0, 0.40)",
        "scrollbar-thumb-color": "#4A5043",
        "ha-card-border-color": "#373E32",
        "state-icon-color": "#A3B892",
        # Honey clay for the sliders, so a dimmable light's bar glows warm against the green.
        # The frontend's own default is var(--primary-color) (color.globals.ts), and
        # slider-button-card inherits --slider-color from the page.
        "slider-color": "#D9A464",
    },
}

# Which named color each status and each state family takes, in both modes.
ROLES = {
    "error-color": "red",
    "warning-color": "amber",
    "success-color": "green",
    "info-color": "blue",
    "state-light-active-color": "amber",
    "state-fan-active-color": "green",
}
MUSH_ROLES = {
    "mush-rgb-state-light": "amber",
    "mush-rgb-state-fan": "green",
    "mush-rgb-state-entity": "green",
    "mush-rgb-disabled": "light-grey",
}

# The newer design tokens' color scales. Step 40 is the scale's own color. Lower steps mix it
# toward DARK, and higher steps mix it toward LIGHT. In dark mode the semantic tokens choose
# other steps by themselves (marketplace/guides/themes.md, "The design tokens").
SCALES = {"primary": "#5F7651", "neutral": "#6F685B"}
STEPS = [5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95]
DARK = "#12160F"
LIGHT = "#FFFDF8"


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    """Return a "#RRGGBB" color's red, green and blue channels."""
    h = color.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"not a #RRGGBB color: {color}")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_text(color: str) -> str:
    """Return a "#RRGGBB" color in the "r, g, b" form that the rgb variables take."""
    return ", ".join(str(c) for c in hex_to_rgb(color))


def mix(a: str, b: str, t: float) -> str:
    """Return the color at fraction t on the straight line from a to b in sRGB."""
    ra, rb = hex_to_rgb(a), hex_to_rgb(b)
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(ra, rb))


def scale(name: str, base: str) -> dict[str, str]:
    """Return the eleven steps ha-color-<name>-05 to -95 for one scale."""
    out = {}
    for step in STEPS:
        if step < 40:
            color = mix(base, DARK, (40 - step) / 40)
        elif step == 40:
            color = base.upper()
        else:
            color = mix(base, LIGHT, (step - 40) / 60)
        out[f"ha-color-{name}-{step:02d}"] = color
    return out


def mode_vars(mode: str) -> dict[str, str]:
    """Return every variable that one mode sets, in the output file's order."""
    named = NAMED[mode]
    primary = scale("primary", SCALES["primary"])
    out = dict(BASE[mode])
    out["dark-primary-color"] = primary["ha-color-primary-30"]
    out["darker-primary-color"] = primary["ha-color-primary-20"]
    out["light-primary-color"] = primary["ha-color-primary-90"]
    for key, name in ROLES.items():
        out[key] = named[name]
    for name in NAMES:
        out[f"{name}-color"] = named[name]
    for name in NAMES:
        out[f"mush-rgb-{name}"] = rgb_text(named[name])
    for key, name in MUSH_ROLES.items():
        out[key] = rgb_text(named[name])
    return out


def shared_vars() -> dict[str, str]:
    """Return the variables that both modes share: the color scales."""
    out = {}
    for name, base in SCALES.items():
        out.update(scale(name, base))
    return out


def light_defaults() -> dict[str, str]:
    """Return the light value of each variable that a frontend dark block sets."""
    return json.loads(LIGHT_DEFAULTS.read_text(encoding="utf-8"))["variables"]


def themes() -> dict[str, dict]:
    """Return the two themes as plain dictionaries."""
    shared = shared_vars()
    light, dark = mode_vars("light"), mode_vars("dark")
    day_dark = {**light_defaults(), **DAY_EXTRA, **light}
    return {
        "Sage and Linen": {**shared, "modes": {"light": light, "dark": dark}},
        "Sage and Linen Day": {**shared, "modes": {"light": light, "dark": day_dark}},
    }


def render(data: dict[str, dict]) -> str:
    """Return the theme file text. Each value is a double-quoted YAML string."""
    lines = ["# Generated by tools/build_theme.py from its palette tables.",
             "# Change a color in that script, then run it again. Do not edit this file by hand.",
             ""]
    for name, theme in data.items():
        lines.append(f"{name}:")
        for key, value in theme.items():
            if key == "modes":
                continue
            lines.append(f'  {key}: "{value}"')
        lines.append("  modes:")
        for mode, values in theme["modes"].items():
            lines.append(f"    {mode}:")
            for key, value in values.items():
                lines.append(f'      {key}: "{value}"')
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    text = render(themes())
    rel = OUT.relative_to(ROOT).as_posix()
    if "--check" in argv:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != text:
            print(f"{rel} differs from a fresh build. Run: python tools/build_theme.py")
            return 1
        print(f"{rel} equals a fresh build")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {rel}: {len(text.splitlines())} lines, {len(themes())} themes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
