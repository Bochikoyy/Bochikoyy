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
    cols: int = 58,
    char_aspect: float = 0.52,
    ramp: str = CHAR_RAMP,
) -> AsciiArtResult:
    """Convert an RGBA portrait cutout into a colored ASCII character grid and locate shoulder perch."""
    img = Image.open(cutout_path).convert("RGBA")

    # Crop tight around non-transparent foreground with top headroom for hair/owl
    arr_full = np.asarray(img)
    fg_ys, fg_xs = np.where(arr_full[:, :, 3] > 90)
    y_min, y_max = int(fg_ys.min()), int(fg_ys.max())
    x_min, x_max = int(fg_xs.min()), int(fg_xs.max())

    pad_top = max(0, int((y_max - y_min) * 0.04))
    pad_side = int((x_max - x_min) * 0.03)
    crop_box = (
        max(0, x_min - pad_side),
        max(0, y_min - pad_top),
        min(img.width, x_max + pad_side),
        min(img.height, y_max + 1),
    )
    img = img.crop(crop_box)

    # Enhance local contrast & sharpness before downsampling so eyes/collar/lapels read crisply
    rgb_pil = img.convert("RGB")
    rgb_pil = ImageEnhance.Contrast(rgb_pil).enhance(1.20)
    rgb_pil = ImageEnhance.Sharpness(rgb_pil).enhance(1.6)
    alpha_pil = img.getchannel("A")

    aspect = img.height / img.width
    rows = max(20, int(round(cols * aspect * char_aspect)))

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

            is_skin = (pr - pb) > 22.0 and l_val > 0.18 and y_norm < 0.78
            is_white_shirt = l_val > 0.65 and (max(pr, pg, pb) - min(pr, pg, pb)) < 42.0 and y_norm > 0.54

            if is_white_shirt:
                density = float(np.clip(0.68 + 0.32 * l_val, 0.0, 1.0))
                cr, cg, cb = 228, 238, 231
            elif is_skin:
                density = float(np.clip((l_val - 0.14) / 0.68, 0.10, 1.0))
                boost = 1.12
                cr = int(np.clip(pr * boost + 10, 82, 246))
                cg = int(np.clip(pg * boost + 5, 60, 206))
                cb = int(np.clip(pb * boost + 4, 48, 178))
            else:
                in_face_interior = (0.24 < y_norm < 0.62) and (0.30 < (col_i / cols) < 0.70) and sil_val < 0.15
                if in_face_interior and l_val < 0.27:
                    # Facial features (eyes, eyebrows, mustache, mouth corners)
                    density = float(np.clip(0.14 + l_val * 0.95, 0.12, 0.45))
                    cr, cg, cb = 98, 78, 68
                else:
                    # Hair, suit jacket, and tie with structured texture & subtle sage-slate rim
                    rim = float(np.clip(sil_val * 0.75 + edge_val * 1.1, 0.0, 0.60))
                    density = float(np.clip(0.22 + l_val * 1.3 + rim * 0.62, 0.20, 0.88))
                    base_v = 78 + int(l_val * 150) + int(rim * 76)
                    cr = int(np.clip(base_v * 0.88, 58, 196))
                    cg = int(np.clip(base_v * 0.98, 68, 214))
                    cb = int(np.clip(base_v * 0.91, 62, 200))

            idx = int(round(density * (n_chars - 1)))
            idx = max(1, min(n_chars - 1, idx))
            ch = ramp[idx]
            hex_col = f"#{cr:02x}{cg:02x}{cb:02x}"
            row_cells.append(AsciiCell(char=ch, color=hex_col, is_fg=True))
        grid.append(row_cells)

    # Locate right-side shoulder perch (Option B: right side of image, ~74% across width)
    target_col = int(round(cols * 0.74))
    shoulder_row = int(round(rows * 0.78))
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
    font_size: float = 8.4,
    line_height: float = 8.8,
    char_width: float = 5.05,
) -> str:
    """Render an AsciiArtResult as run-length grouped SVG <text>/<tspan> elements."""
    lines: list[str] = [
        f'<g class="ascii-portrait" font-family="\'JetBrains Mono\', \'Fira Code\', \'Cascadia Mono\', Consolas, \'Courier New\', monospace" '
        f'font-size="{font_size:.2f}" font-weight="600" xml:space="preserve">'
    ]

    for r_i, row in enumerate(art.grid):
        y = origin_y + (r_i + 1) * line_height
        # Build runs of consecutive foreground cells with matching colors to keep SVG compact and crisp
        c_i = 0
        tspans: list[str] = []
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
            x = origin_x + start_col * char_width
            text_escaped = escape("".join(chars))
            tspans.append(f'<tspan x="{x:.2f}" fill="{cur_color}">{text_escaped}</tspan>')
        if tspans:
            lines.append(f'  <text y="{y:.2f}">{"".join(tspans)}</text>')

    lines.append("</g>")
    return "\n".join(lines)
