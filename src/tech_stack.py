"""Build the grouped, repository-verified technology card for the profile README."""

from __future__ import annotations

from html import escape
from pathlib import Path


GROUPS: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = (
    (
        "LANGUAGES",
        (
            ("TypeScript", "#3178c6"),
            ("JavaScript", "#f1e05a"),
            ("Python", "#3776ab"),
            ("Java", "#b07219"),
            ("PowerShell", "#5391fe"),
            ("C", "#a8b2bd"),
            ("HTML / CSS", "#e34c26"),
            ("SQL", "#e38c00"),
        ),
    ),
    (
        "FRONTEND & MOBILE",
        (
            ("React", "#61dafb"),
            ("React Native", "#61dafb"),
            ("Expo", "#a8b2bd"),
            ("Vite", "#8a7cff"),
            ("Tailwind CSS", "#38bdf8"),
            ("Framer Motion", "#e879f9"),
            ("Redux Toolkit", "#764abc"),
            ("TanStack Query", "#ff4154"),
            ("Recharts", "#f472b6"),
            ("Lucide", "#a8b2bd"),
            ("Matter.js", "#f97316"),
        ),
    ),
    (
        "BACKEND & AI",
        (
            ("Node.js", "#539e43"),
            ("Express", "#a8b2bd"),
            ("Django", "#44b78b"),
            ("Spring Boot", "#6db33f"),
            ("Socket.IO", "#a8b2bd"),
            ("Gemini API", "#8e75ff"),
            ("Spring AI / Tika", "#6db33f"),
            ("Firebase Admin", "#ffca28"),
        ),
    ),
    (
        "DATA & PLATFORMS",
        (
            ("PostgreSQL", "#4169e1"),
            ("PostGIS", "#548bb7"),
            ("MySQL", "#4479a1"),
            ("SQLite", "#74a9cf"),
            ("Redis", "#d82c20"),
            ("Supabase", "#3ecf8e"),
        ),
    ),
    (
        "DESKTOP & DOCUMENTS",
        (
            ("PySide6 / Qt", "#41cd52"),
            ("Pillow", "#9b8cff"),
            ("NumPy", "#4dabcf"),
            ("PyMuPDF", "#e45555"),
            ("FPDF2", "#a78bfa"),
            ("ZXing", "#f97316"),
            ("jsQR / qrcode", "#eab308"),
        ),
    ),
    (
        "BUILD, TEST & AI TOOLS",
        (
            ("Docker Compose", "#2496ed"),
            ("GitHub Actions", "#2088ff"),
            ("Maven", "#c71a36"),
            ("Render", "#46e3b7"),
            ("PyInstaller", "#e6edf3"),
            ("Pytest", "#0a9edc"),
            ("Vitest", "#6e9f18"),
            ("Playwright", "#2ead33"),
            ("JUnit / Supertest", "#25a162"),
            ("ESLint", "#4b32c3"),
            ("Codex", "#3fb950"),
            ("Antigravity", "#8b949e"),
        ),
    ),
)


def _estimated_text_width(label: str) -> float:
    """Estimate a 10.8px sans-serif label width for compact SVG chips."""
    total = 0.0
    for char in label:
        if char in " il.,:/":
            total += 3.1
        elif char in "MW@%":
            total += 8.2
        elif char.isupper() or char.isdigit():
            total += 6.5
        else:
            total += 5.7
    return total


def _render_group(title: str, items: tuple[tuple[str, str], ...], x: float, y: float) -> str:
    group_width = 382.0
    group_height = 116.0
    inner_left = x + 12.0
    inner_right = x + group_width - 12.0
    chip_y = y + 31.0
    chip_height = 21.0
    row_step = 25.0
    cursor_x = inner_left
    row = 0
    parts = [
        f'<g aria-label="{escape(title)} technology group">',
        f'<rect x="{x}" y="{y}" width="{group_width}" height="{group_height}" rx="8" fill="#0d1117" stroke="#252d35" stroke-width="1"/>',
        f'<circle cx="{x + 14:.1f}" cy="{y + 17:.1f}" r="2.8" fill="#3fb950"/>',
        f'<text x="{x + 23:.1f}" y="{y + 20:.1f}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="10.2" font-weight="700" letter-spacing="0.6" fill="#9da7b2">{escape(title)}</text>',
    ]

    for label, color in items:
        chip_width = _estimated_text_width(label) + 29.0
        if cursor_x + chip_width > inner_right and cursor_x > inner_left:
            row += 1
            cursor_x = inner_left
        if row > 2:
            raise ValueError(f"Technology group {title!r} exceeds the three-row card layout")

        chip_x = cursor_x
        current_y = chip_y + row * row_step
        parts.extend(
            [
                f'<rect x="{chip_x:.1f}" y="{current_y:.1f}" width="{chip_width:.1f}" height="{chip_height:.1f}" rx="6" fill="#0a0c0e" stroke="#29313a" stroke-width="0.8"/>',
                f'<circle cx="{chip_x + 10:.1f}" cy="{current_y + chip_height / 2:.1f}" r="3.2" fill="{color}"/>',
                f'<text x="{chip_x + 18:.1f}" y="{current_y + 14.2:.1f}" font-family="Arial, Helvetica, sans-serif" font-size="10.8" fill="#c9d1d9">{escape(label)}</text>',
            ]
        )
        cursor_x += chip_width + 6.0

    parts.append("</g>")
    return "\n".join(parts)


def build_tech_stack_svg(output_path: str | Path = "dist/tech-stack.svg") -> Path:
    """Render the six-group stack card at the profile card's 836px width."""
    width, height = 836, 448
    panel = '<rect x="10" y="8" width="816" height="432" rx="12" fill="#0a0c0e" stroke="#30363d" stroke-width="1.2"/>'
    header = (
        '<circle cx="30" cy="29" r="4" fill="#3fb950"/>'
        '<text x="43" y="35" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="16" font-weight="700" letter-spacing="0.8" fill="#e6edf3">TECH STACK</text>'
        '<text x="808" y="34" text-anchor="end" font-family="Arial, Helvetica, sans-serif" font-size="10.5" fill="#8b949e">ACROSS MY PROJECTS</text>'
        '<line x1="28" y1="46" x2="808" y2="46" stroke="#30363d" stroke-width="1"/>'
    )
    positions = ((28.0, 57.0), (426.0, 57.0), (28.0, 183.0), (426.0, 183.0), (28.0, 309.0), (426.0, 309.0))
    groups = "\n".join(_render_group(title, items, x, y) for (title, items), (x, y) in zip(GROUPS, positions))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="Grouped technology stack across my repositories">
<title>Tech stack grouped by languages, frontend and mobile, backend and AI, data and platforms, desktop and documents, and developer tools</title>
{panel}
{header}
{groups}
</svg>
'''
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(svg, encoding="utf-8")
    return output


if __name__ == "__main__":
    print(f"Generated technology stack card: {build_tech_stack_svg()}")
