"""Unified single-window dark terminal theme (Ghostty/macOS style) with subtle ambient green mist."""

from __future__ import annotations
import base64
from html import escape
from io import BytesIO
import numpy as np
from PIL import Image, ImageDraw


MONO_FONT_STACK = (
    "ui-monospace, 'Cascadia Mono', 'Segoe UI Mono', 'SFMono-Regular', "
    "Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', Courier, monospace"
)


def _generate_window_body_uri(width: int, height: int, corner_radius: int = 8, scale: int = 2) -> str:
    """Synthesize a ~90%-black window body with a subtle deep-space aurora whisper and rounded bottom corners."""
    gw = max(120, int(width) // scale)
    gh = max(60, int(height) // scale)

    yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    nx = xx / max(1.0, gw - 1.0)
    ny = yy / max(1.0, gh - 1.0)

    # Pure deep terminal black base (#0a0c0e)
    r = np.full((gh, gw), 10.0, dtype=np.float32)
    g = np.full((gh, gw), 12.0, dtype=np.float32)
    b = np.full((gh, gw), 14.0, dtype=np.float32)

    # Subtle localized ambient aurora green mist in upper-center & upper-left negative space
    wave_y = 0.28 + 0.06 * np.sin(nx * 3.4 - 0.4)
    mist_center = np.exp(-(((nx - 0.42) / 0.28) ** 2 + ((ny - wave_y) / 0.30) ** 2))
    mist_left = np.exp(-(((nx - 0.14) / 0.22) ** 2 + ((ny - 0.22) / 0.26) ** 2))

    r += mist_center * 8.5 + mist_left * 6.5
    g += mist_center * 18.5 + mist_left * 13.5
    b += mist_center * 7.5 + mist_left * 5.0

    # Micro-grain dithering prevents 8-bit dark banding
    rng = np.random.default_rng(seed=20261209)
    grain = rng.normal(0.0, 0.9, size=(gh, gw)).astype(np.float32)
    r = np.clip(r + grain * 0.8, 0, 255).astype(np.uint8)
    g = np.clip(g + grain * 0.95, 0, 255).astype(np.uint8)
    b = np.clip(b + grain * 0.85, 0, 255).astype(np.uint8)

    im = Image.fromarray(np.stack([r, g, b], axis=-1), mode="RGB")

    # Rounded alpha mask matching the unified window's outer corners
    rad = max(3, corner_radius // scale)
    mask = Image.new("L", (gw, gh), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([(0, 0), (gw - 1, gh - 1)], radius=rad, fill=255)
    rgba = im.convert("RGBA")
    rgba.putalpha(mask)

    buf = BytesIO()
    rgba.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_svg_defs_and_styles(theme: dict, motto: str = "I build. I learn. I keep improving.") -> str:
    """Return SVG <style> definitions for character-by-character motto typewriter, cursor blink, and status pulse."""
    motto_fs = 15.2
    char_w = motto_fs * 0.60
    n_total = max(1, len(motto))
    full_w = n_total * char_w

    # Detect clause pause points at periods (e.g., "I build." -> 8, "I build. I learn." -> 17)
    stops: list[int] = []
    for idx, ch in enumerate(motto):
        if ch == "." and idx + 1 < n_total:
            stops.append(idx + 1)
    stops.append(n_total)

    if len(stops) == 3:
        c1, c2, c3 = stops[0], stops[1], stops[2]
        s1, s2, s3 = c1, max(1, c2 - c1), max(1, c3 - c2)
        f1, f2 = c1 / n_total, c2 / n_total
        dx0 = -full_w - 2.0
        dx1 = -(n_total - c1) * char_w - 2.0
        dx2 = -(n_total - c2) * char_w - 2.0
        type_keyframes = f"""    @keyframes typeReveal {{
      0% {{ transform: scaleX(0); animation-timing-function: steps({s1}, end); }}
      13%, 22% {{ transform: scaleX({f1:.5f}); animation-timing-function: steps({s2}, end); }}
      36%, 45% {{ transform: scaleX({f2:.5f}); animation-timing-function: steps({s3}, end); }}
      68%, 92% {{ transform: scaleX(1); animation-timing-function: steps({n_total}, end); }}
      98%, 100% {{ transform: scaleX(0); }}
    }}
    @keyframes typeCursorMove {{
      0% {{ transform: translateX({dx0:.2f}px); animation-timing-function: steps({s1}, end); }}
      13%, 22% {{ transform: translateX({dx1:.2f}px); animation-timing-function: steps({s2}, end); }}
      36%, 45% {{ transform: translateX({dx2:.2f}px); animation-timing-function: steps({s3}, end); }}
      68%, 92% {{ transform: translateX(0px); animation-timing-function: steps({n_total}, end); }}
      98%, 100% {{ transform: translateX({dx0:.2f}px); }}
    }}"""
    else:
        dx0 = -full_w - 2.0
        type_keyframes = f"""    @keyframes typeReveal {{
      0% {{ transform: scaleX(0); animation-timing-function: steps({n_total}, end); }}
      58%, 90% {{ transform: scaleX(1); animation-timing-function: steps({n_total}, end); }}
      97%, 100% {{ transform: scaleX(0); }}
    }}
    @keyframes typeCursorMove {{
      0% {{ transform: translateX({dx0:.2f}px); animation-timing-function: steps({n_total}, end); }}
      58%, 90% {{ transform: translateX(0px); animation-timing-function: steps({n_total}, end); }}
      97%, 100% {{ transform: translateX({dx0:.2f}px); }}
    }}"""

    return f"""  <style>
    .typewriter-clip-rect {{
      transform-box: fill-box;
      transform-origin: left center;
      animation: typeReveal 8.4s infinite;
    }}
    .typewriter-cursor {{
      animation: typeCursorMove 8.4s infinite, cursorBlink 0.9s steps(2, start) infinite;
    }}
    .status-pulse {{
      animation: statusPulse 2.6s ease-in-out infinite;
    }}
{type_keyframes}
    @keyframes cursorBlink {{
      0%, 55% {{ opacity: 0.92; }}
      56%, 100% {{ opacity: 0.18; }}
    }}
    @keyframes statusPulse {{
      0%, 100% {{ opacity: 1.0; }}
      50% {{ opacity: 0.38; }}
    }}
  </style>"""


def build_unified_window(
    x: float,
    y: float,
    w: float,
    h: float,
    titlebar_h: float,
    profile: dict,
    theme: dict,
) -> str:
    """Render a single unified Ghostty/macOS-style dark terminal window with top titlebar, tab, and status pill."""
    border_col = theme.get("terminal_border", "#30363d")
    border_op = theme.get("terminal_border_opacity", 0.90)
    text_label = theme.get("text_label", "#8b949e")
    accent_green = theme.get("accent_green", "#3fb950")

    raw_status = profile.get("status_badge", "active")
    status_text = escape(raw_status)

    data_uri = _generate_window_body_uri(int(round(w)), int(round(h)), corner_radius=8)
    cy = y + titlebar_h / 2.0
    div_y = y + titlebar_h

    # Compact right-side live status pill fitted snugly to text length
    pill_w = len(raw_status) * 7.2 + 34.0
    pill_h = 22.0
    pill_x = x + w - pill_w - 16.0
    pill_y = cy - pill_h / 2.0

    return f"""  <!-- Unified Single-Window Terminal Body -->
  <image href="{data_uri}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="none"/>

  <!-- Minimalist Top Window Titlebar Chrome -->
  <path d="M {x + 8:.1f} {y:.1f} H {x + w - 8:.1f} A 8 8 0 0 1 {x + w:.1f} {y + 8:.1f} V {div_y:.1f} H {x:.1f} V {y + 8:.1f} A 8 8 0 0 1 {x + 8:.1f} {y:.1f} Z"
        fill="#12161c" fill-opacity="0.94"/>
  <line x1="{x:.1f}" y1="{div_y:.1f}" x2="{x + w:.1f}" y2="{div_y:.1f}" stroke="{border_col}" stroke-opacity="0.80" stroke-width="1"/>

  <!-- Window Control Dots -->
  <g class="window-controls">
    <circle cx="{x + 22:.1f}" cy="{cy:.1f}" r="5.2" fill="#ff5f56" fill-opacity="0.82"/>
    <circle cx="{x + 40:.1f}" cy="{cy:.1f}" r="5.2" fill="#ffbd2e" fill-opacity="0.82"/>
    <circle cx="{x + 58:.1f}" cy="{cy:.1f}" r="5.2" fill="#27c93f" fill-opacity="0.82"/>
  </g>

  <!-- Live Status Pill (Right Side of Titlebar) -->
  <g font-family="{MONO_FONT_STACK}">
    <rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="{pill_h:.1f}" rx="11"
          fill="#0b110e" stroke="#26382c" stroke-width="1"/>
    <circle cx="{pill_x + 13:.1f}" cy="{cy:.1f}" r="3.4" fill="{accent_green}" class="status-pulse"/>
    <text x="{pill_x + 23:.1f}" y="{cy + 3.8:.1f}" font-size="11.2" font-weight="600" fill="{text_label}">{status_text}</text>
  </g>

  <!-- Outer Rounded Window Border -->
  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8"
        fill="none" stroke="{border_col}" stroke-opacity="{border_op}" stroke-width="1.2"/>"""
