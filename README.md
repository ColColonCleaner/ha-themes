# ColColonCleaner Themes

Home Assistant themes in one Marketplace repository. One generated file, `themes/ha-themes.yaml`, holds every theme, so one download installs all of them into `/config/themes/ha-themes/`.

| Theme family | Themes |
| --- | --- |
| [Sage and Linen](#sage-and-linen) | `Sage and Linen`, `Sage and Linen Day` |

# Sage and Linen

A calm theme in plant colors: a linen page, cream cards, dusty sage and clay brown. Its dark mode, Evening Fern, uses a deep forest green.

The theme recolors the cards that ask for a color by name, such as `pink`, `cyan` or `deep-purple`, in both card families:

- Home Assistant's own cards, tiles, badges and state colors read `<name>-color`.
- Mushroom cards read `mush-rgb-<name>`, and never read `<name>-color`.

All 23 named colors are muted earth or plant tones in both sets, so no card keeps a bright Material color. The theme sets no blur, no background image, no animation and no card-mod key, so it stays light on a slow wall tablet.

## The two themes

| Theme | What it does |
| --- | --- |
| `Sage and Linen` | Follows each user's or device's light or dark setting. Light is Sage and Linen, dark is Evening Fern. |
| `Sage and Linen Day` | Always light. Use it as the theme for one dashboard view when the screen's user has dark mode on. |

A dashboard view's theme follows the viewing user's dark setting. In dark mode, the frontend first applies its own dark colors and then the theme. So `Sage and Linen Day` sets the light value for every variable that the frontend's dark colors change, and keeps its light look on a dark-mode user's screen.

## The palette

| Role | Sage and Linen | Evening Fern |
| --- | --- | --- |
| Page | `#F2EDE2` | `#1E221B` |
| Card | `#FBF8F1` | `#2A3026` |
| Primary | `#5F7651` | `#A3B892` |
| Accent | `#A06A45` | `#CFA27A` |
| Text | `#3B382F` | `#ECE6D8` |
| Second text | `#6F685B` | `#B4AD9C` |
| Sliders | the primary color | `#D9A464`, honey clay |

In Evening Fern, the sliders take a honey clay color, so the bar for a dimmable light glows warm against the green. Light mode keeps the frontend's default, the primary color.

Each text color has a contrast of at least 4.5 to its background, by the WCAG 2 formula. The tests check each pair.

## Install

1. In Home Assistant, open **Settings** > **Marketplace**.
2. Add this repository as a custom repository with the type **Theme**.
3. Download **ColColonCleaner Themes**. The Marketplace places the file in `themes/ha-themes/` and reloads the themes.
4. Select the theme in a user profile, or as one dashboard view's theme.

`configuration.yaml` must hold this line, which Home Assistant adds when it creates the file:

```yaml
frontend:
  themes: !include_dir_merge_named themes
```

## Change a color

`tools/build_theme.py` writes `themes/ha-themes.yaml`. Change a color in the script's tables, then run:

```bash
python tools/build_theme.py
python tools/test_build_theme.py
```

The tests need PyYAML. They check the file against the theme schema in Home Assistant core 2026.12.0. They also check both named-color sets, each text pair's contrast and the color scales, and that no heavy effect is present.

`tools/frontend_light_defaults.json` holds the light value for each variable that the frontend's dark colors set, from `home-assistant/frontend` tag `20261125.4`. After a frontend release that changes its color files, extract the table again.

`tools/pre-commit` runs the build check and the tests. Install it as a git hook with:

```bash
printf '#!/bin/sh\nexec sh tools/pre-commit\n' > .git/hooks/pre-commit
```

Set `PYTHON` to a Python with PyYAML when `python` on the PATH has none.

## License

MIT. See [LICENSE](LICENSE).
