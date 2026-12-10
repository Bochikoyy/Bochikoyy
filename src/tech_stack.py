"""Render the verified repository technology stack as a compact icon table."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ICONS = json.loads((ROOT / "assets" / "tech_stack_icons.json").read_text(encoding="utf-8"))

# Core languages, frameworks, platforms, and developer tools found across the
# user's public and private repositories.
ROWS: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = (
    ("AI", (("Gemini API", "gemini"), ("Codex", "codex"), ("Antigravity", "antigravity"))),
    ("LANGUAGES", (("TypeScript", "typescript"), ("JavaScript", "javascript"), ("Python", "python"), ("Java", "java"), ("C", "clang"), ("HTML5", "html"), ("CSS", "css"))),
    ("FRONTEND", (("React / React Native", "react"), ("Next.js", "nextjs"), ("Expo", "expo"), ("Tailwind CSS", "tailwind"), ("Vite", "vite"))),
    ("BACKEND", (("Node.js", "node"), ("Express", "express"), ("Django", "django"), ("Spring Boot", "springboot"), ("Socket.IO", "socketio"))),
    ("CLOUD / DATA", (("PostgreSQL / PostGIS", "postgres"), ("MySQL", "mysql"), ("SQLite", "sqlite"), ("Redis", "redis"), ("Firebase", "firebase"), ("Supabase", "supabase"), ("Docker", "docker"), ("Render", "render"))),
    ("TOOLS", (("Git", "git"), ("GitHub", "github"), ("GitHub Actions", "actions"), ("Maven", "maven"), ("Pytest", "pytest"), ("Vitest", "vitest"), ("Playwright", "playwright"))),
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
    "css": ("#1572b6", '<path d="M5 3h14l-1.3 16L12 21l-5.7-2z" fill="none" stroke="currentColor" stroke-width="1.8"/><text x="12" y="15" text-anchor="middle" font-family="Arial" font-size="7" font-weight="700" fill="currentColor">CSS</text>'),
}

OVERRIDES = {"express": "#f3f4f6", "socketio": "#f3f4f6", "github": "#f3f4f6", "render": "#46e3b7"}


def _icon(label: str, key: str, x: int, y: int, pass_delay: float, pass_color: str, orbit_duration: float) -> str:
    tile, inset = 42, 8
    if key in CUSTOM:
        color, mark = CUSTOM[key]
        body = f'<g color="{color}">{mark}</g>'
    else:
        icon = ICONS[key]
        color = OVERRIDES.get(key, icon["fill"])
        paths = "".join(f'<path d="{escape(path["d"], quote=True)}" fill="{color}"/>' for path in icon["paths"])
        body = f'<g>{paths}</g>'
    return (
        f'<g><title>{escape(label)}</title><rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="10" fill="#161b22"/>'
        f'<svg x="{x + inset}" y="{y + inset}" width="26" height="26" viewBox="0 0 24 24"><g class="logo-pass" style="--pass-color:{pass_color};animation-delay:{pass_delay:.2f}s">{body}</g></svg>'
        f'<g class="logo-orbit" style="--pass-color:{pass_color}"><circle cx="{x + 21}" cy="{y + 7}" r="5" fill="{pass_color}" opacity=".28"/>'
        f'<circle cx="{x + 21}" cy="{y + 7}" r="2.8" fill="{pass_color}"/><circle cx="{x + 20.3}" cy="{y + 6.3}" r="1.1" fill="#ffffff" opacity=".9"/>'
        f'<animateMotion dur="{orbit_duration:g}s" begin="{pass_delay:.2f}s" repeatCount="indefinite" path="M0 0 C7.7 0 14 6.3 14 14 C14 21.7 7.7 28 0 28 C-7.7 28 -14 21.7 -14 14 C-14 6.3 -7.7 0 0 0 Z" keyPoints="0;1;1" keyTimes="0;0.026;1" calcMode="linear"/>'
        f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.001;0.024;0.028;1" dur="{orbit_duration:g}s" begin="{pass_delay:.2f}s" repeatCount="indefinite"/></g></g>'
    )


def build_tech_stack_svg(output_path: str | Path = ROOT / "dist" / "tech-stack.svg") -> Path:
    width, height = 836, 408
    left, table_top, table_width = 10, 8, 816
    header_h, row_h, label_w = 44, 58, 142
    total = sum(map(lambda row: len(row[1]), ROWS))
    logo_step, orbit_duration = 0.5, total * 0.5
    animation_style = '<style>@keyframes stack-row-in{from{opacity:.35;transform:translateY(3px)}to{opacity:1;transform:translateY(0)}}@keyframes count-pulse{0%,100%{opacity:.86;filter:none}50%{opacity:1;filter:drop-shadow(0 0 3px #39d353)}}@keyframes logo-orbit-glow{0%,2.8%,100%{filter:none;transform:scale(1)}.2%,2.3%{filter:brightness(1.6) drop-shadow(0 0 7px var(--pass-color)) drop-shadow(0 0 10px #fff);transform:scale(1.16)}}.stack-row{animation:stack-row-in .48s ease-out both}.tool-count{animation:count-pulse 4.8s ease-in-out infinite}.logo-pass{transform-box:fill-box;transform-origin:center;animation:logo-orbit-glow __ORBIT_DURATION__ linear infinite}.logo-orbit{opacity:0;filter:drop-shadow(0 0 5px var(--pass-color)) drop-shadow(0 0 10px var(--pass-color))}@media(prefers-reduced-motion:reduce){.stack-row,.tool-count,.logo-pass{animation:none!important;opacity:1!important;transform:none!important;filter:none!important}.logo-orbit{display:none}}</style>'.replace("__ORBIT_DURATION__", f"{orbit_duration:g}s")
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Technology stack used across my repositories">',
             '<title>Core languages, frameworks, platforms, and tools used across my repositories</title>',
             animation_style,
             '<rect width="100%" height="100%" fill="#0d1117"/>',
             f'<rect x="{left}" y="{table_top}" width="{table_width}" height="{header_h + row_h * len(ROWS)}" fill="#0a0c0e" stroke="#30363d" stroke-width="1.2"/>',
             f'<line x1="{left}" y1="{table_top + header_h}" x2="{left + table_width}" y2="{table_top + header_h}" stroke="#30363d"/>',
             f'<text x="{left + 16}" y="{table_top + 27}" fill="#8b949e" font-family="Consolas, monospace" font-size="13" letter-spacing="1.1">STACK</text>',
             f'<text class="tool-count" x="{left + table_width - 16}" y="{table_top + 27}" text-anchor="end" fill="#39d353" font-family="Consolas, monospace" font-size="13" letter-spacing="1.1">{total} TOOLS</text>',
             f'<line x1="{left + label_w}" y1="{table_top + header_h}" x2="{left + label_w}" y2="{table_top + header_h + row_h * len(ROWS)}" stroke="#30363d"/>']
    logo_index = 0
    pass_colors = ("#f85149", "#f0c674", "#39d353", "#58a6ff")
    for index, (title, items) in enumerate(ROWS):
        y = table_top + header_h + index * row_h
        if index:
            parts.append(f'<line x1="{left}" y1="{y}" x2="{left + table_width}" y2="{y}" stroke="#30363d"/>')
        parts.append(f'<g class="stack-row" style="animation-delay:{0.08 + index * 0.10:.2f}s">')
        parts.append(f'<text x="{left + 16}" y="{y + 35}" fill="#c9d1d9" font-family="Consolas, monospace" font-size="12" letter-spacing=".5">{escape(title)}</text>')
        for item_index, (label, key) in enumerate(items):
            pass_delay = logo_index * logo_step
            pass_color = pass_colors[logo_index % len(pass_colors)]
            parts.append(_icon(label, key, left + label_w + 10 + item_index * 48, y + 8, pass_delay, pass_color, orbit_duration))
            logo_index += 1
        parts.append('</g>')
    parts.append('</svg>')
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text('\n'.join(parts), encoding='utf-8')
    return output


if __name__ == "__main__":
    print(f"Generated technology stack card: {build_tech_stack_svg()}")
