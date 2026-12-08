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
    text_primary = theme.get("text_primary", "#e6edf3")
    text_label = theme.get("text_label", "#8b949e")

    font_size = 17.4
    text_x = box_x + 24.0
    text_y = box_y + box_h * 0.63

    total_chars = len(prompt_user_raw) + 5 + len(prompt_cmd_raw)
    cursor_x = text_x + total_chars * (font_size * 0.602) + 5.0
    cursor_y = text_y - 14.5

    return (
        f'  <g font-family="{MONO_FONT_STACK}">\n'
        f'    <text x="{text_x:.1f}" y="{text_y:.1f}" font-size="{font_size:.1f}" font-weight="600">'
        f'<tspan fill="{accent_orange}" font-weight="700">{prompt_user}</tspan>'
        f'<tspan fill="{text_label}"> ~ % </tspan>'
        f'<tspan fill="{text_primary}">{prompt_cmd}</tspan>'
        f'</text>\n'
        f'    <rect x="{cursor_x:.1f}" y="{cursor_y:.1f}" width="8.5" height="17.0" rx="1" '
        f'fill="{text_label}" class="cursor-blink"/>\n'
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
    text_primary = theme.get("text_primary", "#e6edf3")
    text_label = theme.get("text_label", "#8b949e")
    swatches = theme.get(
        "swatches",
        ["#21262d", "#484f58", "#8b949e", "#e6edf3", "#e8722a", "#d29922", "#3fb950", "#58a6ff"],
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

    header_fs = 16.0
    lines.append(
        f'    <text x="{panel_x:.1f}" y="{panel_y:.1f}" font-size="{header_fs:.1f}" font-weight="700">{header_svg}</text>'
    )

    underline_w = max(84.0, len(header_raw) * (header_fs * 0.60))
    underline_y = panel_y + 9.0
    lines.append(
        f'    <line x1="{panel_x:.1f}" y1="{underline_y:.1f}" '
        f'x2="{panel_x + underline_w:.1f}" y2="{underline_y:.1f}" '
        f'stroke="{text_label}" stroke-opacity="0.55" stroke-width="1.3"/>'
    )

    rows: list[list[str]] = profile.get("rows", [])
    row_start_y = panel_y + 34.0
    row_step_y = 26.8
    row_fs = 14.2
    val_x = panel_x + 102.0

    for idx, pair in enumerate(rows):
        key_str = escape(str(pair[0]))
        val_str = escape(str(pair[1]))
        ry = row_start_y + idx * row_step_y

        key_lower = pair[0].strip().lower()
        val_color = accent_orange if key_lower == "streak" else text_primary

        lines.append(
            f'    <text x="{panel_x:.1f}" y="{ry:.1f}" font-size="{row_fs:.1f}" font-weight="600" fill="{text_label}">{key_str}</text>'
        )
        lines.append(
            f'    <text x="{val_x:.1f}" y="{ry:.1f}" font-size="{row_fs:.1f}" font-weight="600" fill="{val_color}">{val_str}</text>'
        )

    swatch_y = row_start_y + len(rows) * row_step_y + 10.0
    sw_w = 30.0
    sw_h = 17.0
    sw_gap = 2.5
    lines.append('    <g class="color-swatches">')
    for s_i, hex_c in enumerate(swatches):
        sx = panel_x + s_i * (sw_w + sw_gap)
        lines.append(
            f'      <rect x="{sx:.1f}" y="{swatch_y:.1f}" width="{sw_w:.1f}" height="{sw_h:.1f}" rx="1.5" fill="{hex_c}"/>'
        )
    lines.append("    </g>")

    lines.append("  </g>")
    return "\n".join(lines)
