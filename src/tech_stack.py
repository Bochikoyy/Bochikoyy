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
    "codex": ("#f4f4f5", '<path fill="currentColor" d="M22.282 9.821a6 6 0 0 0-.516-4.91a6.05 6.05 0 0 0-6.51-2.9A6.065 6.065 0 0 0 4.981 4.18a6 6 0 0 0-3.998 2.9a6.05 6.05 0 0 0 .743 7.097a5.98 5.98 0 0 0 .51 4.911a6.05 6.05 0 0 0 6.515 2.9A6 6 0 0 0 13.26 24a6.06 6.06 0 0 0 5.772-4.206a6 6 0 0 0 3.997-2.9a6.06 6.06 0 0 0-.747-7.073M13.26 22.43a4.48 4.48 0 0 1-2.876-1.04l.141-.081l4.779-2.758a.8.8 0 0 0 .392-.681v-6.737l2.02 1.168a.07.07 0 0 1 .038.052v5.583a4.504 4.504 0 0 1-4.494 4.494M3.6 18.304a4.47 4.47 0 0 1-.535-3.014l.142.085l4.783 2.759a.77.77 0 0 0 .78 0l5.843-3.369v2.332a.08.08 0 0 1-.033.062L9.74 19.95a4.5 4.5 0 0 1-6.14-1.646M2.34 7.896a4.5 4.5 0 0 1 2.366-1.973V11.6a.77.77 0 0 0 .388.677l5.815 3.354l-2.02 1.168a.08.08 0 0 1-.071 0l-4.83-2.786A4.504 4.504 0 0 1 2.34 7.872zm16.597 3.855l-5.833-3.387L15.119 7.2a.08.08 0 0 1 .071 0l4.83 2.791a4.494 4.494 0 0 1-.676 8.105v-5.678a.79.79 0 0 0-.407-.667m2.01-3.023l-.141-.085l-4.774-2.782a.78.78 0 0 0-.785 0L9.409 9.23V6.897a.07.07 0 0 1 .028-.061l4.83-2.787a4.5 4.5 0 0 1 6.68 4.66zm-12.64 4.135l-2.02-1.164a.08.08 0 0 1-.038-.057V6.075a4.5 4.5 0 0 1 7.375-3.453l-.142.08L8.704 5.46a.8.8 0 0 0-.393.681zm1.097-2.365l2.602-1.5l2.607 1.5v2.999l-2.597 1.5l-2.607-1.5Z"/>'),
    "antigravity": ("#4285f4", '<path fill="currentColor" d="M12.006 3.02q1.736-.02 2.682 1.303q.945 1.323 1.648 2.985q.612 1.46 1.212 3.288q.6 1.829 1.256 3.683q.65 1.779 1.387 3.342q.736 1.564 1.703 2.643q.123.148.118.323t-.13.284q-.142.129-.31.135t-.31-.117q-1.745-1.627-2.933-3.434q-1.189-1.807-2.296-3.02q-.85-.95-1.823-1.51q-.972-.56-2.204-.54q-1.233-.02-2.205.54t-1.822 1.51q-1.108 1.213-2.296 3.02T2.75 20.889q-.14.123-.31.117t-.311-.135q-.123-.11-.129-.284t.117-.323q.967-1.06 1.704-2.633t1.387-3.352q.655-1.854 1.255-3.683t1.212-3.288q.704-1.662 1.649-2.985t2.682-1.304"/>'),
    "nextjs": ("#ffffff", '<path fill="currentColor" d="M18.665 21.978C16.758 23.255 14.465 24 12 24 5.377 24 0 18.623 0 12S5.377 0 12 0s12 5.377 12 12c0 3.583-1.574 6.801-4.067 9.001L9.219 7.2H7.2v9.596h1.615V9.251l9.85 12.727Zm-3.332-8.533 1.6 2.061V7.2h-1.6v6.245Z"/>'),
    "java": ("#f89820", '<path d="M11.6 2.4c2 1.8-2.2 3.5-.1 5.6M14.7 4.1c1.3 1.3-1.4 2.4 0 3.9" fill="none" stroke="#f89820" stroke-width="1.55" stroke-linecap="round"/><path d="M6.5 10.5h9.5v4.2a4.2 4.2 0 0 1-4.2 4.2h-1.1a4.2 4.2 0 0 1-4.2-4.2z" fill="#5382a1"/><path d="M16 11.4h1.7a2.1 2.1 0 0 1 0 4.2H16M4.5 20.6c3.8 1.5 10.8 1.5 14.6 0" fill="none" stroke="#5382a1" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>'),
    "playwright": ("#45ba4b", '<path fill="currentColor" d="M23.996 7.462c-.056.837-.257 2.135-.716 3.85c-.995 3.715-4.27 10.874-10.42 9.227c-6.15-1.65-5.407-9.487-4.412-13.201c.46-1.716.934-2.94 1.305-3.694c.42-.853.846-.289 1.815.523c.684.573 2.41 1.791 5.011 2.488s4.706.506 5.583.352c1.245-.219 1.897-.494 1.834.455m-9.807 3.863s-.127-1.819-1.773-2.286c-1.644-.467-2.613 1.04-2.613 1.04Zm4.058 4.539l-7.769-2.172s.446 2.306 3.338 3.153c2.862.836 4.43-.98 4.43-.981Zm2.701-2.51s-.13-1.818-1.773-2.286c-1.644-.469-2.612 1.038-2.612 1.038ZM8.57 18.23c-4.749 1.279-7.261-4.224-8.021-7.08C.197 9.831.044 8.832.003 8.188c-.047-.73.455-.52 1.415-.354c.677.118 2.3.261 4.308-.28a11.3 11.3 0 0 0 2.41-.956q-.087.295-.17.61c-.433 1.618-.827 4.055-.632 6.426c-1.976.732-2.267 2.423-2.267 2.423l2.524-.715c.227 1.002.6 1.987 1.15 2.838zm-4.188-6.298c1.265-.333 1.363-1.631 1.363-1.631l-3.374.888s.745 1.076 2.01.743Z"/>'),
    "pillow": ("#8b7cf6", '<rect x="4" y="5" width="16" height="14" rx="3" fill="none" stroke="currentColor" stroke-width="2"/><text x="12" y="15" text-anchor="middle" font-family="Arial" font-size="8" font-weight="700" fill="currentColor">PIL</text>'),
    "pymupdf": ("#e65a55", '<path d="M6 3h8l4 4v14H6zM14 3v5h5" fill="none" stroke="currentColor" stroke-width="1.8"/><text x="12" y="16" text-anchor="middle" font-family="Arial" font-size="6" font-weight="700" fill="currentColor">PDF</text>'),
    "pyinstaller": ("#7b8798", '<path d="M5 7l7-4 7 4v10l-7 4-7-4zM5 7l7 4 7-4M12 11v10" fill="none" stroke="currentColor" stroke-width="1.8"/>'),
    "clang": ("#659ad2", '<path d="M12 1.4l9.2 5.3v10.6L12 22.6l-9.2-5.3V6.7z" fill="currentColor"/><path d="M16 14.3a4.6 4.6 0 1 1 0-4.6l2.32-1.35a7.3 7.3 0 1 0 0 7.3z" fill="#ffffff"/>'),
    "css": ("#1572b6", '<path fill="currentColor" d="M1.5 0h21l-1.91 21.563L11.977 24l-8.565-2.438zm17.09 4.305H5.41l.102 1.47h12.976l-.18 2.015H5.53l.112 1.55h12.38l-.407 4.316-3.625 1.002-3.655-1.002-.243-2.67H6.55l.476 5.176 4.974 1.39 5.003-1.39.734-8.08H9.378l.18-2.015h9.122z"/>'),
}

