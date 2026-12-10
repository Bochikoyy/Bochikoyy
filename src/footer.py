"""Build dark-terminal footer cards for the Bochikoyy profile README."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_PATH = ROOT / "config.json"
DEFAULT_OUTPUT_DIR = ROOT / "dist"

CANVAS_WIDTH = 836
SIDE_PADDING = 10
INNER_WIDTH = CANVAS_WIDTH - SIDE_PADDING * 2
CARD_FILL = "#0a0c0e"
BORDER_COLOR = "#30363d"
TEXT_PRIMARY = "#e6edf3"
TEXT_MUTED = "#8b949e"
GREEN = "#39d353"
ORANGE = "#e8722a"
FONT_FAMILY = "Consolas, monospace"


@dataclass(frozen=True)
class Contact:
    """A profile contact action and its branded accent color."""

    id: str
    label: str
    href: str
    accent: str


@dataclass(frozen=True)
class FooterConfig:
    """Text and contact actions displayed by the footer cards."""

    status: str
    location: str
    work_mode: str
    contacts: tuple[Contact, ...]

