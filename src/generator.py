"""Main SVG profile card assembler for Bochikoyy's GitHub README."""

from __future__ import annotations
import json
from pathlib import Path

from src.ascii_art import ascii_to_svg_group, generate_ascii_portrait
from src.neofetch import build_neofetch_panel, build_prompt_bar_content
from src.owl import extract_owl_cutout, graft_owl_onto_portrait, owl_to_ascii_grid
from src.theme import (
    build_aurora_background,
    build_svg_defs_and_styles,
    build_terminal_box,
)


def build_profile_svg(
    config_path: str | Path = "config.json",
    output_svg_path: str | Path = "dist/profile.svg",
) -> Path:
    """Generate the complete neofetch-style aurora-green SVG card with unified ASCII portrait + ASCII shoulder owl."""
    config_path = Path(config_path)
    output_svg_path = Path(output_svg_path)
    output_svg_path.parent.mkdir(parents=True, exist_ok=True)

    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    canvas = cfg["canvas"]
    theme = cfg["theme"]
    ascii_cfg = cfg["ascii"]
    owl_cfg = cfg["owl"]
    profile = cfg["profile"]

    width = int(canvas.get("width", 960))
    height = int(canvas.get("height", 476))
    pad = float(canvas.get("padding", 32))

    portrait_cutout = Path("assets/processed/portrait_cutout.png")
    if not portrait_cutout.exists():
        from src.cutout import remove_studio_background
        remove_studio_background("assets/raw/portrait.jpg", portrait_cutout)

    owl_cutout = Path("assets/processed/owl_cutout.png")
    owl_sprite = extract_owl_cutout("assets/raw/owl_pet.png", owl_cutout)

    ramp = str(ascii_cfg.get("ramp", " .:-=+*#%@"))
    art = generate_ascii_portrait(
        portrait_cutout,
        cols=int(ascii_cfg.get("columns", 88)),
        char_aspect=float(ascii_cfg.get("char_aspect", 0.54)),
        ramp=ramp,
    )

    # Convert pixel owl into matching colored ASCII cells and graft directly onto the shoulder grid
    owl_grid = owl_to_ascii_grid(
        owl_sprite,
        owl_cols=int(owl_cfg.get("cols", 17)),
        owl_rows=int(owl_cfg.get("rows", 11)),
        ramp=ramp,
    )
    graft_owl_onto_portrait(
        art,
        owl_grid,
        offset_cols=int(owl_cfg.get("offset_cols", 0)),
        offset_rows=int(owl_cfg.get("offset_rows", 1)),
    )

    # Box layout geometry
    box_x = pad
    box_w = width - 2 * pad
    prompt_y = 26.0
    prompt_h = 56.0

    main_y = prompt_y + prompt_h + 18.0
    main_h = height - main_y - 26.0

    # Left panel: Unified ASCII portrait + ASCII shoulder owl grounded near the bottom floor of the main box
    font_size = float(ascii_cfg.get("font_size", 6.35))
    line_height = float(ascii_cfg.get("line_height", 6.55))
    cell_w = font_size * 0.60

    ascii_x = box_x + 34.0
    ascii_total_h = art.rows * line_height
    ascii_y = main_y + main_h - ascii_total_h - 16.0

    ascii_svg = ascii_to_svg_group(
        art,
        origin_x=ascii_x,
        origin_y=ascii_y,
        font_size=font_size,
        line_height=line_height,
        cell_width=cell_w,
    )

    # Right panel: Neofetch bio & stats
    panel_x = box_x + 416.0
    panel_y = main_y + 42.0
    neofetch_svg = build_neofetch_panel(panel_x, panel_y, profile, theme)

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{profile.get("header", "Bochikoyy")} GitHub Profile">',
        build_svg_defs_and_styles(theme, animate_owl=False),
        build_aurora_background(width, height),
        "  <!-- Top Terminal Command Bar -->",
        build_terminal_box(box_x, prompt_y, box_w, prompt_h, theme),
        build_prompt_bar_content(box_x, prompt_y, prompt_h, profile, theme),
        "  <!-- Main Split Neofetch Terminal Card -->",
        build_terminal_box(box_x, main_y, box_w, main_h, theme),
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
