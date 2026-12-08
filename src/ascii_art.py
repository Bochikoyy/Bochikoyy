"""Colored ASCII art generator tailored for dark aurora terminal cards."""

from __future__ import annotations
from dataclasses import dataclass
from html import escape
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance


CHAR_RAMP = " .:-=+*#%@"


@dataclass
class AsciiCell:
    char: str
    color: str  # hex #RRGGBB
    is_fg: bool


@dataclass
class AsciiArtResult:
    grid: list[list[AsciiCell]]
    cols: int
    rows: int
    right_shoulder_anchor: tuple[float, float]  # (col_idx, row_idx) in character grid coordinates


def _sobel_magnitude(arr: np.ndarray) -> np.ndarray:
    """Fast pure-NumPy Sobel edge magnitude normalized to ~[0, 1]."""
    p = np.pad(arr.astype(np.float32), 1, mode="edge")
    gx = (
        -p[:-2, :-2] + p[:-2, 2:]
        - 2.0 * p[1:-1, :-2] + 2.0 * p[1:-1, 2:]
        - p[2:, :-2] + p[2:, 2:]
    )
    gy = (
        -p[:-2, :-2] - 2.0 * p[:-2, 1:-1] - p[:-2, 2:]
        + p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]
    )
    return np.hypot(gx, gy) / 4.0


