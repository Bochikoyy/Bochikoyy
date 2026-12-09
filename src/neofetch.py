"""Clean minimalist fastfetch panel renderer with character-by-character SVG typewriter motto."""

from __future__ import annotations
from html import escape

from src.theme import MONO_FONT_STACK


def _resolve_sections(profile: dict) -> list[dict]:
    """Return structured sections from profile config."""
    if "sections" in profile and profile["sections"]:
        return profile["sections"]

    rows = profile.get("rows", [])
    return [
        {
            "title": profile.get("header", "chrisnel@bochikoyy"),
            "rows": rows,
        },
    ]


def _format_section_title(title_raw: str, text_primary: str, accent_orange: str, text_label: str) -> str:
    """Render section titles with their accent separators."""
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
    """Render the typewriter motto headline and clean bracket-free metadata sections."""
    accent_orange = theme.get("accent_orange", "#e8722a")
    text_primary = theme.get("text_primary", "#e6edf3")
    text_label = theme.get("text_label", "#8b949e")

    motto_raw = profile.get("prompt_command", "I build. I learn. I keep improving.")
    motto_esc = escape(motto_raw)
    motto_fs = 15.2
    char_w = motto_fs * 0.60
    text_start_x = panel_x + 2 * char_w
    n_chars = max(1, len(motto_raw))
    full_text_w = n_chars * char_w

    lines: list[str] = [f'  <g class="fastfetch-panel" font-family="{MONO_FONT_STACK}">']

    # 1. Prompt Chevron + Typewriter-Animated Motto Headline (via SVG clipPath for universal browser support)
    lines.append(
        f'    <clipPath id="mottoTypeClip">'
        f'<rect x="{text_start_x:.1f}" y="{panel_y - 18.0:.1f}" width="{full_text_w + 2.0:.1f}" height="24.0" class="typewriter-clip-rect"/>'
        f'</clipPath>'
    )
    lines.append(
        f'    <text x="{panel_x:.1f}" y="{panel_y:.1f}" font-size="{motto_fs:.1f}" font-weight="700" fill="{accent_orange}">&gt;</text>'
    )
    lines.append(
        f'    <text x="{text_start_x:.1f}" y="{panel_y:.1f}" textLength="{full_text_w:.1f}" '
        f'clip-path="url(#mottoTypeClip)" '
        f'font-size="{motto_fs:.1f}" font-weight="700" fill="{text_primary}">{motto_esc}</text>'
    )
    lines.append(
        f'    <rect x="{text_start_x + full_text_w + 4.0:.1f}" y="{panel_y - 12.5:.1f}" width="7.5" height="14.8" rx="1" '
        f'fill="{accent_orange}" class="typewriter-cursor"/>'
    )

    # Subtle hairline divider beneath motto
    div_y = panel_y + 14.0
    lines.append(
        f'    <line x1="{panel_x:.1f}" y1="{div_y:.1f}" x2="{panel_x + panel_w:.1f}" y2="{div_y:.1f}" '
        f'stroke="#262c34" stroke-width="1.1"/>'
    )

    # 2. Render the configured profile section and its metadata rows.
    sections = _resolve_sections(profile)
    cur_y = div_y + 25.0
    row_step = 22.4
    row_fs = 13.7
    val_x = panel_x + 108.0
    value_chars = max(16, int((panel_x + panel_w - val_x) / (row_fs * 0.60)))
    value_line_step = row_fs * 1.05

    for sec in sections:
        sec_rows: list[list[str]] = sec.get("rows", [])
        if not sec_rows:
            continue

        title_svg = _format_section_title(str(sec.get("title", "")), text_primary, accent_orange, text_label)
        lines.append(
            f'    <text x="{panel_x:.1f}" y="{cur_y:.1f}" font-size="14.4" font-weight="700">{title_svg}</text>'
        )

        row_y = cur_y + row_step
        for pair in sec_rows:
            k_raw = str(pair[0])
            v_raw = str(pair[1])
            val_col = accent_orange if k_raw.strip().lower() == "streak" else text_primary
            value_lines: list[str] = []
            current_line = ""
            groups = [group.strip() for group in v_raw.split(" · ")]
            for group in groups:
                candidate = f"{current_line} · {group}" if current_line else group
                if current_line and len(candidate) > value_chars:
                    value_lines.append(current_line)
                    current_line = group
                else:
                    current_line = candidate
            if current_line or not value_lines:
                value_lines.append(current_line)

            lines.append(
                f'    <text x="{panel_x:.1f}" y="{row_y:.1f}" font-size="{row_fs:.1f}" font-weight="600" fill="{text_label}">{escape(k_raw)}</text>'
            )
            for line_idx, value_line in enumerate(value_lines):
                value_y = row_y + line_idx * value_line_step
                lines.append(
                    f'    <text x="{val_x:.1f}" y="{value_y:.1f}" font-size="{row_fs:.1f}" font-weight="600" fill="{val_col}">{escape(value_line)}</text>'
                )
            row_y += row_step + (len(value_lines) - 1) * value_line_step

        cur_y = row_y + 7.1

    lines.append("  </g>")
    return "\n".join(lines)
