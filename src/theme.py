"""Mostly-black GitHub-native terminal theme with a whisper-soft localized ambient green mist."""

from __future__ import annotations
import base64
from io import BytesIO
import numpy as np
from PIL import Image


MONO_FONT_STACK = (
    "ui-monospace, 'Cascadia Mono', 'Segoe UI Mono', 'SFMono-Regular', "
    "Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', Courier, monospace"
)


def _generate_terminal_interior_uri(width: int, height: int, scale: int = 2) -> str:
    """Synthesize a ~90%-black terminal interior with a subtle deep-space aurora whisper."""
    gw = max(120, int(width) // scale)
    gh = max(60, int(height) // scale)

    yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    nx = xx / max(1.0, gw - 1.0)
    ny = yy / max(1.0, gh - 1.0)

    # Pure deep terminal black base (#0a0c0e) across the entire box
    r = np.full((gh, gw), 10.0, dtype=np.float32)
    g = np.full((gh, gw), 12.0, dtype=np.float32)
    b = np.full((gh, gw), 14.0, dtype=np.float32)

    # Localized subtle ambient aurora mist in upper-center & upper-left negative space
    # Peaks gently around RGB(19, 31, 21) (#131f15) and fades rapidly into pure black (#0a0c0e)
    wave_y = 0.24 + 0.06 * np.sin(nx * 3.4 - 0.4)
    mist_center = np.exp(-(((nx - 0.42) / 0.28) ** 2 + ((ny - wave_y) / 0.30) ** 2))
    mist_left = np.exp(-(((nx - 0.14) / 0.22) ** 2 + ((ny - 0.18) / 0.25) ** 2))

    r += mist_center * 8.5 + mist_left * 6.5
    g += mist_center * 18.5 + mist_left * 13.5
    b += mist_center * 7.5 + mist_left * 5.0

    # Micro-grain dithering (~0.9 intensity) prevents dark 8-bit banding while staying velvety black
    rng = np.random.default_rng(seed=20261209)
    grain = rng.normal(0.0, 0.9, size=(gh, gw)).astype(np.float32)
    r = np.clip(r + grain * 0.8, 0, 255).astype(np.uint8)
    g = np.clip(g + grain * 0.95, 0, 255).astype(np.uint8)
    b = np.clip(b + grain * 0.85, 0, 255).astype(np.uint8)

    im = Image.fromarray(np.stack([r, g, b], axis=-1), mode="RGB")
    buf = BytesIO()
    im.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_svg_defs_and_styles(theme: dict) -> str:
    """Return SVG <style> definitions for subtle terminal cursor animation."""
    return """  <style>
    .cursor-blink {
      animation: cursorBlink 1.15s steps(2, start) infinite;
    }
    @keyframes cursorBlink {
      0%, 49% { opacity: 0.85; }
      50%, 100% { opacity: 0; }
    }
  </style>"""


def build_prompt_box(x: float, y: float, w: float, h: float, theme: dict) -> str:
    """Render the sleek black top prompt terminal box with neutral GitHub-consistent border."""
    bg_col = theme.get("terminal_bg", "#0a0c0e")
    border_col = theme.get("terminal_border", "#3d444d")
    border_op = theme.get("terminal_border_opacity", 0.85)
    return (
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" '
        f'fill="{bg_col}" stroke="{border_col}" stroke-opacity="{border_op}" stroke-width="1.2"/>'
    )


def build_main_terminal_box(x: float, y: float, w: float, h: float, theme: dict) -> str:
    """Render the main split terminal box: ~90% black interior with subtle ambient aurora mist and neutral border."""
    border_col = theme.get("terminal_border", "#3d444d")
    border_op = theme.get("terminal_border_opacity", 0.85)
    data_uri = _generate_terminal_interior_uri(int(round(w)), int(round(h)))

    return (
        f'  <image href="{data_uri}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="none"/>\n'
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" '
        f'fill="none" stroke="{border_col}" stroke-opacity="{border_op}" stroke-width="1.2"/>'
    )
