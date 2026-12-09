"""Render a contribution dashboard and its animated isometric city as SVG."""

from __future__ import annotations

import base64
from datetime import date, timedelta
from html import escape
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageOps


GREEN_LEVELS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
LANGUAGE_COLORS = {
    "Python": "#3572a5",
    "Jupyter Notebook": "#da5b0b",
    "HTML": "#e34c26",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "CSS": "#563d7c",
    "C++": "#f34b7d",
    "C": "#555555",
    "Java": "#b07219",
    "C#": "#178600",
    "Go": "#00add8",
    "Rust": "#dea584",
    "Shell": "#89e051",
}


def _level(count: int, maximum: int) -> int:
    if count <= 0:
        return 0
    if maximum <= 0:
        return 1
    return min(4, max(1, int(count / maximum * 4) + 1))


def _avatar_data_uri(path: Path, size: int = 56) -> str:
    """Crop the supplied profile image to a small embedded square avatar."""
    if not path.exists():
        return ""
    with Image.open(path) as source:
        avatar = ImageOps.fit(
            source.convert("RGBA"),
            (size * 2, size * 2),
            method=Image.Resampling.NEAREST,
            centering=(0.5, 0.5),
        )
        buffer = BytesIO()
        avatar.save(buffer, format="PNG", optimize=True)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def _heatmap(daily: dict[str, int], today: date, origin_x: float, origin_y: float) -> str:
    """Render 53 weeks of rounded contribution cells with per-day tooltips."""
    end = today - timedelta(days=(today.weekday() + 1) % 7)
    start = end - timedelta(days=52 * 7)
    maximum = max(daily.values(), default=1)
    cells: list[str] = []
    cell_size = 14.0
    step = 19.2

    for week in range(53):
        for day_idx in range(7):
            current = start + timedelta(days=week * 7 + day_idx)
            count = daily.get(current.isoformat(), 0)
            level = _level(count, maximum)
            x = origin_x + week * step
            y = origin_y + day_idx * step
            label = f"{count} contributions on {current.isoformat()}"
            cells.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell_size}" height="{cell_size}" '
                f'rx="3" fill="{GREEN_LEVELS[level]}"><title>{escape(label)}</title></rect>'
            )
    return "".join(cells)


def _language_summary(stats: dict) -> tuple[str, str]:
    """Build a proportional language bar and its text legend."""
    languages = stats.get("languages") or []
    if isinstance(languages, dict):
        languages = [{"name": name, "size": size} for name, size in languages.items()]
    languages = sorted(
        (item for item in languages if int(item.get("size", 0)) > 0),
        key=lambda item: int(item.get("size", 0)),
        reverse=True,
    )[:3]
    total = sum(int(item.get("size", 0)) for item in languages)
    if not total:
        return (
            '<text x="620" y="346" font-size="13" fill="#8b949e">Language stats update on the next refresh</text>',
            "",
        )

    x, y, width, height = 620.0, 337.0, 425.0, 10.0
    segments: list[str] = []
    labels: list[str] = []
    cursor = x
    for item in languages:
        name = escape(str(item.get("name", "Other")))
        share = int(item.get("size", 0)) / total
        segment_width = width * share
        color = LANGUAGE_COLORS.get(name, "#8b949e")
        segments.append(f'<rect x="{cursor:.1f}" y="{y}" width="{segment_width:.1f}" height="{height}" fill="{color}"/>')
        labels.append(f'<circle cx="{cursor + 4:.1f}" cy="380" r="4.5" fill="{color}"/>')
        labels.append(f'<text x="{cursor + 14:.1f}" y="384" font-size="13" fill="#8b949e">{name} {share * 100:.0f}%</text>')
        cursor += segment_width
    bar = f'<clipPath id="language-bar"><rect x="{x}" y="{y}" width="{width}" height="{height}" rx="5"/></clipPath><g clip-path="url(#language-bar)">{"".join(segments)}</g>'
    return bar, "".join(labels)