def generate_ascii_portrait(
    cutout_path: str | Path,
    cols: int = 88,
    char_aspect: float = 0.54,
    ramp: str = CHAR_RAMP,
) -> AsciiArtResult:
    """Convert an RGBA portrait cutout into a colored ASCII character grid and locate shoulder perch."""
    img = Image.open(cutout_path).convert("RGBA")

    # Crop tight around non-transparent foreground; trim outer sleeves slightly so face gets rich detail
    arr_full = np.asarray(img)
    fg_ys, fg_xs = np.where(arr_full[:, :, 3] > 90)
    y_min, y_max = int(fg_ys.min()), int(fg_ys.max())
    x_min, x_max = int(fg_xs.min()), int(fg_xs.max())

    full_w = x_max - x_min
    full_h = y_max - y_min
    # Asymmetric tighter sleeve crop: trims wide empty outer sleeves so head/face scales ~30% larger
    # while leaving comfortable shoulder width on the right side for the larger ASCII owl
    inset_left = int(full_w * 0.125)
    inset_right = int(full_w * 0.085)
    pad_top = int(full_h * 0.015)
    crop_box = (
        max(0, x_min + inset_left),
        max(0, y_min - pad_top),
        min(img.width, x_max - inset_right),
        min(img.height, y_max - int(full_h * 0.01)),
    )
    img = img.crop(crop_box)

    rgb_pil = img.convert("RGB")
    rgb_pil = ImageEnhance.Contrast(rgb_pil).enhance(1.18)
    rgb_pil = ImageEnhance.Sharpness(rgb_pil).enhance(1.7)
    alpha_pil = img.getchannel("A")

    aspect = img.height / img.width
    rows = max(28, int(round(cols * aspect * char_aspect)))

    rgb_small = np.asarray(rgb_pil.resize((cols, rows), Image.Resampling.LANCZOS), dtype=np.float32)
    alpha_small = np.asarray(alpha_pil.resize((cols, rows), Image.Resampling.LANCZOS), dtype=np.float32)

    r = rgb_small[:, :, 0]
    g = rgb_small[:, :, 1]
    b = rgb_small[:, :, 2]
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

    fg_mask = alpha_small > 115.0
    silhouette_edge = _sobel_magnitude(fg_mask.astype(np.float32))
    lum_edge = _sobel_magnitude(lum)

    n_chars = len(ramp)
    grid: list[list[AsciiCell]] = []

    for row_i in range(rows):
        row_cells: list[AsciiCell] = []
        y_norm = row_i / max(1, rows - 1)
        for col_i in range(cols):
            if not fg_mask[row_i, col_i]:
                row_cells.append(AsciiCell(char=" ", color="#000000", is_fg=False))
                continue

            pr, pg, pb = float(r[row_i, col_i]), float(g[row_i, col_i]), float(b[row_i, col_i])
            l_val = float(lum[row_i, col_i])
            edge_val = float(lum_edge[row_i, col_i])
            sil_val = float(silhouette_edge[row_i, col_i])
            chroma = max(pr, pg, pb) - min(pr, pg, pb)

            is_white_shirt = l_val > 0.62 and chroma < 46.0 and y_norm > 0.56
            is_smile_teeth = l_val > 0.56 and chroma < 54.0 and (0.42 < y_norm < 0.56) and (0.38 < (col_i / cols) < 0.62)
            is_skin = (pr - pb) > 18.0 and l_val > 0.18 and y_norm < 0.80

            if is_white_shirt:
                density = float(np.clip(0.72 + 0.28 * l_val, 0.0, 1.0))
                cr, cg, cb = 232, 234, 236
            elif is_smile_teeth:
                density = float(np.clip(0.70 + 0.28 * l_val, 0.0, 1.0))
                cr, cg, cb = 240, 230, 222
            elif is_skin:
                # Subtle horizontal fill-light on the studio-shaded right cheek so both sides sculpt evenly
                x_norm = col_i / max(1, cols - 1)
                fill_light = 0.08 * max(0.0, (x_norm - 0.46) / 0.25)
                l_lifted = min(1.0, (l_val + fill_light) ** 0.78)
                density = float(np.clip((l_lifted - 0.20) / 0.56 - edge_val * 0.22, 0.20, 1.0))
                boost = 1.12 + fill_light * 0.6
                cr = int(np.clip(pr * boost + 10, 96, 245))
                cg = int(np.clip(pg * boost + 5, 68, 204))
                cb = int(np.clip(pb * boost + 4, 56, 176))
            else:
                in_face_interior = (0.21 < y_norm < 0.60) and (0.28 < (col_i / cols) < 0.72) and sil_val < 0.15
                if in_face_interior and l_val < 0.30:
                    # Eyes, pupils, eyebrows, mustache, mouth outline
                    density = float(np.clip(0.10 + l_val * 0.75, 0.10, 0.34))
                    cr, cg, cb = 92, 74, 66
                else:
                    # Hair, suit jacket, tie knot & lapels — clean neutral charcoal/silver shading
                    suit_fold = float(np.clip((l_val - 0.03) * 3.0, 0.0, 0.48))
                    rim = float(np.clip(sil_val * 0.82 + edge_val * 1.50, 0.0, 0.65))
                    density = float(np.clip(0.30 + suit_fold + rim * 0.56, 0.28, 0.92))
                    base_v = 84 + int(suit_fold * 132) + int(rim * 80)
                    cr = int(np.clip(base_v * 0.94, 66, 206))
                    cg = int(np.clip(base_v * 0.95, 68, 208))
                    cb = int(np.clip(base_v * 0.95, 68, 210))

            # Quantize color slightly (step of 4) so adjacent similar cells group into fewer SVG <tspan> tags
            cr = (cr // 4) * 4
            cg = (cg // 4) * 4
            cb = (cb // 4) * 4

            idx = int(round(density * (n_chars - 1)))
            idx = max(1, min(n_chars - 1, idx))
            ch = ramp[idx]
            hex_col = f"#{cr:02x}{cg:02x}{cb:02x}"
            row_cells.append(AsciiCell(char=ch, color=hex_col, is_fg=True))
        grid.append(row_cells)

    # Locate right-side mid-shoulder perch (Option B: right side of image, ~78% across cropped width)
    target_col = int(round(cols * 0.78))
    shoulder_row = int(round(rows * 0.79))
    for r_i in range(int(rows * 0.55), rows):
        if grid[r_i][target_col].is_fg:
            shoulder_row = r_i
            break

    return AsciiArtResult(
        grid=grid,
        cols=cols,
        rows=rows,
        right_shoulder_anchor=(float(target_col), float(shoulder_row)),
    )


def ascii_to_svg_group(
    art: AsciiArtResult,
    origin_x: float,
    origin_y: float,
    font_size: float = 7.0,
    line_height: float = 7.2,
    cell_width: float | None = None,
) -> str:
    """Render an AsciiArtResult as run-length grouped SVG <text>/<tspan> elements locked to Courier 0.60em grid."""
    if cell_width is None:
        cell_width = font_size * 0.60

    lines: list[str] = [
        f'<g class="ascii-portrait" font-family="\'Courier New\', Courier, monospace" '
        f'font-size="{font_size:.2f}" font-weight="bold">'
    ]

    for r_i, row in enumerate(art.grid):
        y = origin_y + (r_i + 1) * line_height
        tspans: list[str] = []
        c_i = 0
        while c_i < art.cols:
            if not row[c_i].is_fg:
                c_i += 1
                continue
            start_col = c_i
            cur_color = row[c_i].color
            chars: list[str] = []
            while c_i < art.cols and row[c_i].is_fg and row[c_i].color == cur_color:
                chars.append(row[c_i].char)
                c_i += 1
            x = origin_x + start_col * cell_width
            span_w = len(chars) * cell_width
            tspans.append(
                f'<tspan x="{x:.2f}" textLength="{span_w:.2f}" fill="{cur_color}">{escape("".join(chars))}</tspan>'
            )
        if tspans:
            lines.append(f'  <text y="{y:.2f}">{"".join(tspans)}</text>')

    lines.append("</g>")
    return "\n".join(lines)
