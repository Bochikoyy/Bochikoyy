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
GLOW_OVERRIDES = {"expo": "#e2e8f0", "django": "#44b78b", "sqlite": "#58b2dc"}


def _icon(label: str, key: str, x: int, y: int, wave_delay: float) -> str:
    tile, inset = 42, 8
    if key in CUSTOM:
        color, mark = CUSTOM[key]
        body = f'<g color="{color}">{mark}</g>'
    else:
        icon = ICONS[key]
        color = OVERRIDES.get(key, icon["fill"])
        paths = "".join(f'<path d="{escape(path["d"], quote=True)}" fill="{color}"/>' for path in icon["paths"])
        body = f'<g>{paths}</g>'
    glow = GLOW_OVERRIDES.get(key, color)
    delay = f"{wave_delay:.2f}s"
    return (
        f'<g><title>{escape(label)}</title>'
        f'<rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="10" fill="#161b22" stroke="#30363d" stroke-width=".8"/>'
        f'<rect class="tile-tint" x="{x}" y="{y}" width="{tile}" height="{tile}" rx="10" fill="{glow}" style="animation-delay:{delay}"/>'
        f'<svg x="{x + inset}" y="{y + inset}" width="26" height="26" viewBox="0 0 24 24">{body}</svg>'
        f'<rect class="tile-rim" x="{x}" y="{y}" width="{tile}" height="{tile}" rx="10" fill="none" stroke="{glow}" stroke-width="1.05" style="animation-delay:{delay}"/>'
        f'<rect class="tile-trace" x="{x}" y="{y}" width="{tile}" height="{tile}" rx="10" fill="none" stroke="{glow}" stroke-width="1.6" stroke-linecap="round" pathLength="100" stroke-dasharray="24 76" stroke-dashoffset="100" style="animation-delay:{delay}"/>'
        f'</g>'
    )


def build_tech_stack_svg(output_path: str | Path = ROOT / "dist" / "tech-stack.svg") -> Path:
    width, height = 836, 408
    left, table_top, table_width = 10, 8, 816
    header_h, row_h, label_w = 44, 58, 142
    total = sum(map(lambda row: len(row[1]), ROWS))
    animation_style = (
        '<style>'
        '@keyframes stack-row-in{from{opacity:.35;transform:translateY(3px)}to{opacity:1;transform:translateY(0)}}'
        '@keyframes count-pulse{0%,100%{opacity:.86;filter:none}50%{opacity:1;filter:drop-shadow(0 0 3px #39d353)}}'
        '@keyframes tile-tint{0%,44%,100%{opacity:0}18%{opacity:.13}}'
        '@keyframes tile-rim{0%,48%,100%{opacity:0}20%{opacity:.52}}'
        '@keyframes tile-trace{0%{stroke-dashoffset:100;opacity:0}7%{opacity:.95}36%{opacity:.85}46%,100%{stroke-dashoffset:0;opacity:0}}'
        '.stack-row{animation:stack-row-in .48s ease-out both}'
        '.tool-count{animation:count-pulse 4.8s ease-in-out infinite}'
        '.tile-tint{opacity:0;animation:tile-tint 2.3s ease-in-out infinite}'
        '.tile-rim{opacity:0;animation:tile-rim 2.3s ease-in-out infinite}'
        '.tile-trace{opacity:0;animation:tile-trace 2.3s cubic-bezier(.4,0,.2,1) infinite}'
        '@media(prefers-reduced-motion:reduce){'
        '.stack-row,.tool-count{animation:none!important;opacity:1!important;transform:none!important;filter:none!important}'
        '.tile-tint,.tile-rim,.tile-trace{animation:none!important;display:none}'
        '}'
        '</style>'
    )
    table_height = header_h + row_h * len(ROWS)
    radius = 12
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Technology stack used across my repositories">',
             '<title>Core languages, frameworks, platforms, and tools used across my repositories</title>',
             animation_style,
             f'<defs><clipPath id="stack-card-clip"><rect x="{left}" y="{table_top}" width="{table_width}" height="{table_height}" rx="{radius}"/></clipPath></defs>',
             '<g clip-path="url(#stack-card-clip)">',
             f'<rect x="{left}" y="{table_top}" width="{table_width}" height="{table_height}" rx="{radius}" fill="#0a0c0e"/>',
             f'<line x1="{left}" y1="{table_top + header_h}" x2="{left + table_width}" y2="{table_top + header_h}" stroke="#30363d"/>',
             f'<text x="{left + 16}" y="{table_top + 27}" fill="#8b949e" font-family="Consolas, monospace" font-size="13" letter-spacing="1.1">STACK</text>',
             f'<text class="tool-count" x="{left + table_width - 16}" y="{table_top + 27}" text-anchor="end" fill="#39d353" font-family="Consolas, monospace" font-size="13" letter-spacing="1.1">{total} TOOLS</text>',
             f'<line x1="{left + label_w}" y1="{table_top + header_h}" x2="{left + label_w}" y2="{table_top + table_height}" stroke="#30363d"/>']
    for index, (title, items) in enumerate(ROWS):
        y = table_top + header_h + index * row_h
        if index:
            parts.append(f'<line x1="{left}" y1="{y}" x2="{left + table_width}" y2="{y}" stroke="#30363d"/>')
        parts.append(f'<g class="stack-row" style="animation-delay:{0.08 + index * 0.10:.2f}s">')
        parts.append(f'<text x="{left + 16}" y="{y + 35}" fill="#c9d1d9" font-family="Consolas, monospace" font-size="12" letter-spacing=".5">{escape(title)}</text>')
        for item_index, (label, key) in enumerate(items):
            wave_delay = 0.20 + index * 0.10 + item_index * 0.07
            parts.append(_icon(label, key, left + label_w + 10 + item_index * 48, y + 8, wave_delay))
        parts.append('</g>')
    parts.append('</g>')
    parts.append(f'<rect x="{left}" y="{table_top}" width="{table_width}" height="{table_height}" rx="{radius}" fill="none" stroke="#30363d" stroke-width="1.2"/>')
    parts.append('</svg>')
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text('\n'.join(parts), encoding='utf-8')
    return output


if __name__ == "__main__":
    print(f"Generated technology stack card: {build_tech_stack_svg()}")