def build_contribution_svg(
    config_path: str | Path = "config.json",
    stats_path: str | Path = "data/stats.json",
    output_path: str | Path = "dist/contributions.svg",
) -> Path:
    cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
    stats_file = Path(stats_path)
    stats = json.loads(stats_file.read_text(encoding="utf-8")) if stats_file.exists() else {}
    theme = cfg.get("theme", {})
    bg = theme.get("bg_base", "#0d1117")
    border = theme.get("terminal_border", "#30363d")
    text = theme.get("text_primary", "#e6edf3")
    muted = theme.get("text_label", "#8b949e")
    accent = theme.get("accent_green", "#3fb950")
    username_raw = str(cfg.get("github", {}).get("username", "Bochikoyy"))
    username = escape(username_raw)
    pet_name = escape(str(cfg.get("owl", {}).get("name", "Kochi")))
    total = int(stats.get("all_time_contributions", 0))
    year_total = int(stats.get("last_12m_contributions", 0))
    longest_streak = int(stats.get("longest_streak", 0))
    current_streak = int(stats.get("current_streak", 0))
    stars = int(stats.get("stars_earned", 0))
    created_year = int(stats.get("created_year", 0))
    daily = {str(key): int(value) for key, value in (stats.get("daily_contributions") or {}).items()}
    today = date.today()
    width, height = 1120, 420
    display_width = 836
    display_height = height * display_width / width
    avatar = _avatar_data_uri(Path("assets/processed/owl_cutout.png"))

    heatmap = _heatmap(daily, today, 55, 132)
    language_bar, language_labels = _language_summary(stats)

    since_label = f"contributions since {created_year}" if created_year else "all-time contributions"
    avatar_markup = (
        f'<image href="{avatar}" x="56" y="41" width="54" height="54" preserveAspectRatio="xMidYMid slice" clip-path="url(#avatar-clip)"/>'
        if avatar
        else f'<text x="83" y="78" text-anchor="middle" font-size="24" font-weight="700" fill="{text}">{escape(pet_name[:1])}</text>'
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{display_width}" height="{display_height:.1f}" role="img" aria-label="{username} GitHub contribution dashboard">
<defs>
  <clipPath id="avatar-clip"><circle cx="83" cy="68" r="27"/></clipPath>
</defs>
<rect x="13.4" y="12" width="1093.2" height="396" rx="16" fill="{bg}"/>
<circle cx="83" cy="68" r="28" fill="#233044" stroke="#48525d" stroke-width="1.2"/>
{avatar_markup}
<g font-family="Arial, Helvetica, sans-serif">
  <text x="124" y="66" font-size="21" font-weight="700" fill="{text}">@{pet_name}</text>
  <text x="124" y="90" font-size="15" fill="{muted}">@{username}</text>
  <text x="1063" y="74" text-anchor="end" font-size="40" font-weight="700" fill="{accent}">{total:,}</text>
  <text x="1063" y="99" text-anchor="end" font-size="14" fill="{muted}">{since_label}</text>
</g>
<g>{heatmap}</g>
<g font-family="Arial, Helvetica, sans-serif">
  <text x="55" y="290" font-size="15" font-weight="600" fill="{text}">{year_total:,}</text>
  <text x="95" y="290" font-size="15" fill="{muted}">contributions in the last year</text>
</g>
<line x1="43.4" y1="311" x2="1076.6" y2="311" stroke="{border}" stroke-width="1"/>
<g font-family="Arial, Helvetica, sans-serif">
  <text x="55" y="354" font-size="25" font-weight="700" fill="{text}">{longest_streak}</text>
  <text x="55" y="379" font-size="14" fill="{muted}">Longest streak</text>
  <text x="244" y="354" font-size="25" font-weight="700" fill="{text}">{current_streak}</text>
  <text x="244" y="379" font-size="14" fill="{muted}">Current streak</text>
  <text x="432" y="354" font-size="25" font-weight="700" fill="{text}">{stars}</text>
  <text x="432" y="379" font-size="14" fill="{muted}">Stars earned</text>
</g>
{language_bar}
<g font-family="Arial, Helvetica, sans-serif">{language_labels}</g>
<rect x="13.4" y="12" width="1093.2" height="396" rx="16" fill="none" stroke="{border}" stroke-width="1.2" pointer-events="none"/>
</svg>
'''
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(svg, encoding="utf-8")
    return output


if __name__ == "__main__":
    print(f"Generated contribution art: {build_contribution_svg()}")
