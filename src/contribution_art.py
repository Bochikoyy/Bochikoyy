"""Render a contribution dashboard and its animated isometric city as SVG."""

from __future__ import annotations

import base64
from datetime import date, datetime, timedelta, timezone
from html import escape
from io import BytesIO
import json
import math
import os
from pathlib import Path
import random

from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps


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
    "Kotlin": "#a97bff",
    "Dart": "#00b4ab",
    "GDScript": "#355570",
    "PLpgSQL": "#336791",
    "Dockerfile": "#384d54",
    "C#": "#178600",
    "Go": "#00add8",
    "Rust": "#dea584",
    "Shell": "#89e051",
}


def _local_today(cfg: dict) -> date:
    """Resolve the current calendar date in the configured GitHub timezone (default UTC+8)."""
    tz_hours = int((cfg.get("github") or {}).get("timezone_offset_hours", 8))
    return datetime.now(timezone(timedelta(hours=tz_hours))).date()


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
    label_texts = [
        f"{item.get('name', 'Other')} {int(item.get('size', 0)) / total * 100:.0f}%"
        for item in languages
    ]
    label_widths = [len(label) * 6.4 + 14 for label in label_texts]
    target_centers = [
        x + width * (index + 0.5) / len(languages)
        for index in range(len(languages))
    ]
    centers = _space_label_centers(target_centers, label_widths, x, x + width)
    for index, item in enumerate(languages):
        name = escape(str(item.get("name", "Other")))
        share = int(item.get("size", 0)) / total
        segment_width = width * share
        color = LANGUAGE_COLORS.get(name, "#8b949e")
        segments.append(f'<rect x="{cursor:.1f}" y="{y}" width="{segment_width:.1f}" height="{height}" fill="{color}"/>')
        label_text = f'{name} {share * 100:.0f}%'
        group_width = label_widths[index]
        label_left = centers[index] - group_width / 2
        labels.append(f'<circle cx="{label_left + 4:.1f}" cy="380" r="4.5" fill="{color}"/>')
        labels.append(f'<text x="{label_left + 14:.1f}" y="384" font-size="13" fill="#8b949e">{label_text}</text>')
        cursor += segment_width
    bar = f'<clipPath id="language-bar"><rect x="{x}" y="{y}" width="{width}" height="{height}" rx="5"/></clipPath><g clip-path="url(#language-bar)">{"".join(segments)}</g>'
    return bar, "".join(labels)


def _space_label_centers(targets: list[float], widths: list[float], left: float, right: float) -> list[float]:
    """Place legend groups near target centers without overlap or clipping."""
    if not targets:
        return []
    centers = [min(max(target, left + width / 2), right - width / 2) for target, width in zip(targets, widths)]
    for index in range(1, len(centers)):
        minimum = centers[index - 1] + (widths[index - 1] + widths[index]) / 2 + 5
        centers[index] = max(centers[index], minimum)
    if centers[-1] + widths[-1] / 2 > right:
        centers[-1] = right - widths[-1] / 2
        for index in range(len(centers) - 2, -1, -1):
            maximum = centers[index + 1] - (widths[index] + widths[index + 1]) / 2 - 5
            centers[index] = min(centers[index], maximum)
    if centers[0] - widths[0] / 2 < left:
        centers[0] = left + widths[0] / 2
        for index in range(1, len(centers)):
            minimum = centers[index - 1] + (widths[index - 1] + widths[index]) / 2 + 5
            centers[index] = max(centers[index], minimum)
    return centers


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
    today = _local_today(cfg)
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
  <text x="124" y="76" font-size="21" font-weight="700" fill="{text}">@{pet_name}</text>
  <text x="1063" y="74" text-anchor="end" font-size="40" font-weight="700" fill="{accent}">{total:,}</text>
  <text x="1063" y="99" text-anchor="end" font-size="14" fill="{muted}">{since_label}</text>
</g>
<g>{heatmap}</g>
<g font-family="Arial, Helvetica, sans-serif">
  <text x="55" y="290" font-size="15"><tspan font-weight="600" fill="{text}">{year_total:,}</tspan><tspan dx="8" fill="{muted}">contributions in the last year</tspan></text>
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


def _card_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load a common UI font on Windows and GitHub Actions' Ubuntu runner."""
    candidates = (
        [
            Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
            Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        ]
        if os.name == "nt"
        else [
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"),
        ]
    )
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default(size=size)


