"""Main SVG profile card assembler for Bochikoyy's GitHub README."""

from __future__ import annotations
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

from src.ascii_art import ascii_to_svg_group, generate_ascii_portrait
from src.neofetch import build_neofetch_panel
from src.owl import graft_owl_onto_portrait, load_or_extract_owl, owl_to_ascii_grid
from src.theme import (
    build_svg_defs_and_styles,
    build_unified_window,
)


def _apply_live_profile_stats(
    profile: dict,
    cfg: dict | None = None,
    stats_path: Path = Path("data/stats.json"),
) -> None:
    """Update dynamic profile rows (Repos, Experience, Contribs, Streak, Rhythm, Views) from live stats & time."""
    tz_hours = int(((cfg or {}).get("github") or {}).get("timezone_offset_hours", 8))
    now_local = datetime.now(timezone(timedelta(hours=tz_hours)))

    live_map: dict[str, str] = {}
    start_year = profile.get("experience_start_year")
    if isinstance(start_year, int) and 1970 < start_year <= now_local.year:
        years = max(1, now_local.year - start_year)
        unit = "year" if years == 1 else "years"
        live_map["experience"] = f"{years} {unit} in software development"

    stats: dict = {}
    if stats_path.exists():
        try:
            stats = json.loads(stats_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            stats = {}

    disp = stats.get("display") or {}
    if disp.get("repos_fallback"):
        live_map["repos"] = str(disp["repos_fallback"])
    if disp.get("contribs"):
        live_map["contribs"] = str(disp["contribs"])
        live_map["contributions"] = str(disp["contribs"])
    if disp.get("streak"):
        live_map["streak"] = str(disp["streak"])
    if disp.get("rhythm"):
        live_map["rhythm"] = str(disp["rhythm"])
    if disp.get("views"):
        live_map["views"] = str(disp["views"])

    if str(profile.get("status_badge", "")).strip().lower() == "auto":
        rhythm_raw = str(disp.get("rhythm") or stats.get("rhythm") or "").split("·")[0].strip().lower()
        profile["status_badge"] = f"active · {rhythm_raw}" if rhythm_raw else "active"

    if not live_map:
        return

    for section in profile.get("sections", []):
        section["rows"] = [
            [key, live_map.get(str(key).strip().lower(), value)]
            for key, value in section.get("rows", [])
        ]


def _apply_live_repo_count(profile: dict, stats_path: Path = Path("data/stats.json")) -> None:
    """Backward-compatible alias for _apply_live_profile_stats."""
    _apply_live_profile_stats(profile, stats_path=stats_path)


def build_profile_svg(
    config_path: str | Path = "config.json",
    output_svg_path: str | Path = "dist/profile.svg",
) -> Path:
    """Generate the unified single-window dark terminal SVG card with ASCII portrait, ASCII owl, and fastfetch tree."""
    config_path = Path(config_path)
    output_svg_path = Path(output_svg_path)
    output_svg_path.parent.mkdir(parents=True, exist_ok=True)

    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    canvas = cfg["canvas"]
    theme = cfg["theme"]
    ascii_cfg = cfg["ascii"]
    owl_cfg = cfg["owl"]
    profile = cfg["profile"]
    _apply_live_profile_stats(profile, cfg=cfg)

    width = int(canvas.get("width", 836))
    height = int(canvas.get("height", 440))
    pad = float(canvas.get("padding", 10))

    portrait_cutout = Path("assets/processed/portrait_cutout.png")
    if not portrait_cutout.exists():
        from src.cutout import remove_studio_background
        remove_studio_background("assets/raw/portrait.jpg", portrait_cutout)

    owl_sprite = load_or_extract_owl("assets/raw/owl_pet.png", "assets/processed/owl_cutout.png")

    ramp = str(ascii_cfg.get("ramp", " .:-=+*#%@"))
    art = generate_ascii_portrait(
        portrait_cutout,
        cols=int(ascii_cfg.get("columns", 80)),
        char_aspect=float(ascii_cfg.get("char_aspect", 0.50)),
        ramp=ramp,
    )

    owl_grid = owl_to_ascii_grid(
        owl_sprite,
        owl_cols=int(owl_cfg.get("cols", 21)),
        owl_rows=int(owl_cfg.get("rows", 13)),
        ramp=ramp,
    )
    graft_owl_onto_portrait(
        art,
        owl_grid,
        offset_cols=int(owl_cfg.get("offset_cols", 4)),
        offset_rows=int(owl_cfg.get("offset_rows", 1)),
    )

    # Single unified window geometry
    win_x = pad
    win_y = 8.0
    win_w = width - 2 * pad
    win_h = height - 16.0
    titlebar_h = 38.0

    font_size = float(ascii_cfg.get("font_size", 7.90))
    line_height = float(ascii_cfg.get("line_height", 8.30))
    cell_w = font_size * 0.60

    # Ground enlarged ASCII portrait flush along the bottom inside edge of the unified window
    ascii_x = win_x + 18.0
    ascii_total_h = art.rows * line_height
    ascii_y = win_y + win_h - ascii_total_h - 4.5

    ascii_svg = ascii_to_svg_group(
        art,
        origin_x=ascii_x,
        origin_y=ascii_y,
        font_size=font_size,
        line_height=line_height,
        cell_width=cell_w,
    )

    # Right fastfetch panel centered vertically within the window body
    panel_x = win_x + 414.0
    panel_y = win_y + titlebar_h + 36.0
    panel_w = win_w - 414.0 - 24.0
    neofetch_svg = build_neofetch_panel(panel_x, panel_y, panel_w, profile, theme)

    motto_str = str(profile.get("prompt_command", "I build. I learn. I keep improving."))
    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{profile.get("header", "Bochikoyy")} GitHub Profile">',
        build_svg_defs_and_styles(theme, motto=motto_str),
        build_unified_window(win_x, win_y, win_w, win_h, titlebar_h, profile, theme),
        ascii_svg,
        neofetch_svg,
        "</svg>",
        "",
    ]

    output_svg_path.write_text("\n".join(svg_parts), encoding="utf-8")
    return output_svg_path


if __name__ == "__main__":
    out_file = build_profile_svg()
    print(f"Generated profile SVG: {out_file}")
