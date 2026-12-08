"""Neofetch prompt bar and system details panel renderer."""

from __future__ import annotations
from html import escape

from src.theme import MONO_FONT_STACK


def build_prompt_bar_content(
    box_x: float,
    box_y: float,
    box_h: float,
    profile: dict,
    theme: dict,
) -> str:
    """Render the top terminal command prompt text and blinking block cursor."""
    prompt_user_raw = profile.get("prompt_user", "chrisnel@bochikoyy")
    prompt_cmd_raw = profile.get("prompt_command", "I build, I learn, I keep improving.")
    prompt_user = escape(prompt_user_raw)
    prompt_cmd = escape(prompt_cmd_raw)

    accent_orange = theme.get("accent_orange", "#e8722a")
    accent_green = theme.get("accent_green", "#5ce08e")
    text_primary = theme.get("text_primary", "#e4ede7")
    text_label = theme.get("text_label", "#8aa893")

    text_x = box_x + 24.0
    text_y = box_y + box_h * 0.62

    # Approximate cursor X after monospace prompt string
    total_chars = len(prompt_user_raw) + 5 + len(prompt_cmd_raw)
    cursor_x = text_x + total_chars * 9.85 + 4.0
    cursor_y = text_y - 13.5

    return (
        f'  <g font-family="{MONO_FONT_STACK}">\n'
        f'    <text x="{text_x:.1f}" y="{text_y:.1f}" font-size="16.2" font-weight="600">'
        f'<tspan fill="{accent_orange}" font-weight="700">{prompt_user}</tspan>'
        f'<tspan fill="{text_label}"> ~ </tspan>'
        f'<tspan fill="{accent_green}" font-weight="700">% </tspan>'
        f'<tspan fill="{text_primary}">{prompt_cmd}</tspan>'
        f'</text>\n'
        f'    <rect x="{cursor_x:.1f}" y="{cursor_y:.1f}" width="8.5" height="16.5" rx="1" '
        f'fill="{accent_green}" class="cursor-blink"/>\n'
        f'  </g>'
    )


def build_neofetch_panel(
    panel_x: float,
    panel_y: float,
    profile: dict,
    theme: dict,
) -> str:
    """Render the right-side neofetch header, key-value metadata rows, and palette swatches."""
    header_raw = profile.get("header", "chrisnel@bochikoyy")
    accent_orange = theme.get("accent_orange", "#e8722a")
    accent_green = theme.get("accent_green", "#5ce08e")
    text_primary = theme.get("text_primary", "#e4ede7")
    text_label = theme.get("text_label", "#8aa893")
    swatches = theme.get(
        "swatches",
        ["#1c2920", "#364f3e", "#6b8f76", "#e4ede7", "#e8722a", "#f5b041", "#4ade80", "#38bdf8"],
    )

    lines: list[str] = [f'  <g class="neofetch-info" font-family="{MONO_FONT_STACK}">']

    if "@" in header_raw:
        user_part, host_part = header_raw.split("@", 1)
        header_svg = (
            f'<tspan fill="{text_primary}">{escape(user_part)}</tspan>'
            f'<tspan fill="{accent_orange}">@</tspan>'
            f'<tspan fill="{text_primary}">{escape(host_part)}</tspan>'
        )
    else:
        header_svg = f'<tspan fill="{text_primary}">{escape(header_raw)}</tspan>'

    lines.append(
        f'    <text x="{panel_x:.1f}" y="{panel_y:.1f}" font-size="14.2" font-weight="700">{header_svg}</text>'
    )

    underline_w = max(72.0, len(header_raw) * 8.6)
    underline_y = panel_y + 8.0
    lines.append(
        f'    <line x1="{panel_x:.1f}" y1="{underline_y:.1f}" '
        f'x2="{panel_x + underline_w:.1f}" y2="{underline_y:.1f}" '
        f'stroke="{text_label}" stroke-opacity="0.65" stroke-width="1.2"/>'
    )

    rows: list[list[str]] = profile.get("rows", [])
    row_start_y = panel_y + 30.0
    row_step_y = 25.0
    val_x = panel_x + 104.0

    for idx, pair in enumerate(rows):
        key_str = escape(str(pair[0]))
        val_str = escape(str(pair[1]))
        ry = row_start_y + idx * row_step_y

        key_lower = pair[0].strip().lower()
        if key_lower == "streak":
            val_color = accent_orange
        elif key_lower == "companion":
            val_color = accent_green
        else:
            val_color = text_primary

        lines.append(
            f'    <text x="{panel_x:.1f}" y="{ry:.1f}" font-size="13.0" font-weight="600" fill="{text_label}">{key_str}</text>'
        )
        lines.append(
            f'    <text x="{val_x:.1f}" y="{ry:.1f}" font-size="13.0" font-weight="600" fill="{val_color}">{val_str}</text>'
        )

    swatch_y = row_start_y + len(rows) * row_step_y + 8.0
    sw_w = 24.0
    sw_h = 14.5
    sw_gap = 2.0
    lines.append('    <g class="color-swatches">')
    for s_i, hex_c in enumerate(swatches):
        sx = panel_x + s_i * (sw_w + sw_gap)
        lines.append(
            f'      <rect x="{sx:.1f}" y="{swatch_y:.1f}" width="{sw_w:.1f}" height="{sw_h:.1f}" rx="1.5" fill="{hex_c}"/>'
        )
    lines.append("    </g>")

    lines.append("  </g>")
    return "\n".join(lines)
