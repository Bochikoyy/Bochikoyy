"""Render a live, animated isometric GitHub contribution skyline as SVG."""

from __future__ import annotations

import json
from datetime import date, timedelta
from html import escape
from pathlib import Path


def _level(count: int, maximum: int) -> int:
    if count <= 0:
        return 0
    if maximum <= 0:
        return 1
    ratio = count / maximum
    return min(5, max(1, int(ratio * 5) + 1))


def _cube(x: float, y: float, z: int, size: float, colors: list[str]) -> str:
    """Return one small isometric cube, with height driven by contribution count."""
    h = 6.0 + z * 6.2
    half = size / 2
    top = f"{x:.1f},{y - h:.1f} {x + half:.1f},{y - h - half * .55:.1f} {x + size:.1f},{y - h:.1f} {x + half:.1f},{y - h + half * .55:.1f}"
    left = f"{x:.1f},{y - h:.1f} {x + half:.1f},{y - h + half * .55:.1f} {x + half:.1f},{y + half * .55:.1f} {x:.1f},{y:.1f}"
    right = f"{x + half:.1f},{y - h + half * .55:.1f} {x + size:.1f},{y - h:.1f} {x + size:.1f},{y:.1f} {x + half:.1f},{y + half * .55:.1f}"
    return (
        f'<g class="contribution-cube" data-level="{z}">'
        f'<polygon points="{top}" fill="{colors[2]}"/>'
        f'<polygon points="{left}" fill="{colors[1]}"/>'
        f'<polygon points="{right}" fill="{colors[0]}"/>'
        "</g>"
    )


def _shooting_star(index: int, width: int, height: int, accent: str) -> str:
    # Staggered lanes make the animation feel continuous while each star fires every 1.3s.
    start_x = -80 - (index % 3) * 40
    start_y = 70 + index * 62
    end_x = width + 120
    end_y = start_y - 175
    delay = -(index * 0.43)
    return f'''<g class="shooting-star" style="--delay:{delay:.2f}s">
  <path d="M {start_x} {start_y} L {start_x + 94} {start_y - 44}" stroke="{accent}" stroke-opacity="0.12" stroke-width="10" stroke-linecap="round"/>
  <path d="M {start_x} {start_y} L {start_x + 94} {start_y - 44}" stroke="{accent}" stroke-opacity="0.55" stroke-width="2" stroke-linecap="round"/>
  <circle cx="{start_x}" cy="{start_y}" r="4.5" fill="#d7ffe1"/>
  <animateTransform attributeName="transform" type="translate" from="0 0" to="{end_x - start_x:.1f} {end_y - start_y:.1f}" dur="1.3s" begin="{delay:.2f}s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.72;1" dur="1.3s" begin="{delay:.2f}s" repeatCount="indefinite"/>
</g>'''


def build_contribution_svg(
    config_path: str | Path = "config.json",
    stats_path: str | Path = "data/stats.json",
    output_path: str | Path = "dist/contributions.svg",
) -> Path:
    cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
    stats = json.loads(Path(stats_path).read_text(encoding="utf-8")) if Path(stats_path).exists() else {}
    theme = cfg.get("theme", {})
    bg = theme.get("bg_base", "#0a0c0e")
    border = theme.get("terminal_border", "#30363d")
    text = theme.get("text_primary", "#e6edf3")
    muted = theme.get("text_label", "#8b949e")
    accent = theme.get("accent_green", "#3fb950")
    orange = theme.get("accent_orange", "#e8722a")
    palette = ["#0d2718", "#116b32", "#1f9d4d", "#35c85a", "#63e873"]

    width, height = 1055, 505
    daily = {str(k): int(v) for k, v in (stats.get("daily_contributions") or {}).items()}
    maximum = max(daily.values(), default=1)
    today = date.today()
    # Align to Sunday and show the latest 53 weeks, matching GitHub's calendar shape.
    end = today - timedelta(days=(today.weekday() + 1) % 7)
    start = end - timedelta(days=52 * 7)
    cell = 13.0
    col_step = 17.0
    row_step = 16.0
    origin_x, origin_y = 76.0, 420.0

    cubes: list[str] = []
    for week in range(53):
        for day_idx in range(7):
            current = start + timedelta(days=week * 7 + day_idx)
            count = daily.get(current.isoformat(), 0)
            lvl = _level(count, maximum)
            # Empty cells still form a dim floor, like the reference art.
            floor_col = "#111b1f" if lvl == 0 else palette[min(lvl - 1, 4)]
            x = origin_x + week * col_step + day_idx * 0.8
            y = origin_y - day_idx * row_step - week * 2.5
            if lvl == 0:
                shades = [floor_col, "#142126", "#192a2d"]
            else:
                shades = [floor_col, palette[max(0, lvl - 2)], palette[min(lvl, 4)]]
            cubes.append(_cube(x, y, max(0, lvl - 1), cell, shades))

    contrib_total = int(stats.get("last_12m_contributions", 0))
    username = escape(str(cfg.get("github", {}).get("username", "Bochikoyy")))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{username}'s live GitHub contribution city">
<style>
  .shooting-star {{ opacity:0; transform-origin:0 0; }}
  .contribution-cube {{ transition:filter .2s ease; }}
  @media (prefers-reduced-motion: reduce) {{ .shooting-star {{ display:none; }} }}
</style>
<defs>
  <radialGradient id="glow" cx="75%" cy="12%" r="70%"><stop offset="0" stop-color="{accent}" stop-opacity=".14"/><stop offset="1" stop-color="{bg}" stop-opacity="0"/></radialGradient>
  <filter id="starGlow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="5" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect x="6" y="18" width="1043" height="487" rx="15" fill="{bg}" stroke="{border}" stroke-width="1.2"/>
<rect x="7" y="19" width="1041" height="485" rx="14" fill="url(#glow)"/>
<g font-family="ui-monospace, 'Cascadia Mono', 'Segoe UI Mono', monospace">
  <text x="36" y="65" font-size="18" font-weight="700" fill="{text}">{username}'s contribution city</text>
  <text x="36" y="91" font-size="14" fill="{muted}">{contrib_total:,} contributions in the last year · live from GitHub</text>
  <text x="930" y="65" font-size="13" fill="{accent}">✦ gitshine.com</text>
</g>
<g opacity=".94" filter="url(#starGlow)">{''.join(_shooting_star(i, width, height, accent) for i in range(6))}</g>
<g>{''.join(cubes)}</g>
<g font-family="ui-monospace, 'Cascadia Mono', 'Segoe UI Mono', monospace" font-size="11" fill="{muted}">
  <text x="76" y="462">less</text><rect x="108" y="452" width="11" height="11" fill="#111b1f"/><rect x="126" y="452" width="11" height="11" fill="#116b32"/><rect x="144" y="452" width="11" height="11" fill="#1f9d4d"/><rect x="162" y="452" width="11" height="11" fill="#35c85a"/><rect x="180" y="452" width="11" height="11" fill="#63e873"/><text x="198" y="462">more</text>
</g>
</svg>
'''
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(svg, encoding="utf-8")
    return output


if __name__ == "__main__":
    print(f"Generated contribution art: {build_contribution_svg()}")
