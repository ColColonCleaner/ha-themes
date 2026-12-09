"""Tests for tools/build_theme.py and the theme file that it writes.

    python tools/test_build_theme.py

Needs PyYAML for the parse, because Home Assistant and the Marketplace parse the file as YAML.
Prints one line for each case and exits 1 when a case fails.
"""

from __future__ import annotations

import pathlib
import re
import sys

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_theme as bt  # noqa: E402
import extract_light_defaults as eld  # noqa: E402

SAMPLE_TS = """
export const lightStyles = css`
  html {
    --a-color: #ffffff;
    /* a comment */
    --b-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.08),
      0 1px 3px 0 rgba(0, 0, 0, 0.12);
  }
`;
export const darkStyles = css`
  html {
    --a-color: #000000;
    --only-dark: red;
  }
`;
"""

FAILS: list[str] = []
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")


def case(name: str, ok: bool, detail: str = "") -> None:
    print(f"  {'PASS' if ok else 'FAIL'}  {name}{'' if ok else '  ' + detail}")
    if not ok:
        FAILS.append(name)


def luminance(color: str) -> float:
    def channel(c: int) -> float:
        v = c / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = bt.hex_to_rgb(color)
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def schema_errors(data: object) -> list[str]:
    """Apply the rules of THEME_SCHEMA in homeassistant/components/frontend/helpers.py (core 2026.12.0)."""
    errors = []
    if not isinstance(data, dict):
        return ["the file is not a mapping"]
    for name, theme in data.items():
        if not isinstance(name, str):
            errors.append(f"theme name {name!r} is not a string")
        if not isinstance(theme, dict):
            errors.append(f"{name}: not a mapping")
            continue
        for key, value in theme.items():
            if key == "modes":
                if not isinstance(value, dict) or not value:
                    errors.append(f"{name}: modes is empty or not a mapping")
                    continue
                if set(value) - {"light", "dark"}:
                    errors.append(f"{name}: modes holds {sorted(set(value) - {'light', 'dark'})}")
                for mode, values in value.items():
                    if not isinstance(values, dict):
                        errors.append(f"{name}/{mode}: not a mapping")
                        continue
                    for k, v in values.items():
                        if not isinstance(k, str) or not isinstance(v, str):
                            errors.append(f"{name}/{mode}/{k}: key or value is not a string")
            elif not isinstance(key, str) or not isinstance(value, str):
                errors.append(f"{name}/{key}: key or value is not a string")
    return errors


def heavy_keys(values: dict) -> list[str]:
    """Return each key whose name or value asks for a blur, a backdrop, an image, a gradient or an animation."""
    return [k for k, v in values.items() if re.search(r"blur\(|backdrop|url\(|gradient\(|animation", f"{k} {v}")]


def all_values(theme: dict) -> list[tuple[str, str]]:
    pairs = [(k, v) for k, v in theme.items() if k != "modes"]
    for values in theme.get("modes", {}).values():
        pairs.extend(values.items())
    return pairs


