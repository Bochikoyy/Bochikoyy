"""Build dark-terminal footer cards for the Bochikoyy profile README."""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
import json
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


DEFAULT_CONTACTS = (
    Contact("gmail", "GMAIL", "mailto:placeholder@example.com", "#e8722a"),
    Contact("linkedin", "LINKEDIN", "https://linkedin.com/in/placeholder", "#0a66c2"),
    Contact("portfolio", "PORTFOLIO", "https://portfolio.example.com", GREEN),
    Contact("cv", "CV", "https://portfolio.example.com/cv", TEXT_MUTED),
)
DEFAULT_FOOTER_CONFIG = FooterConfig("OPEN TO WORK", "CEBU, PH", "REMOTE / HYBRID", DEFAULT_CONTACTS)

CONTACT_ICON_MARKS: dict[str, str] = {
    "gmail": (
        '<path d="M3.5 18V6l8.5 6.5L20.5 6v12" fill="none" stroke="#EA4335" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M3.5 7v11" fill="none" stroke="#4285F4" stroke-width="2.2" stroke-linecap="round"/>'
        '<path d="M20.5 7v11" fill="none" stroke="#34A853" stroke-width="2.2" stroke-linecap="round"/>'
        '<path d="M3.5 18h17" fill="none" stroke="#FBBC04" stroke-width="2.2" stroke-linecap="round"/>'
    ),
    "linkedin": (
        '<rect x="3.5" y="3.5" width="17" height="17" rx="3" fill="#0A66C2"/>'
        '<circle cx="7.6" cy="8" r="1.2" fill="#ffffff"/>'
        '<path d="M6.5 10.2h2.2v7H6.5zM10.2 10.2h2.1v.95c.55-.75 1.35-1.15 2.35-1.15 1.95 0 2.95 1.28 2.95 3.55v3.65h-2.2v-3.3c0-1.08-.38-1.65-1.28-1.65-.96 0-1.72.73-1.72 1.85v3.1h-2.2z" fill="#ffffff"/>'
    ),
    "portfolio": (
        '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5" fill="none" stroke="#39d353" stroke-width="1.7"/>'
        '<path d="M4 8.5h16M7 6.5h.1M9.5 6.5h.1" fill="none" stroke="#39d353" stroke-width="1.4" stroke-linecap="round"/>'
        '<path d="m12 11 4 2.2v3.1l-4 2-4-2v-3.1zM8 13.2l4 2.2 4-2.2M12 15.4v2.8" fill="none" stroke="#39d353" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>'
    ),
    "cv": (
        '<path d="M6 3.5h8l4.5 4.6v12.4H6zM14 3.8v4.5h4.2" fill="none" stroke="#e8722a" stroke-width="1.7" stroke-linejoin="round"/>'
        '<path d="M9 12h6M9 15h6M9 18h3.5" fill="none" stroke="#e8722a" stroke-width="1.5" stroke-linecap="round"/>'
    ),
}


