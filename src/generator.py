"""Main SVG profile card assembler for Bochikoyy's GitHub README."""

from __future__ import annotations
import json
from pathlib import Path

from src.ascii_art import ascii_to_svg_group, generate_ascii_portrait
from src.neofetch import build_neofetch_panel
from src.owl import extract_owl_cutout, graft_owl_onto_portrait, owl_to_ascii_grid
from src.theme import (
    build_svg_defs_and_styles,
    build_unified_window,
)


def _apply_live_stats(profile: dict, stats_path: Path = Path("data/stats.json")) -> None:
    """Inject live GitHub contributions, streak, and profile views from data/stats.json when present."""
    if not stats_path.exists():
        return
    try:
        stats = json.loads(stats_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return

    disp = stats.get("display") or {}
    if not disp:
        return

    for sec in profile.get("sections", []):
        if str(sec.get("title", "")).strip().lower() == "github.stats":
            updated_rows: list[list[str]] = []
            for key, val in sec.get("rows", []):
                kl = key.strip().lower()
                if kl in ("contribs", "contributions") and disp.get("contribs"):
                    updated_rows.append([key, disp["contribs"]])
                elif kl == "streak" and disp.get("streak"):
                    updated_rows.append([key, disp["streak"]])
                elif kl == "rhythm" and disp.get("rhythm"):
                    updated_rows.append([key, disp["rhythm"]])
                elif kl in ("views", "profile views"):
                    if disp.get("views"):
                        updated_rows.append(["Views", disp["views"]])
                    elif disp.get("repos_fallback"):
                        updated_rows.append(["Repos", disp["repos_fallback"]])
                    else:
                        updated_rows.append([key, val])
                else:
                    updated_rows.append([key, val])
            sec["rows"] = updated_rows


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
    _apply_live_stats(profile)

    width = int(canvas.get("width", 836))
    height = int(canvas.get("height", 440))
    pad = float(canvas.get("padding", 10))

    portrait_cutout = Path("assets/processed/portrait_cutout.png")
    if not portrait_cutout.exists():
        from src.cutout import remove_studio_background
        remove_studio_background("assets/raw/portrait.jpg", portrait_cutout)

    owl_cutout = Path("assets/processed/owl_cutout.png")
    owl_sprite = extract_owl_cutout("assets/raw/owl_pet.png", owl_cutout)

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
