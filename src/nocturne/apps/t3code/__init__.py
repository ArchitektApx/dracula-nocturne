"""T3 Code: theme files in T3's export format, every role from the palette's [ui].

theme: the colours, as the theme dracula-nocturne. look: a second theme, dracula-nocturne-look,
with the same colours and the theme CSS in theme.css: the sidebar and the chat as one surface,
a rail down the threads, purple glass popups. It needs a T3 Code whose themes take CSS.

T3 Code publishes the themes in <T3CODE_HOME or ~/.t3>/userdata/themes/, and the file name is
the theme's id. It won't read a link there, so each theme is a copy that install refreshes.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from nocturne import system
from nocturne.app import App, Group, Level, Tier
from nocturne.steps import Copy, Note
from nocturne.template import render

if TYPE_CHECKING:
    from nocturne.palette import Palette

THEME_CSS = Path(__file__).with_name("theme.css")
# T3 refuses theme CSS longer than this
CSS_LIMIT = 100_000

# The look's colour roles that differ from [ui]: the sidebar takes the canvas and loses its
# border, so it and the chat read as one surface; its controls move up to the surface colour
# so they stay visible on it. [ui] stays as it is because VS Code's window takes it too.
LOOK_ROLES = {"sidebar": "ui.canvas", "sidebarBorder": "ui.canvas", "sidebarControlSurface": "ui.surface"}


def theme_css(p: Palette) -> str:
    css = render(THEME_CSS.read_text(encoding="utf-8"), p, "t3code/theme.css")
    if len(css) > CSS_LIMIT:
        raise ValueError(f"t3code/theme.css renders to {len(css)} characters; T3 takes at most {CSS_LIMIT}")
    return css


def generate(p: Palette) -> dict[str, str]:
    colors = {role: color.hex for role, color in p.section("ui").items()}
    theme = {"version": 1, "name": p.name, "appearance": "dark", "colors": colors}
    look = {
        "version": 1,
        "name": f"{p.name} Look",
        "appearance": "dark",
        "colors": colors | {role: p[key].hex for role, key in LOOK_ROLES.items()},
        "css": theme_css(p),
    }
    return {
        "dracula-nocturne.json": json.dumps(theme, indent=2) + "\n",
        "dracula-nocturne-look.json": json.dumps(look, indent=2) + "\n",
    }


def themes_dir() -> Path:
    return (system.env_dir("T3CODE_HOME") or system.home() / ".t3") / "userdata" / "themes"


APP = App(
    id="t3code",
    title="T3 Code",
    url="https://github.com/pingdotgg/t3code",
    group=Group.EDITOR,
    binary="t3",
    detect=lambda: themes_dir().parent.is_dir(),  # noqa: PLW0108  # its binary is rarely on PATH, its data is
    platforms=system.EVERYWHERE,
    generate=generate,
    tiers={
        Level.THEME: Tier(
            "every role of T3's theme editor",
            lambda: [
                Copy("t3code/dracula-nocturne.json", themes_dir() / "dracula-nocturne.json"),
                Note(
                    "Select it in Settings > Appearance, or for every connected client: t3 theme set dracula-nocturne"
                ),
            ],
        ),
        Level.LOOK: Tier(
            "a second theme with CSS: one surface with the sidebar, a rail down the threads, purple glass popups",
            lambda: [
                Copy("t3code/dracula-nocturne-look.json", themes_dir() / "dracula-nocturne-look.json"),
                Note(
                    "Dracula Nocturne Look needs a T3 Code whose themes take CSS."
                    " Select it in Settings > Appearance, or: t3 theme set dracula-nocturne-look"
                ),
            ],
        ),
    },
)
