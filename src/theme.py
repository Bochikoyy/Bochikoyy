"""Ambient space & aurora-green SVG background, styles, and glass terminal containers."""

from __future__ import annotations
import base64
from io import BytesIO
import numpy as np
from PIL import Image, ImageDraw


MONO_FONT_STACK = (
    "ui-monospace, 'Cascadia Mono', 'Segoe UI Mono', 'SFMono-Regular', "
    "Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', Courier, monospace"
)


def _generate_aurora_data_uri(width: int, height: int, scale: int = 2) -> str:
    """Synthesize a smooth, grain-dithered space aurora backdrop matching the ambient green reference."""
    gw = max(120, width // scale)
    gh = max(60, height // scale)

    yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    nx = xx / max(1.0, gw - 1.0)
    ny = yy / max(1.0, gh - 1.0)

    # Base deep space gradient: slightly cooler obsidian on right & bottom-left
    r = np.full((gh, gw), 6.0, dtype=np.float32)
    g = np.full((gh, gw), 10.0, dtype=np.float32)
    b = np.full((gh, gw), 8.5, dtype=np.float32)

    # Ribbon 1: Sweeping upper-center aurora curtain (soft diagonal wave)
    wave_y1 = 0.24 + 0.08 * np.sin(nx * 3.6 - 0.5)
    g1 = np.exp(-(((nx - 0.45) / 0.34) ** 2 + ((ny - wave_y1) / 0.34) ** 2))

    # Ribbon 2: Upper-left warm moss/aurora sweep (sampled from reference image 2)
    g2 = np.exp(-(((nx - 0.13) / 0.30) ** 2 + ((ny - 0.16) / 0.32) ** 2))

    # Ribbon 3: Center-mid atmospheric green glow behind portrait & stats
    g3 = np.exp(-(((nx - 0.48) / 0.40) ** 2 + ((ny - 0.52) / 0.38) ** 2))

    # Ribbon 4: Subtle teal-emerald aurora wisp on upper-right
    g4 = np.exp(-(((nx - 0.82) / 0.24) ** 2 + ((ny - 0.26) / 0.26) ** 2))

    r += g1 * 24.0 + g2 * 22.0 + g3 * 14.0 + g4 * 9.0
    g += g1 * 44.0 + g2 * 38.0 + g3 * 27.0 + g4 * 24.0
    b += g1 * 27.0 + g2 * 20.0 + g3 * 17.0 + g4 * 19.0

    # Deterministic subtle film-grain dithering (~1.3 intensity) eliminates 8-bit dark banding
    rng = np.random.default_rng(seed=20261209)
    grain = rng.normal(0.0, 1.25, size=(gh, gw)).astype(np.float32)
    r = np.clip(r + grain * 0.85, 0, 255).astype(np.uint8)
    g = np.clip(g + grain * 1.05, 0, 255).astype(np.uint8)
    b = np.clip(b + grain * 0.90, 0, 255).astype(np.uint8)

    rgb = np.stack([r, g, b], axis=-1)
    im = Image.fromarray(rgb, mode="RGB").resize((width, height), Image.Resampling.BICUBIC)

    # Apply rounded-corner alpha mask so outer corners match SVG rx=12 cleanly
    mask = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([(0, 0), (width - 1, height - 1)], radius=12, fill=255)
    rgba = im.convert("RGBA")
    rgba.putalpha(mask)

    buf = BytesIO()
    rgba.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_svg_defs_and_styles(theme: dict, animate_owl: bool = True) -> str:
    """Return SVG <defs> (animated aurora overlay gradient) and <style> (ambient animations)."""
    owl_anim_css = (
        "    .owl-bob { animation: owlPerchBob 3.6s ease-in-out infinite; }\n"
        if animate_owl
        else ""
    )

    return f"""  <defs>
    <!-- Live browser breathing aurora shimmer layered over the dithered space canvas -->
    <radialGradient id="auroraShimmer" cx="44%" cy="25%" r="58%">
      <stop offset="0%" stop-color="#4ca362" stop-opacity="0.18"/>
      <stop offset="50%" stop-color="#275c35" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#050906" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <style>
    .aurora-shimmer {{
      animation: auroraBreathe 7.5s ease-in-out infinite alternate;
    }}
    .cursor-blink {{
      animation: cursorBlink 1.15s steps(2, start) infinite;
    }}
{owl_anim_css}    @keyframes auroraBreathe {{
      0% {{ opacity: 0.25; }}
      100% {{ opacity: 0.95; }}
    }}
    @keyframes owlPerchBob {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-1.4px); }}
    }}
    @keyframes cursorBlink {{
      0%, 49% {{ opacity: 0.85; }}
      50%, 100% {{ opacity: 0; }}
    }}
  </style>"""


def build_aurora_background(width: int, height: int) -> str:
    """Render the grain-dithered ambient space aurora canvas, shimmer veil, and subtle starlight."""
    data_uri = _generate_aurora_data_uri(width, height)

    stars = [
        (46, 15, 0.9, 0.30), (138, 13, 0.7, 0.22), (268, 16, 1.0, 0.26),
        (422, 13, 0.8, 0.20), (588, 15, 1.1, 0.30), (748, 14, 0.7, 0.24),
        (892, 17, 0.9, 0.26), (944, 88, 0.8, 0.22), (16, 142, 0.8, 0.24),
        (946, 248, 1.0, 0.26), (15, 368, 0.7, 0.20), (943, 432, 0.8, 0.24),
        (82, 463, 0.8, 0.22), (344, 466, 0.9, 0.24), (692, 464, 0.7, 0.20),
        (868, 462, 1.0, 0.26), (512, 91, 0.75, 0.22), (210, 92, 0.7, 0.20),
    ]
    star_elems = "\n".join(
        f'    <circle cx="{sx}" cy="{sy}" r="{sr}" fill="#d4f5dd" opacity="{so}"/>'
        for sx, sy, sr, so in stars
    )

    return f"""  <!-- Ambient Space & Aurora Green Backdrop -->
  <image href="{data_uri}" x="0" y="0" width="{width}" height="{height}"/>
  <rect width="{width}" height="{height}" rx="12" fill="url(#auroraShimmer)" fill-opacity="0.35" class="aurora-shimmer"/>
  <g class="starlight">
{star_elems}
  </g>
  <!-- Subtle outer card frame -->
  <rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="11.5" fill="none" stroke="#457853" stroke-opacity="0.45" stroke-width="1.5"/>"""


def build_terminal_box(x: float, y: float, w: float, h: float, theme: dict) -> str:
    """Render a translucent dark-glass terminal container letting the aurora glow shine clearly behind."""
    border_col = theme.get("terminal_border", "#6ca87e")
    border_op = theme.get("terminal_border_opacity", 0.42)
    return (
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" '
        f'fill="#050b07" fill-opacity="0.28" stroke="{border_col}" stroke-opacity="{border_op}" stroke-width="1.2"/>'
    )
