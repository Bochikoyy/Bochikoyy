"""Ambient space & aurora-green SVG background, styles, and glass terminal containers."""

from __future__ import annotations


def build_svg_defs_and_styles(theme: dict, animate_owl: bool = True) -> str:
    """Return SVG <defs> (aurora radial gradients) and <style> (ambient animations & typography)."""
    owl_anim_css = (
        "    .owl-bob { animation: owlPerchBob 3.6s ease-in-out infinite; }\n"
        if animate_owl
        else ""
    )

    return f"""  <defs>
    <!-- Base space obsidian vignette -->
    <linearGradient id="spaceBase" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070f09"/>
      <stop offset="50%" stop-color="{theme.get('bg_base', '#050906')}"/>
      <stop offset="100%" stop-color="#030604"/>
    </linearGradient>

    <!-- Aurora Cloud 1: Upper-center atmospheric forest emerald -->
    <radialGradient id="auroraCenter" cx="44%" cy="22%" r="58%" fx="42%" fy="18%">
      <stop offset="0%" stop-color="#2e6840" stop-opacity="0.56"/>
      <stop offset="38%" stop-color="#1d462a" stop-opacity="0.34"/>
      <stop offset="72%" stop-color="#0f2617" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#050906" stop-opacity="0"/>
    </radialGradient>

    <!-- Aurora Cloud 2: Upper-left sage mist (matches reference ambient green sweep) -->
    <radialGradient id="auroraLeft" cx="14%" cy="16%" r="52%">
      <stop offset="0%" stop-color="#356f45" stop-opacity="0.44"/>
      <stop offset="45%" stop-color="#1b3d25" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#050906" stop-opacity="0"/>
    </radialGradient>

    <!-- Aurora Cloud 3: Lower-center subtle deep emerald glow -->
    <radialGradient id="auroraBottom" cx="52%" cy="86%" r="50%">
      <stop offset="0%" stop-color="#235434" stop-opacity="0.38"/>
      <stop offset="55%" stop-color="#122d1b" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#050906" stop-opacity="0"/>
    </radialGradient>

    <!-- Aurora Cloud 4: Right-side faint cyan-emerald space wisp -->
    <radialGradient id="auroraRight" cx="84%" cy="38%" r="44%">
      <stop offset="0%" stop-color="#1f5439" stop-opacity="0.28"/>
      <stop offset="55%" stop-color="#0e291b" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#050906" stop-opacity="0"/>
    </radialGradient>

    <!-- Terminal card glass gradient -->
    <linearGradient id="terminalGlass" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#09120c" stop-opacity="0.56"/>
      <stop offset="100%" stop-color="#050a07" stop-opacity="0.68"/>
    </linearGradient>
  </defs>

  <style>
    .mono {{
      font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Mono', Consolas, 'Courier New', monospace;
    }}
    .aurora-pulse {{
      animation: auroraBreathe 9s ease-in-out infinite alternate;
    }}
    .aurora-pulse-slow {{
      animation: auroraBreathe 13s ease-in-out infinite alternate-reverse;
    }}
    .cursor-blink {{
      animation: cursorBlink 1.15s steps(2, start) infinite;
    }}
{owl_anim_css}    @keyframes auroraBreathe {{
      0% {{ opacity: 0.82; }}
      100% {{ opacity: 1.0; }}
    }}
    @keyframes owlPerchBob {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-1.4px); }}
    }}
    @keyframes cursorBlink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
  </style>"""


def build_aurora_background(width: int, height: int) -> str:
    """Render the deep space base, layered aurora-green clouds, and subtle distant starlight."""
    # Deterministic faint space dust coordinates in outer margins for subtle space ambiance
    stars = [
        (42, 24, 0.9, 0.24), (128, 18, 0.7, 0.18), (264, 15, 1.0, 0.22),
        (418, 22, 0.8, 0.16), (586, 14, 1.1, 0.25), (742, 20, 0.7, 0.20),
        (888, 26, 0.9, 0.22), (934, 88, 0.8, 0.18), (22, 142, 0.8, 0.20),
        (942, 248, 1.0, 0.22), (18, 368, 0.7, 0.17), (938, 432, 0.8, 0.20),
        (76, 524, 0.8, 0.18), (340, 528, 0.9, 0.20), (690, 525, 0.7, 0.16),
        (865, 520, 1.0, 0.22),
    ]
    star_elems = "\n".join(
        f'    <circle cx="{sx}" cy="{sy}" r="{sr}" fill="#b7f0c9" opacity="{so}"/>'
        for sx, sy, sr, so in stars
    )

    return f"""  <!-- Ambient Space & Aurora Green Backdrop -->
  <rect width="{width}" height="{height}" rx="14" fill="url(#spaceBase)"/>
  <g class="aurora-pulse">
    <rect width="{width}" height="{height}" rx="14" fill="url(#auroraCenter)"/>
    <rect width="{width}" height="{height}" rx="14" fill="url(#auroraLeft)"/>
  </g>
  <g class="aurora-pulse-slow">
    <rect width="{width}" height="{height}" rx="14" fill="url(#auroraBottom)"/>
    <rect width="{width}" height="{height}" rx="14" fill="url(#auroraRight)"/>
  </g>
  <g class="starlight">
{star_elems}
  </g>
  <!-- Subtle outer card frame -->
  <rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="13.5" fill="none" stroke="#2a4d35" stroke-opacity="0.42" stroke-width="1.5"/>"""


def build_terminal_box(x: float, y: float, w: float, h: float, theme: dict) -> str:
    """Render a translucent dark-glass terminal container letting the aurora glow bleed softly through."""
    border_col = theme.get("terminal_border", "#4b7f5c")
    border_op = theme.get("terminal_border_opacity", 0.44)
    return (
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" '
        f'fill="url(#terminalGlass)" stroke="{border_col}" stroke-opacity="{border_op}" stroke-width="1.2"/>'
    )
