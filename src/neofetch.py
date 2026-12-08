"""Neofetch prompt bar and system details panel renderer."""

from __future__ import annotations
from html import escape


def build_prompt_bar_content(
    box_x: float,
    box_y: float,
    box_h: float,
    profile: dict,
    theme: dict,
) -> str:
    """Render the top terminal command prompt text and blinking cursor."""
    prompt_user = escape(profile.get("prompt_user", "chrisnel@bochikoyy"))
    prompt_cmd = escape(profile.get("prompt_command", "I build. I learn. I keep improving."))

    accent_orange = theme.get("accent_orange", "#e8722a")
    accent_green = theme.get("accent_green", "#5ce08e")
    text_primary = theme.get("text_primary", "#e4ede7")
    text_label = theme.get("text_label", "#7c9985")

    text_x = box_x + 24.0
    text_y = box_y + box_h * 0.61

    return (
        f'  <text x="{text_x:.1f}" y="{text_y:.1f}" class="mono" font-size="17.5" font-weight="500">\n'
        f'    <tspan fill="{accent_orange}" font-weight="700">{prompt_user}</tspan>\n'
        f'    <tspan fill="{text_label}"> ~ </tspan>\n'
        f'    <tspan fill="{accent_green}" font-weight="700">% </tspan>\n'
        f'    <tspan fill="{text_primary}">{prompt_cmd}</tspan>\n'
        f'    <tspan fill="{accent_green}" class="cursor-blink">&#9610;</tspan>\n'
        f'  </text>'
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
    text_label = theme.get("text_label", "#7c9985")
    swatches = theme.get(
        "swatches",
        ["#1c2920", "#364f3e", "#6b8f76", "#e4ede7", "#e8722a", "#f5b041", "#4ade80", "#38bdf8"],
    )

    lines: list[str] = ['  <g class="neofetch-info mono">']

    # Header: split on '@' to highlight '@' in owl-orange like the reference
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
        f'    <text x="{panel_x:.1f}" y="{panel_y:.1f}" font-size="14.5" font-weight="700">{header_svg}</text>'
    )

    # Crisp underline beneath header
    underline_w = max(72.0, len(header_raw) * 8.8)
    underline_y = panel_y + 7.5
    lines.append(
        f'    <line x1="{panel_x:.1f}" y1="{underline_y:.1f}" '
        f'x2="{panel_x + underline_w:.1f}" y2="{underline_y:.1f}" '
        f'stroke="{text_label}" stroke-opacity="0.65" stroke-width="1.3"/>'
    )

    # Key-value system rows
    rows: list[list[str]] = profile.get("rows", [])
    row_start_y = panel_y + 30.0
    row_step_y = 25.5
    val_x = panel_x + 98.0

    for idx, pair in enumerate(rows):
        key_str = escape(str(pair[0]))
        val_str = escape(str(pair[1]))
        ry = row_start_y + idx * row_step_y

        # Highlight Streak in warm owl-orange (matching reference) and Companion subtly if desired
        key_lower = pair[0].strip().lower()
        if key_lower == "streak":
            val_color = accent_orange
        elif key_lower == "companion":
            val_color = accent_green
        else:
            val_color = text_primary

        lines.append(
            f'    <text x="{panel_x:.1f}" y="{ry:.1f}" font-size="13.2" font-weight="500" fill="{text_label}">{key_str}</text>'
        )
        lines.append(
            f'    <text x="{val_x:.1f}" y="{ry:.1f}" font-size="13.2" font-weight="500" fill="{val_color}">{val_str}</text>'
        )

    # Color palette swatches at bottom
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