def _blend_color(base: str, glow: str, strength: float) -> tuple[int, int, int]:
    base_rgb = ImageColor.getrgb(base)
    glow_rgb = ImageColor.getrgb(glow)
    return tuple(round(a * (1 - strength) + b * strength) for a, b in zip(base_rgb, glow_rgb))


def build_contribution_gif(
    config_path: str | Path = "config.json",
    stats_path: str | Path = "data/stats.json",
    output_path: str | Path = "dist/contributions-balanced-v3.gif",
) -> Path:
    """Render the contribution card as a looping GIF with Kochi wandering across the heatmap."""
    cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
    stats_file = Path(stats_path)
    stats = json.loads(stats_file.read_text(encoding="utf-8")) if stats_file.exists() else {}
    theme = cfg.get("theme", {})
    bg = theme.get("bg_base", "#0a0c0e")
    border = theme.get("terminal_border", "#30363d")
    text_color = theme.get("text_primary", "#e6edf3")
    muted = theme.get("text_label", "#8b949e")
    accent = theme.get("accent_green", "#3fb950")
    username = str(cfg.get("github", {}).get("username", "Bochikoyy"))
    pet_name = str(cfg.get("owl", {}).get("name", "Kochi"))
    total = int(stats.get("all_time_contributions", 0))
    year_total = int(stats.get("last_12m_contributions", 0))
    longest_streak = int(stats.get("longest_streak", 0))
    current_streak = int(stats.get("current_streak", 0))
    stars = int(stats.get("stars_earned", 0))
    created_year = int(stats.get("created_year", 0))
    daily = {str(key): int(value) for key, value in (stats.get("daily_contributions") or {}).items()}
    today = _local_today(cfg)
    end = today - timedelta(days=(today.weekday() + 1) % 7)
    start = end - timedelta(days=52 * 7)
    maximum = max(daily.values(), default=1)

    # Render at 2x so GitHub's image proxy can scale the GIF down sharply.
    width, height = 1672, 628
    scale = width / 1120
    scale_x = lambda value: round(value * scale)
    scale_y = lambda value: round(value * scale)
    cell_size = scale_x(14)
    grid_step = 19.2 * scale
    frame_count = 72
    frames: list[Image.Image] = []
    avatar_path = Path("assets/processed/owl_cutout.png")
    avatar_size = scale_x(54)
    avatar = None
    if avatar_path.exists():
        with Image.open(avatar_path) as source:
            avatar = ImageOps.fit(
                source.convert("RGBA"),
                (avatar_size * 2, avatar_size * 2),
                method=Image.Resampling.NEAREST,
            ).resize((avatar_size, avatar_size), Image.Resampling.NEAREST)
    language_list = stats.get("languages") or []
    if isinstance(language_list, dict):
        language_list = [{"name": name, "size": size} for name, size in language_list.items()]
    language_list = sorted(
        (item for item in language_list if int(item.get("size", 0)) > 0),
        key=lambda item: int(item.get("size", 0)),
        reverse=True,
    )[:3]
    language_total = sum(int(item.get("size", 0)) for item in language_list)
    pet_size = scale_x(27)
    pet_sprite = None
    if avatar_path.exists():
        with Image.open(avatar_path) as source:
            pet_sprite = source.convert("RGBA").resize(
                (pet_size, round(pet_size * source.height / source.width)),
                Image.Resampling.NEAREST,
            )
    rng = random.Random(f"{username}:{pet_name}:{stats.get('updated_at', '')}")
    waypoints = [
        (rng.uniform(x_min, x_max), rng.uniform(0, 6))
        for x_min, x_max in ((0, 13), (0, 13), (13, 26), (13, 26), (26, 39), (26, 39), (39, 52), (39, 52))
    ]
    rng.shuffle(waypoints)

    def curve_value(p0: float, p1: float, p2: float, p3: float, t: float) -> float:
        return 0.5 * (
            2 * p1
            + (-p0 + p2) * t
            + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
            + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t
        )

    curve_points: list[tuple[float, float]] = []
    samples_per_segment = 16
    for segment in range(len(waypoints)):
        p0 = waypoints[(segment - 1) % len(waypoints)]
        p1 = waypoints[segment]
        p2 = waypoints[(segment + 1) % len(waypoints)]
        p3 = waypoints[(segment + 2) % len(waypoints)]
        for sample in range(samples_per_segment):
            t = sample / samples_per_segment
            col = curve_value(p0[0], p1[0], p2[0], p3[0], t)
            row = curve_value(p0[1], p1[1], p2[1], p3[1], t)
            curve_points.append((min(52.0, max(0.0, col)), min(6.0, max(0.0, row))))

    segment_lengths = [
        math.dist(curve_points[i], curve_points[(i + 1) % len(curve_points)])
        for i in range(len(curve_points))
    ]
    path_length = sum(segment_lengths)
    pet_positions: list[tuple[float, float]] = []
    for frame_index in range(frame_count):
        target_distance = path_length * frame_index / frame_count
        traversed = 0.0
        for point_index, length in enumerate(segment_lengths):
            if traversed + length >= target_distance:
                ratio = (target_distance - traversed) / max(length, 1e-6)
                start_point = curve_points[point_index]
                end_point = curve_points[(point_index + 1) % len(curve_points)]
                pet_positions.append((
                    start_point[0] + (end_point[0] - start_point[0]) * ratio,
                    start_point[1] + (end_point[1] - start_point[1]) * ratio,
                ))
                break
            traversed += length

    panel = (scale_x(13.4), scale_y(12), scale_x(1106.6), scale_y(408))
    panel_radius = scale_x(16)
    panel_mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(panel_mask).rounded_rectangle(panel, radius=panel_radius, fill=255)
    outside_mask = ImageOps.invert(panel_mask)

    for frame_index in range(frame_count):
        pet_col, pet_row = pet_positions[frame_index]
        image = Image.new("RGB", (width, height), bg)
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle(panel, radius=panel_radius, fill=bg)

        # Avatar backdrop and transparent pet cutout.
        avatar_box = (scale_x(55), scale_y(40), scale_x(111), scale_y(96))
        draw.ellipse(avatar_box, fill="#233044")
        if avatar is not None:
            mask = Image.new("L", avatar.size, 0)
            ImageDraw.Draw(mask).ellipse((0, 0, avatar_size - 1, avatar_size - 1), fill=255)
            image.paste(avatar, (scale_x(56), scale_y(41)), mask)
        draw.ellipse(avatar_box, outline="#48525d", width=1)

        draw.text((scale_x(124), scale_y(76)), f"@{pet_name}", font=_card_font(scale_x(21), True), fill=text_color, anchor="ls")
        draw.text((scale_x(1063), scale_y(74)), f"{total:,}", font=_card_font(scale_x(40), True), fill=accent, anchor="rs")
        since_text = f"contributions since {created_year}" if created_year else "all-time contributions"
        draw.text((scale_x(1063), scale_y(99)), since_text, font=_card_font(scale_x(14)), fill=muted, anchor="rs")

        for week in range(53):
            for day_index in range(7):
                distance = math.hypot(week + 0.5 - pet_col, day_index + 0.5 - pet_row)
                pulse = max(0.0, 1.0 - distance / 3.2) ** 2
                current = start + timedelta(days=week * 7 + day_index)
                count = daily.get(current.isoformat(), 0)
                level = _level(count, maximum)
                base = GREEN_LEVELS[level]
                strength = pulse * (0.48 if level else 0.25)
                fill = _blend_color(base, "#a2ffb6" if level else "#17452a", strength)
                x = round(scale_x(55) + week * grid_step)
                y = round(scale_y(132) + day_index * grid_step)
                draw.rounded_rectangle((x, y, x + cell_size, y + cell_size), radius=scale_x(3), fill=fill)

        if pet_sprite is not None:
            pet_center_x = round(scale_x(55) + pet_col * grid_step) + cell_size // 2
            pet_center_y = round(scale_y(132) + pet_row * grid_step) + cell_size // 2
            image.paste(
                pet_sprite,
                (pet_center_x - pet_sprite.width // 2, pet_center_y - pet_sprite.height // 2),
                pet_sprite.getchannel("A"),
            )

        year_num_text = f"{year_total:,}"
        year_num_font = _card_font(scale_x(15), True)
        draw.text((scale_x(55), scale_y(290)), year_num_text, font=year_num_font, fill=text_color, anchor="ls")
        year_num_w = draw.textbbox((0, 0), year_num_text, font=year_num_font)[2]
        draw.text((scale_x(55) + year_num_w + scale_x(8), scale_y(290)), "contributions in the last year", font=_card_font(scale_x(15)), fill=muted, anchor="ls")
        line_y = scale_y(311)
        draw.line((scale_x(43.4), line_y, scale_x(1076.6), line_y), fill=border, width=1)

        for x, number, label in (
            (55, longest_streak, "Longest streak"),
            (244, current_streak, "Current streak"),
            (432, stars, "Stars earned"),
        ):
            draw.text((scale_x(x), scale_y(354)), str(number), font=_card_font(scale_x(25), True), fill=text_color, anchor="ls")
            draw.text((scale_x(x), scale_y(379)), label, font=_card_font(scale_x(14)), fill=muted, anchor="ls")

        if language_total:
            bar_x, bar_y = scale_x(620), scale_y(337)
            bar_width, bar_height = scale_x(425), max(5, scale_y(10))
            bar_clip = Image.new("L", (bar_width, bar_height), 0)
            ImageDraw.Draw(bar_clip).rounded_rectangle((0, 0, bar_width - 1, bar_height - 1), radius=bar_height // 2, fill=255)
            bar = Image.new("RGB", (bar_width, bar_height), "#0d1117")
            bar_draw = ImageDraw.Draw(bar)
            cursor = 0.0
            # GitHub displays this GIF at roughly half its render width, so use
            # a larger legend font to match the static SVG's perceived size.
            legend_font = _card_font(scale_x(16))
            label_texts = [
                f"{item.get('name', 'Other')} {int(item.get('size', 0)) / language_total * 100:.0f}%"
                for item in language_list
            ]
            label_widths = [draw.textbbox((0, 0), label, font=legend_font)[2] + scale_x(16) for label in label_texts]
            target_centers = [
                bar_x + round(bar_width * (index + 0.5) / len(language_list))
                for index in range(len(language_list))
            ]
            label_centers = _space_label_centers(target_centers, label_widths, bar_x, bar_x + bar_width)
            for index, item in enumerate(language_list):
                language = str(item.get("name", "Other"))
                share = int(item.get("size", 0)) / language_total
                segment_end = round(bar_width * (cursor + share))
                color = LANGUAGE_COLORS.get(language, "#8b949e")
                bar_draw.rectangle((round(bar_width * cursor), 0, segment_end, bar_height), fill=color)
                group_left = round(label_centers[index] - label_widths[index] / 2)
                legend_y = scale_y(380)
                text_bounds = draw.textbbox((0, 0), label_texts[index], font=legend_font, anchor="ls")
                dot_y = legend_y + round((text_bounds[1] + text_bounds[3]) / 2)
                draw.ellipse((group_left, dot_y - scale_x(4.5), group_left + scale_x(9), dot_y + scale_x(4.5)), fill=color)
                draw.text((group_left + scale_x(16), legend_y), f"{language} {share * 100:.0f}%", font=legend_font, fill=muted, anchor="ls")
                cursor += share
            image.paste(bar, (bar_x, bar_y), bar_clip)
        else:
            draw.text((scale_x(620), scale_y(346)), "Language stats update on the next refresh", font=_card_font(scale_x(13)), fill=muted, anchor="ls")

        # Draw the frame last so the card contents never soften or cover its outline.
        draw.rounded_rectangle(panel, radius=panel_radius, outline=border, width=1)
        frames.append(image)

    # Use one shared 255-color palette and reserve index 255 for transparent pixels
    # outside the rounded card outline so no background leaks past the border.
    palette_sheet = Image.new("RGB", (width, height * frame_count))
    for index, frame in enumerate(frames):
        palette_sheet.paste(frame, (0, index * height))
    palette = palette_sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    frames_p: list[Image.Image] = []
    for frame in frames:
        quantized = frame.quantize(palette=palette, dither=Image.Dither.NONE)
        quantized.paste(255, mask=outside_mask)
        frames_p.append(quantized)

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frames_p[0].save(
        output,
        format="GIF",
        save_all=True,
        append_images=frames_p[1:],
        duration=180,
        loop=0,
        optimize=True,
        transparency=255,
        disposal=2,
    )
    return output


if __name__ == "__main__":
    print(f"Generated contribution art: {build_contribution_svg()}")
    print(f"Generated animated contribution card: {build_contribution_gif()}")
