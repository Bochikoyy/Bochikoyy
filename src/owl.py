"""Pixel-art owl extractor and unified colored ASCII character converter."""

from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from PIL import Image

from src.ascii_art import CHAR_RAMP, AsciiArtResult, AsciiCell


@dataclass
class OwlSprite:
    rgba: np.ndarray  # (H, W, 4) uint8 cropped tight to visible owl pixels
    width: int
    height: int


def extract_owl_cutout(
    input_path: str | Path,
    output_path: str | Path,
    bg_tolerance: int = 22,
) -> OwlSprite:
    """Remove exterior dark background from pixel-art owl while preserving interior dark glasses/pupils."""
    input_path = Path(input_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    im = Image.open(input_path).convert("RGBA")
    arr = np.asarray(im, dtype=np.uint8).copy()
    h, w, _ = arr.shape

    bg_rgb = np.median(
        np.array([arr[0, 0, :3], arr[0, -1, :3], arr[-1, 0, :3], arr[-1, -1, :3]], dtype=np.float32),
        axis=0,
    )
    diff = np.max(np.abs(arr[:, :, :3].astype(np.float32) - bg_rgb), axis=2)
    bg_candidate = diff <= bg_tolerance

    exterior_bg = np.zeros((h, w), dtype=bool)
    queue: list[tuple[int, int]] = []

    for x in range(w):
        if bg_candidate[0, x]:
            exterior_bg[0, x] = True
            queue.append((0, x))
        if bg_candidate[h - 1, x] and not exterior_bg[h - 1, x]:
            exterior_bg[h - 1, x] = True
            queue.append((h - 1, x))
    for y in range(h):
        if bg_candidate[y, 0] and not exterior_bg[y, 0]:
            exterior_bg[y, 0] = True
            queue.append((y, 0))
        if bg_candidate[y, w - 1] and not exterior_bg[y, w - 1]:
            exterior_bg[y, w - 1] = True
            queue.append((y, w - 1))

    head = 0
    while head < len(queue):
        cy, cx = queue[head]
        head += 1
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not exterior_bg[ny, nx] and bg_candidate[ny, nx]:
                exterior_bg[ny, nx] = True
                queue.append((ny, nx))

    arr[exterior_bg, 3] = 0

    ys, xs = np.where(arr[:, :, 3] > 0)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    cropped = arr[y0:y1, x0:x1]

    Image.fromarray(cropped, mode="RGBA").save(output_path)
    return OwlSprite(rgba=cropped, width=cropped.shape[1], height=cropped.shape[0])


def load_or_extract_owl(
    raw_path: str | Path = "assets/raw/owl_pet.png",
    cutout_path: str | Path = "assets/processed/owl_cutout.png",
) -> OwlSprite:
    """Load existing processed owl cutout without rewriting tracked files, or extract if missing."""
    cutout_path = Path(cutout_path)
    if cutout_path.exists():
        arr = np.asarray(Image.open(cutout_path).convert("RGBA"), dtype=np.uint8)
        return OwlSprite(rgba=arr, width=arr.shape[1], height=arr.shape[0])
    return extract_owl_cutout(raw_path, cutout_path)


def owl_to_ascii_grid(
    sprite: OwlSprite,
    owl_cols: int = 21,
    owl_rows: int = 13,
    ramp: str = CHAR_RAMP,
) -> list[list[AsciiCell]]:
    """Convert the owl sprite into a colored AsciiCell matrix matching the portrait's ASCII style."""
    src = sprite.rgba.astype(np.float32)
    sh, sw, _ = src.shape
    n_chars = len(ramp)

    grid: list[list[AsciiCell]] = []
    center_col = owl_cols // 2
    bridge_row = int(round((owl_rows - 1) * 0.34))
    rim_row = bridge_row + 1

    for r_i in range(owl_rows):
        y0 = int(round(r_i * sh / owl_rows))
        y1 = max(y0 + 1, int(round((r_i + 1) * sh / owl_rows)))
        y_norm = r_i / max(1, owl_rows - 1)
        row_cells: list[AsciiCell] = []

        for c_i in range(owl_cols):
            x0 = int(round(c_i * sw / owl_cols))
            x1 = max(x0 + 1, int(round((c_i + 1) * sw / owl_cols)))
            patch = src[y0:y1, x0:x1]

            alpha_cov = float(np.mean(patch[:, :, 3] > 128))
            # Stricter threshold on the bottom talons row + clean gap at center between left & right feet
            if r_i == owl_rows - 1 and abs(c_i - center_col) <= 1:
                row_cells.append(AsciiCell(char=" ", color="#000000", is_fg=False))
                continue
            min_cov = 0.52 if r_i == owl_rows - 1 else 0.34
            if alpha_cov < min_cov:
                row_cells.append(AsciiCell(char=" ", color="#000000", is_fg=False))
                continue

            fg_pixels = patch[patch[:, :, 3] > 128][:, :3]
            pr, pg, pb = np.mean(fg_pixels, axis=0)
            l_val = (0.299 * pr + 0.587 * pg + 0.114 * pb) / 255.0

            # Check for bright white eye-glint pixels inside the upper-mid face region
            in_eye_band = (0.24 <= y_norm <= 0.52) and (0.18 <= (c_i / max(1, owl_cols - 1)) <= 0.82)
            white_glint_frac = float(
                np.mean((fg_pixels[:, 0] > 232) & (fg_pixels[:, 1] > 228) & (fg_pixels[:, 2] > 215))
            )
            dark_frame_frac = float(
                np.mean((fg_pixels[:, 0] < 80) & (fg_pixels[:, 1] < 60) & (fg_pixels[:, 2] < 52))
            )

            is_cream_face = (pr > 205) and (pg > 170) and (pb > 115)

            if in_eye_band and c_i == center_col and r_i == bridge_row:
                # Glasses nose bridge between the two eyes
                row_cells.append(AsciiCell(char="=", color="#8c6c58", is_fg=True))
                continue
            elif in_eye_band and white_glint_frac > 0.22 and (2 <= abs(c_i - center_col) <= max(3, owl_cols // 5)):
                # Crisp symmetrical white eye sparkle highlight
                density = 0.98
                cr, cg, cb = 252, 248, 240
            elif in_eye_band and dark_frame_frac > 0.34:
                # Dark pupils & glasses frames
                ch_override = "=" if r_i == rim_row else ":"
                row_cells.append(AsciiCell(char=ch_override, color="#785848", is_fg=True))
                continue
            elif is_cream_face:
                # Soft cream owl facial disc around eyes
                density = float(np.clip(0.74 + 0.24 * l_val, 0.72, 0.98))
                cr = int(np.clip(pr * 1.04, 215, 252))
                cg = int(np.clip(pg * 1.03, 185, 230))
                cb = int(np.clip(pb * 1.02, 132, 188))
            else:
                # Vibrant orange feathers, wings, beak, and talons
                is_beak = (c_i == center_col) and (0.38 <= y_norm <= 0.54)
                if is_beak:
                    density = 0.82
                    cr, cg, cb = 252, 132, 36
                else:
                    # Sculpt plump belly brightness vs darker wing/outline edges
                    density = float(np.clip(0.30 + l_val * 0.95, 0.26, 0.92))
                    boost = 1.15
                    cr = int(np.clip(pr * boost + 18, 136, 252))
                    cg = int(np.clip(pg * boost + 8, 64, 162))
                    cb = int(np.clip(pb * boost + 4, 20, 68))

            cr = (cr // 4) * 4
            cg = (cg // 4) * 4
            cb = (cb // 4) * 4
            idx = max(1, min(n_chars - 1, int(round(density * (n_chars - 1)))))
            row_cells.append(AsciiCell(char=ramp[idx], color=f"#{cr:02x}{cg:02x}{cb:02x}", is_fg=True))

        grid.append(row_cells)

    return grid


def graft_owl_onto_portrait(
    portrait: AsciiArtResult,
    owl_grid: list[list[AsciiCell]],
    offset_cols: int = 0,
    offset_rows: int = 1,
) -> AsciiArtResult:
    """Composite the ASCII owl directly into the portrait's character grid on the right-side shoulder."""
    owl_rows = len(owl_grid)
    owl_cols = len(owl_grid[0]) if owl_rows else 0

    anchor_col, anchor_row = portrait.right_shoulder_anchor
    foot_row = int(round(anchor_row)) + offset_rows
    center_col = int(round(anchor_col)) + offset_cols

    top_row = foot_row - owl_rows + 1
    left_col = center_col - (owl_cols // 2)

    # First add a subtle 1-row contact shadow on the suit characters right underneath the owl's bottom edge
    shadow_row = foot_row + 1
    if 0 <= shadow_row < portrait.rows:
        for oc in range(2, owl_cols - 2):
            pc = left_col + oc
            if 0 <= pc < portrait.cols and portrait.grid[shadow_row][pc].is_fg:
                portrait.grid[shadow_row][pc] = AsciiCell(
                    char=":",
                    color="#383c40",
                    is_fg=True,
                )

    # Graft every foreground owl character onto the unified portrait grid
    for or_i in range(owl_rows):
        pr = top_row + or_i
        if not (0 <= pr < portrait.rows):
            continue
        for oc_i in range(owl_cols):
            pc = left_col + oc_i
            if not (0 <= pc < portrait.cols):
                continue
            ocell = owl_grid[or_i][oc_i]
            if ocell.is_fg:
                portrait.grid[pr][pc] = ocell

    return portrait


if __name__ == "__main__":
    sp = extract_owl_cutout("assets/raw/owl_pet.png", "assets/processed/owl_cutout.png")
    og = owl_to_ascii_grid(sp)
    for row in og:
        print("".join(c.char if c.is_fg else " " for c in row))
