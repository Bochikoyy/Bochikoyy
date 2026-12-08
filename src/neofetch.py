"""Fastfetch-style right panel renderer with inline motto header and crisp SVG vector tree connectors."""

from __future__ import annotations
from html import escape

from src.theme import MONO_FONT_STACK


def _resolve_sections(profile: dict) -> list[dict]:
    """Return structured fastfetch sections from profile config (supports explicit sections or flat rows)."""
    if "sections" in profile and profile["sections"]:
        return profile["sections"]

    rows = profile.get("rows", [])
    split_idx = min(5, len(rows))
    return [
        {
            "title": profile.get("header", "chrisnel@bochikoyy"),
            "rows": rows[:split_idx],
        },
        {
            "title": "github.stats",
            "rows": rows[split_idx:],
        },
    ]


def _format_section_title(title_raw: str, text_primary: str, accent_orange: str, text_label: str) -> str:
    """Style section header title with subtle accent coloring on '@' or '.' separator."""
    if "@" in title_raw:
        left, right = title_raw.split("@", 1)
        return (
            f'<tspan fill="{text_primary}">{escape(left)}</tspan>'
            f'<tspan fill="{accent_orange}">@</tspan>'
            f'<tspan fill="{text_primary}">{escape(right)}</tspan>'
        )
    if "." in title_raw:
        left, right = title_raw.split(".", 1)
        return (
            f'<tspan fill="{text_primary}">{escape(left)}</tspan>'
            f'<tspan fill="{accent_orange}">.</tspan>'
            f'<tspan fill="{text_label}">{escape(right)}</tspan>'
        )
    return f'<tspan fill="{text_primary}">{escape(title_raw)}</tspan>'


def build_neofetch_panel(
    panel_x: float,
    panel_y: float,
    panel_w: float,
    profile: dict,
    theme: dict,
) -> str:
    """Render the inline motto headline, vector-tree fastfetch groups, and palette swatches."""
    accent_orange = theme.get("accent_orange", "#e8722a")
    text_primary = theme.get("text_primary", "#e6edf3")
    text_label = theme.get("text_label", "#8b949e")
    tree_stroke = "#3d444d"
    swatches = theme.get(
        "swatches",
        ["#21262d", "#484f58", "#8b949e", "#e6edf3", "#e8722a", "#d29922", "#3fb950", "#58a6ff"],
    )

    motto_raw = profile.get("prompt_command", "I build. I learn. I keep improving.")
    motto_esc = escape(motto_raw)
    motto_fs = 15.2
    cursor_x = panel_x + (len(motto_raw) + 2) * (motto_fs * 0.602) + 4.0

    lines: list[str] = [f'  <g class="fastfetch-panel" font-family="{MONO_FONT_STACK}">']

    # 1. Inline Motto / Command Headline
    lines.append(
        f'    <text x="{panel_x:.1f}" y="{panel_y:.1f}" font-size="{motto_fs:.1f}" font-weight="700">'
        f'<tspan fill="{accent_orange}">&gt; </tspan>'
        f'<tspan fill="{text_primary}">{motto_esc}</tspan>'
        f'</text>'
    )
    lines.append(
        f'    <rect x="{cursor_x:.1f}" y="{panel_y - 12.5:.1f}" width="7.5" height="14.8" rx="1" '
        f'fill="{accent_orange}" class="cursor-blink"/>'
    )

    # Hairline rule separating motto from fastfetch tree sections
    div_y = panel_y + 13.5
    lines.append(
        f'    <line x1="{panel_x:.1f}" y1="{div_y:.1f}" x2="{panel_x + panel_w:.1f}" y2="{div_y:.1f}" '
        f'stroke="#262c34" stroke-width="1.1"/>'
    )

    # 2. Vector-Tree Fastfetch Sections
    sections = _resolve_sections(profile)
    cur_y = div_y + 23.0
    row_step = 23.2
    row_fs = 13.6
    rail_x = panel_x + 4.0
    branch_end_x = panel_x + 15.0
    key_x = panel_x + 22.0
    val_x = panel_x + 118.0

    for sec in sections:
        sec_rows: list[list[str]] = sec.get("rows", [])
        if not sec_rows:
            continue

        title_svg = _format_section_title(str(sec.get("title", "")), text_primary, accent_orange, text_label)
        header_mid_y = cur_y - 4.2
        last_row_y = cur_y + len(sec_rows) * row_step
        last_mid_y = last_row_y - 4.2

        # Smooth rounded vector rail: curves out from top header (╭─) down to bottom row (╰─)
        lines.append(
            f'    <path d="M {branch_end_x:.1f} {header_mid_y:.1f} '
            f'H {rail_x + 4:.1f} A 4 4 0 0 0 {rail_x:.1f} {header_mid_y + 4:.1f} '
            f'V {last_mid_y - 4:.1f} A 4 4 0 0 0 {rail_x + 4:.1f} {last_mid_y:.1f} '
            f'H {branch_end_x:.1f}" '
            f'fill="none" stroke="{tree_stroke}" stroke-width="1.3" stroke-linecap="round"/>'
        )

        # Section Title
        lines.append(
            f'    <text x="{key_x:.1f}" y="{cur_y:.1f}" font-size="14.2" font-weight="700">{title_svg}</text>'
        )

        # Intermediate horizontal ticks (├─) and Key-Value text
        for r_idx, pair in enumerate(sec_rows):
            ry = cur_y + (r_idx + 1) * row_step
            rmid = ry - 4.2
            if r_idx < len(sec_rows) - 1:
                lines.append(
                    f'    <line x1="{rail_x:.1f}" y1="{rmid:.1f}" x2="{branch_end_x:.1f}" y2="{rmid:.1f}" '
                    f'stroke="{tree_stroke}" stroke-width="1.3" stroke-linecap="round"/>'
                )

            k_raw = str(pair[0])
            v_raw = str(pair[1])
            val_col = accent_orange if k_raw.strip().lower() == "streak" else text_primary

            lines.append(
                f'    <text x="{key_x:.1f}" y="{ry:.1f}" font-size="{row_fs:.1f}" font-weight="600" fill="{text_label}">{escape(k_raw)}</text>'
            )
            lines.append(
                f'    <text x="{val_x:.1f}" y="{ry:.1f}" font-size="{row_fs:.1f}" font-weight="600" fill="{val_col}">{escape(v_raw)}</text>'
            )

        cur_y = last_row_y + 28.5

    # 3. Bottom Color Palette Swatches
    swatch_y = cur_y - 6.0
    sw_w = 29.5
    sw_h = 15.5
    sw_gap = 3.5
    lines.append('    <g class="color-swatches">')
    for s_i, hex_c in enumerate(swatches):
        sx = panel_x + s_i * (sw_w + sw_gap)
        lines.append(
            f'      <rect x="{sx:.1f}" y="{swatch_y:.1f}" width="{sw_w:.1f}" height="{sw_h:.1f}" rx="2.5" fill="{hex_c}"/>'
        )
    lines.append("    </g>")

    lines.append("  </g>")
    return "\n".join(lines)
