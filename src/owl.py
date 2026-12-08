"""Pixel-art owl extractor and crisp SVG vector-pixel renderer."""

from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from PIL import Image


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

    # Sample corner background color
    bg_rgb = np.median(
        np.array([arr[0, 0, :3], arr[0, -1, :3], arr[-1, 0, :3], arr[-1, -1, :3]], dtype=np.float32),
        axis=0,
    )
    diff = np.max(np.abs(arr[:, :, :3].astype(np.float32) - bg_rgb), axis=2)
    bg_candidate = diff <= bg_tolerance

    # Flood-fill from outer borders using BFS so interior dark pixels (glasses/pupils) stay opaque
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

    # Tight crop around opaque owl pixels
    ys, xs = np.where(arr[:, :, 3] > 0)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    cropped = arr[y0:y1, x0:x1]

    Image.fromarray(cropped, mode="RGBA").save(output_path)
    return OwlSprite(rgba=cropped, width=cropped.shape[1], height=cropped.shape[0])


def owl_to_svg_group(
    sprite: OwlSprite,
    foot_center_x: float,
    foot_bottom_y: float,
    pixel_scale: float = 0.86,
    animate: bool = True,
) -> str:
    """Render the pixel owl perched with its feet anchored at (foot_center_x, foot_bottom_y)."""
    draw_w = sprite.width * pixel_scale
    draw_h = sprite.height * pixel_scale
    top_x = foot_center_x - draw_w / 2.0
    top_y = foot_bottom_y - draw_h

    anim_class = ' class="owl-bob"' if animate else ""

    lines: list[str] = [
        '<g class="shoulder-pet">',
        # Contact shadow on the suit shoulder right beneath the owl's talons
        f'  <ellipse cx="{foot_center_x:.2f}" cy="{foot_bottom_y + 1.2:.2f}" '
        f'rx="{draw_w * 0.34:.2f}" ry="{max(2.2, draw_h * 0.06):.2f}" fill="#030604" opacity="0.72"/>',
        f'  <g{anim_class} shape-rendering="crispEdges">',
    ]

    # Quantize RGB slightly (step 2) to merge adjacent identical pixel blocks cleanly without losing pixel detail
    rgba = sprite.rgba
    for py in range(sprite.height):
        px = 0
        while px < sprite.width:
            if rgba[py, px, 3] < 128:
                px += 1
                continue
            r0, g0, b0 = int(rgba[py, px, 0]), int(rgba[py, px, 1]), int(rgba[py, px, 2])
            hex0 = f"#{(r0 // 2) * 2:02x}{(g0 // 2) * 2:02x}{(b0 // 2) * 2:02x}"
            start_px = px
            px += 1
            while px < sprite.width and rgba[py, px, 3] >= 128:
                r1, g1, b1 = int(rgba[py, px, 0]), int(rgba[py, px, 1]), int(rgba[py, px, 2])
                hex1 = f"#{(r1 // 2) * 2:02x}{(g1 // 2) * 2:02x}{(b1 // 2) * 2:02x}"
                if hex1 != hex0:
                    break
                px += 1
            run_len = px - start_px
            rx = top_x + start_px * pixel_scale
            ry = top_y + py * pixel_scale
            rw = run_len * pixel_scale + 0.05  # tiny 0.05px overlap prevents subpixel seams
            rh = pixel_scale + 0.05
            lines.append(
                f'    <rect x="{rx:.2f}" y="{ry:.2f}" width="{rw:.2f}" height="{rh:.2f}" fill="{hex0}"/>'
            )

    lines.append("  </g>")
    lines.append("</g>")
    return "\n".join(lines)


if __name__ == "__main__":
    sp = extract_owl_cutout("assets/raw/owl_pet.png", "assets/processed/owl_cutout.png")
    print(f"Extracted owl cutout: {sp.width}x{sp.height}")