def load_footer_config(config_path: str | Path = DEFAULT_CONFIG_PATH) -> FooterConfig:
    """Load the footer configuration, falling back safely to placeholder data."""
    try:
        payload = json.loads(Path(config_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return DEFAULT_FOOTER_CONFIG

    section = payload.get("footer", {}) if isinstance(payload, dict) else {}
    if not isinstance(section, dict):
        section = {}
    configured_contacts = section.get("contacts", [])
    if not isinstance(configured_contacts, list):
        configured_contacts = []
    by_id = {
        str(item.get("id", "")): item
        for item in configured_contacts
        if isinstance(item, dict)
    }
    contacts = tuple(
        Contact(
            default.id,
            str(by_id.get(default.id, {}).get("label") or default.label),
            str(by_id.get(default.id, {}).get("href") or default.href),
            str(by_id.get(default.id, {}).get("accent") or default.accent),
        )
        for default in DEFAULT_CONTACTS
    )
    return FooterConfig(
        str(section.get("status") or DEFAULT_FOOTER_CONFIG.status),
        str(section.get("location") or DEFAULT_FOOTER_CONFIG.location),
        str(section.get("work_mode") or DEFAULT_FOOTER_CONFIG.work_mode),
        contacts,
    )


def render_status_base(config: FooterConfig = DEFAULT_FOOTER_CONFIG) -> str:
    """Render the rounded terminal frame for the footer status banner."""
    return "\n".join(
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS_WIDTH}" height="64" viewBox="0 0 {CANVAS_WIDTH} 64" role="img" aria-label="{escape(f"{config.status}; {config.location}; {config.work_mode}", quote=True)}">',
            f'<title>{escape(f"{config.status} — {config.location} · {config.work_mode}")}</title>',
            '<style>@keyframes status-pulse{0%,100%{opacity:.72;transform:scale(.86)}50%{opacity:1;transform:scale(1.18)}}.status-dot{transform-box:fill-box;transform-origin:center;animation:status-pulse 1.8s ease-in-out infinite}@media (prefers-reduced-motion: reduce){.status-dot{animation:none;opacity:1;transform:none}}</style>',
            f'<rect x="{SIDE_PADDING}" y="6" width="{INNER_WIDTH}" height="52" rx="12" fill="{CARD_FILL}" stroke="{BORDER_COLOR}" stroke-width="1.2"/>',
            f'<circle class="status-dot" cx="34" cy="32" r="4" fill="{GREEN}"/>',
            f'<text x="48" y="36" fill="{TEXT_MUTED}" font-family="{FONT_FAMILY}" font-size="12" letter-spacing=".7">STATUS:</text>',
            f'<text x="126" y="36" fill="{GREEN}" font-family="{FONT_FAMILY}" font-size="13" font-weight="700" letter-spacing=".5">{escape(config.status)}</text>',
            f'<text x="800" y="36" text-anchor="end" fill="{TEXT_MUTED}" font-family="{FONT_FAMILY}" font-size="10.5" letter-spacing=".35">{escape(config.location)} · {escape(config.work_mode)}</text>',
            "</svg>",
        )
    )


def render_contact_pill(contact: Contact) -> str:
    """Render one accessible, link-ready contact pill SVG card."""
    icon = CONTACT_ICON_MARKS.get(contact.id, "")
    label = escape(contact.label)
    accessible_label = escape(f"{contact.label} contact link", quote=True)
    accent = escape(contact.accent, quote=True)
    return "\n".join(
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="192" height="56" viewBox="0 0 192 56" role="img" aria-label="{accessible_label}">',
            f'<title>{label} contact link</title>',
            '<style>@keyframes border-sheen{to{stroke-dashoffset:-468}}.border-sheen{animation:border-sheen 6.5s linear infinite}@media(prefers-reduced-motion:reduce){.border-sheen{display:none;animation:none}}</style>',
            f'<rect x="1" y="2" width="190" height="52" rx="10" fill="{CARD_FILL}" stroke="{BORDER_COLOR}" stroke-width="1.2"/>',
            f'<path class="border-sheen" d="M11 2H181Q191 2 191 12V44Q191 54 181 54H11Q1 54 1 44V12Q1 2 11 2Z" fill="none" stroke="{accent}" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="24 444" opacity=".72"/>',
            f'<svg x="16" y="17" width="22" height="22" viewBox="0 0 24 24">{icon}</svg>',
            f'<text x="48" y="35" fill="{TEXT_PRIMARY}" font-family="{FONT_FAMILY}" font-size="12" font-weight="600" letter-spacing=".4">{label}</text>',
            f'<text x="174" y="35" text-anchor="middle" fill="{accent}" font-family="{FONT_FAMILY}" font-size="15" font-weight="700">↗</text>',
            '</svg>',
        )
    )


def build_footer_svgs(
    config_path: str | Path = DEFAULT_CONFIG_PATH,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
) -> tuple[Path, ...]:
    """Build the status banner and the four contact pill SVGs."""
    config = load_footer_config(config_path)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    outputs = [destination / "footer-status.svg"]
    outputs.extend(destination / f"footer-{contact.id}.svg" for contact in config.contacts)
    contents = [render_status_base(config), *(render_contact_pill(contact) for contact in config.contacts)]
    for output, content in zip(outputs, contents, strict=True):
        output.write_text(content + "\n", encoding="utf-8")
    return tuple(outputs)


def main() -> None:
    """Run the footer SVG builder from ``python -m src.footer``."""
    for output in build_footer_svgs():
        print(f"Generated footer SVG: {output}")


if __name__ == "__main__":
    main()