OVERRIDES = {
    "express": "#f3f4f6",
    "socketio": "#f3f4f6",
    "github": "#f3f4f6",
    "render": "#46e3b7",
    "expo": "#f3f4f6",
    "django": "#44b78b",
    "sqlite": "#58b2dc",
}
GLOW_OVERRIDES: dict[str, str] = {}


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
        '@keyframes tile-tint{0%,25%,100%{opacity:0}10%{opacity:.13}}'
        '@keyframes tile-rim{0%,28%,100%{opacity:0}11%{opacity:.52}}'
        '@keyframes tile-trace{0%{stroke-dashoffset:100;opacity:0}4%{opacity:.95}20%{opacity:.85}26%,100%{stroke-dashoffset:0;opacity:0}}'
        '.stack-row{animation:stack-row-in .48s ease-out both}'
        '.tool-count{animation:count-pulse 4.8s ease-in-out infinite}'
        '.tile-tint{opacity:0;animation:tile-tint 5.2s ease-in-out infinite}'
        '.tile-rim{opacity:0;animation:tile-rim 5.2s ease-in-out infinite}'
        '.tile-trace{opacity:0;animation:tile-trace 5.2s cubic-bezier(.4,0,.2,1) infinite}'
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
            wave_delay = 0.30 + index * 0.12 + item_index * 0.08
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