def run() -> None:
    print("helpers")
    case("hex_to_rgb reads #RRGGBB", bt.hex_to_rgb("#5F7651") == (95, 118, 81))
    try:
        bt.hex_to_rgb("#FFF")
        case("hex_to_rgb refuses a short color", False, "no error")
    except ValueError:
        case("hex_to_rgb refuses a short color", True)
    case("mix at 0 gives the first color", bt.mix("#102030", "#FFFFFF", 0) == "#102030")
    case("mix at 1 gives the second color", bt.mix("#102030", "#FFFFFF", 1) == "#FFFFFF")
    case("rgb_text gives r, g, b", bt.rgb_text("#5F7651") == "95, 118, 81")

    print("the light defaults extractor")
    light = eld.block(SAMPLE_TS, "lightStyles")
    case("block reads a one-line declaration", light.get("a-color") == "#ffffff", str(light))
    case("block joins a declaration over two lines",
         light.get("b-shadow") == "0 1px 2px 0 rgba(0, 0, 0, 0.08), 0 1px 3px 0 rgba(0, 0, 0, 0.12)", str(light))
    case("block skips a comment", len(light) == 2, str(light))
    dark = eld.block(SAMPLE_TS, "darkStyles")
    case("block reads the dark block apart", dark == {"a-color": "#000000", "only-dark": "red"}, str(dark))
    try:
        eld.block(SAMPLE_TS, "missingStyles")
        case("block refuses a missing block name", False, "no error")
    except ValueError:
        case("block refuses a missing block name", True)

    print("the checks find a bad theme")
    case("schema: a number value fails", bool(schema_errors({"T": {"primary-color": 5}})))
    case("schema: a mode named auto fails", bool(schema_errors({"T": {"modes": {"auto": {}}}})))
    case("schema: empty modes fail", bool(schema_errors({"T": {"modes": {}}})))
    case("schema: a good theme passes", not schema_errors({"T": {"a": "1", "modes": {"dark": {"b": "2"}}}}))
    case("effects: a blur value is found", bool(heavy_keys({"ha-card-backdrop-filter": "blur(12px)"})))
    case("effects: a gradient background is found", bool(heavy_keys({"lovelace-background": "linear-gradient(1deg, #000 0%, #fff 100%)"})))
    case("effects: a plain color passes", not heavy_keys({"primary-color": "#5F7651"}))
    try:
        yaml.safe_load('T:\n  a: !secret x\n')
        case("PyYAML safe_load refuses a tag", False, "no error")
    except yaml.YAMLError:
        case("PyYAML safe_load refuses a tag", True)

    print("the theme file")
    text = bt.render(bt.themes())
    case("the file equals a fresh build", bt.OUT.read_text(encoding="utf-8") == text,
         "run python tools/build_theme.py")
    case("the file uses LF line ends only", b"\r" not in bt.OUT.read_bytes())
    try:
        data = yaml.safe_load(text)
        case("PyYAML safe_load reads it, so it holds no tag", True)
    except yaml.YAMLError as err:
        case("PyYAML safe_load reads it, so it holds no tag", False, str(err))
        return
    errors = schema_errors(data)
    case("each theme passes the THEME_SCHEMA rules", not errors, "; ".join(errors[:5]))
    case("the file holds the two themes", list(data) == ["Sage and Linen", "Sage and Linen Day"], str(list(data)))
    case("Sage and Linen has light and dark", set(data["Sage and Linen"]["modes"]) == {"light", "dark"})
    day = data["Sage and Linen Day"]["modes"]
    case("Sage and Linen Day has light and dark", set(day) == {"light", "dark"})
    defaults = bt.light_defaults()
    case("the light defaults table holds over 100 variables", len(defaults) > 100, str(len(defaults)))
    unset = [k for k in defaults if k not in day["dark"]]
    case("Day: its dark mode sets each frontend dark-block variable", not unset, str(unset[:5]))
    differ = [k for k, v in day["light"].items() if day["dark"].get(k) != v]
    case("Day: its dark mode holds the same colors as its light mode", not differ, str(differ[:5]))
    case("Day: its light mode equals the Sage and Linen light mode",
         day["light"] == data["Sage and Linen"]["modes"]["light"])

    print("each mode")
    for mode, values in data["Sage and Linen"]["modes"].items():
        missing = [n for n in bt.NAMES if f"{n}-color" not in values]
        case(f"{mode}: sets all 23 named colors", not missing, str(missing))
        bad = [n for n in bt.NAMES if values.get(f"mush-rgb-{n}") != bt.rgb_text(values.get(f"{n}-color", "#000000"))]
        case(f"{mode}: each mush-rgb-<name> matches its <name>-color", not bad, str(bad))
        badhex = [k for k, v in values.items() if v.startswith("#") and not HEX.match(v)]
        case(f"{mode}: each hex value is #RRGGBB", not badhex, str(badhex))
        pairs = [("primary-text-color", "primary-background-color", 4.5),
                 ("primary-text-color", "card-background-color", 4.5),
                 ("secondary-text-color", "card-background-color", 4.5),
                 ("text-primary-color", "primary-color", 4.5),
                 ("primary-color", "card-background-color", 3.0)]
        for fg, bg, need in pairs:
            ratio = contrast(values[fg], values[bg])
            case(f"{mode}: {fg} on {bg} is {ratio:.2f}, at least {need}", ratio >= need)

    print("the slider color")
    modes = data["Sage and Linen"]["modes"]
    case("dark: slider-color is the honey clay #D9A464", modes["dark"].get("slider-color") == "#D9A464")
    case("light: no slider-color, so the frontend's primary-color default stays", "slider-color" not in modes["light"])
    case("Day: no slider-color in either mode", all("slider-color" not in v for v in day.values()))
    ratio = contrast(modes["dark"]["slider-color"], modes["dark"]["card-background-color"])
    case(f"dark: slider-color on card-background-color is {ratio:.2f}, at least 3.0", ratio >= 3.0)

    print("the color scales")
    shared = {k: v for k, v in data["Sage and Linen"].items() if k != "modes"}
    for name, base in bt.SCALES.items():
        steps = [shared[f"ha-color-{name}-{s:02d}"] for s in bt.STEPS]
        lum = [luminance(c) for c in steps]
        case(f"{name}: 11 steps grow lighter from 05 to 95", all(a < b for a, b in zip(lum, lum[1:])))
        case(f"{name}: step 40 is the scale color", shared[f"ha-color-{name}-40"] == base.upper())
    light = data["Sage and Linen"]["modes"]["light"]
    case("light primary-color equals ha-color-primary-40", light["primary-color"] == shared["ha-color-primary-40"])

    print("no heavy effects for the kiosk screens")
    for name, theme in data.items():
        pairs = all_values(theme)
        cardmod = [k for k, _ in pairs if k.startswith("card-mod")]
        case(f"{name}: no card-mod key", not cardmod, str(cardmod))
        heavy = heavy_keys(dict(pairs))
        case(f"{name}: no blur, backdrop, image, gradient or animation", not heavy, str(heavy))


if __name__ == "__main__":
    run()
    if FAILS:
        print(f"{len(FAILS)} case(s) failed")
        sys.exit(1)
    print("all cases passed")
