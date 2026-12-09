"""Render the verified repository technology stack as a compact icon table."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ICONS = json.loads((ROOT / "assets" / "tech_stack_icons.json").read_text(encoding="utf-8"))

# These are core technologies found in the public and private repositories,
# with Codex and Antigravity included because they are part of the user's setup.
ROWS: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = (
    ("AI", (("Gemini API", "gemini"), ("Spring AI / Tika", "spring"), ("Codex", "codex"), ("Antigravity", "antigravity"), ("Python", "python"))),
    ("FRONTEND", (("React", "react"), ("Next.js", "nextjs"), ("TypeScript", "typescript"), ("Tailwind CSS", "tailwind"), ("Vite", "vite"), ("Expo", "expo"), ("Framer Motion", "framer"), ("Redux Toolkit", "redux"), ("JavaScript", "javascript"), ("HTML5", "html"))),
    ("BACKEND", (("Node.js", "node"), ("Express", "express"), ("Django", "django"), ("Spring Boot", "springboot"), ("Java", "java"), ("Socket.IO", "socketio"), ("Firebase Admin", "firebase"))),
    ("CLOUD / DATA", (("PostgreSQL / PostGIS", "postgres"), ("MySQL", "mysql"), ("SQLite", "sqlite"), ("Redis", "redis"), ("Supabase", "supabase"), ("Render", "render"), ("Docker", "docker"))),
    ("TOOLS", (("Git", "git"), ("GitHub", "github"), ("GitHub Actions", "actions"), ("Maven", "maven"), ("Pytest", "pytest"), ("Vitest", "vitest"), ("Playwright", "playwright"), ("Qt / PySide6", "qt"), ("Pillow", "pillow"), ("NumPy", "numpy"), ("PyMuPDF", "pymupdf"), ("PyInstaller", "pyinstaller"), ("C", "clang"))),
)

CUSTOM: dict[str, tuple[str, str]] = {
    "codex": ("#f4f4f5", '<path d="M20 12a8 8 0 1 1-2.3-5.65M20 5v5h-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'),
    "antigravity": ("#fb923c", '<circle cx="12" cy="12" r="7" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="2" fill="currentColor"/><path d="M3 7l3 1M18 16l3 1M17 4l-1 3M6 19l1-3" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>'),
    "nextjs": ("#ffffff", '<circle cx="12" cy="12" r="10" fill="currentColor"/><path d="M7 17V7l10 10V7" fill="none" stroke="#202633" stroke-width="2"/>'),
    "java": ("#ed8b00", '<path d="M12 3c-3 3 4 3 1 6M9 11c-2 1-2 2 3 2s5 1 1 2M7 16c-4 2 10 3 11 0M9 18c-2 2 7 2 8 0" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>'),
    "playwright": ("#45ba4b", '<path d="M4 17c3-6 6-6 8-1 2-5 5-5 8 1M5 18h14M8 7h8" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>'),
    "pillow": ("#8b7cf6", '<rect x="4" y="5" width="16" height="14" rx="3" fill="none" stroke="currentColor" stroke-width="2"/><text x="12" y="15" text-anchor="middle" font-family="Arial" font-size="8" font-weight="700" fill="currentColor">PIL</text>'),
    "pymupdf": ("#e65a55", '<path d="M6 3h8l4 4v14H6zM14 3v5h5" fill="none" stroke="currentColor" stroke-width="1.8"/><text x="12" y="16" text-anchor="middle" font-family="Arial" font-size="6" font-weight="700" fill="currentColor">PDF</text>'),
    "pyinstaller": ("#7b8798", '<path d="M5 7l7-4 7 4v10l-7 4-7-4zM5 7l7 4 7-4M12 11v10" fill="none" stroke="currentColor" stroke-width="1.8"/>'),
    "clang": ("#a8b2bd", '<path d="M18.5 7.5a8 8 0 1 0 0 9M18 7v5h-5" fill="none" stroke="currentColor" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>'),
}

OVERRIDES = {"express": "#f3f4f6", "socketio": "#f3f4f6", "github": "#f3f4f6", "render": "#46e3b7"}


def _icon(label: str, key: str, x: int, y: int) -> str:
    tile, inset = 42, 8
    if key in CUSTOM:
        color, mark = CUSTOM[key]
        body = f'<g color="{color}">{mark}</g>'
    else:
        icon = ICONS[key]
        color = OVERRIDES.get(key, icon["fill"])
        paths = "".join(f'<path d="{escape(path["d"], quote=True)}" fill="{color}"/>' for path in icon["paths"])
        body = f'<g>{paths}</g>'
    return (f'<g><title>{escape(label)}</title><rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="10" fill="#202633"/>'
            f'<svg x="{x + inset}" y="{y + inset}" width="26" height="26" viewBox="0 0 24 24">{body}</svg></g>')


def build_tech_stack_svg(output_path: str | Path = ROOT / "dist" / "tech-stack.svg") -> Path:
    width, height = 836, 414
    left, table_top, table_width = 26, 68, 784
    header_h, row_h, label_w = 44, 58, 142
    total = sum(map(lambda row: len(row[1]), ROWS))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Technology stack used across my repositories">',
             '<title>Stack — core technologies across my repositories</title>',
             '<rect width="100%" height="100%" fill="#0d1117"/>',
             '<text x="26" y="39" fill="#e6edf3" font-family="Arial, Helvetica, sans-serif" font-size="22" font-weight="700">Stack</text>',
             '<line x1="26" y1="50" x2="810" y2="50" stroke="#30363d"/>',
             f'<rect x="{left}" y="{table_top}" width="{table_width}" height="{header_h + row_h * len(ROWS)}" fill="#12110f" stroke="#e7e3d6" stroke-width="1.2"/>',
             f'<line x1="{left}" y1="{table_top + header_h}" x2="{left + table_width}" y2="{table_top + header_h}" stroke="#e7e3d6"/>',
             f'<text x="{left + 16}" y="{table_top + 27}" fill="#b6a98b" font-family="Consolas, monospace" font-size="13" letter-spacing="1.1">STACK</text>',
             f'<text x="{left + table_width - 16}" y="{table_top + 27}" text-anchor="end" fill="#b6a98b" font-family="Consolas, monospace" font-size="13" letter-spacing="1.1">{total} TOOLS</text>',
             f'<line x1="{left + label_w}" y1="{table_top + header_h}" x2="{left + label_w}" y2="{table_top + header_h + row_h * len(ROWS)}" stroke="#e7e3d6"/>']
    for index, (title, items) in enumerate(ROWS):
        y = table_top + header_h + index * row_h
        if index:
            parts.append(f'<line x1="{left}" y1="{y}" x2="{left + table_width}" y2="{y}" stroke="#e7e3d6"/>')
        parts.append(f'<text x="{left + 16}" y="{y + 35}" fill="#b6a98b" font-family="Consolas, monospace" font-size="12" letter-spacing=".5">{escape(title)}</text>')
        for item_index, (label, key) in enumerate(items):
            parts.append(_icon(label, key, left + label_w + 10 + item_index * 48, y + 8))
    parts.append('</svg>')
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text('\n'.join(parts), encoding='utf-8')
    return output


if __name__ == "__main__":
    print(f"Generated technology stack card: {build_tech_stack_svg()}")
