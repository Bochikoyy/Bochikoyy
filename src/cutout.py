"""Portrait background removal module using edge- and chroma-aware watershed segmentation."""

from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from skimage import filters, morphology, segmentation


def remove_studio_background(
    input_path: str | Path,
    output_path: str | Path,
) -> Path:
    """Segment the portrait silhouette from a neutral gray studio backdrop."""
    input_path = Path(input_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(input_path).convert("RGB")
    arr = np.asarray(img, dtype=np.float32)
    h, w, _ = arr.shape

    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    chroma = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)

    # Elevation map combining luminance edges and chroma edges
    lum_smooth = ndimage.gaussian_filter(lum, sigma=1.4)
    chroma_smooth = ndimage.gaussian_filter(chroma, sigma=1.4)
    grad_lum = filters.sobel(lum_smooth)
    grad_chroma = filters.sobel(chroma_smooth) * 1.8
    elevation = grad_lum + grad_chroma

    # Markers: 1 = definite background, 2 = definite foreground
    markers = np.zeros((h, w), dtype=np.int32)

    # Border strips (top, upper-left, upper-right above shoulders) are definite studio backdrop
    border = 18
    markers[:border, :] = 1
    markers[: int(h * 0.80), :border] = 1
    markers[: int(h * 0.80), w - border :] = 1

    # Additional neutral mid-gray smooth background seeds reachable from borders
    is_neutral_gray = (chroma_smooth < 11.0) & (lum_smooth > 48.0) & (lum_smooth < 185.0) & (grad_lum < 3.5)
    bg_labeled, _ = ndimage.label(is_neutral_gray)
    border_labels = np.unique(
        np.concatenate([
            bg_labeled[:border, :].ravel(),
            bg_labeled[: int(h * 0.82), :border].ravel(),
            bg_labeled[: int(h * 0.82), w - border :].ravel(),
        ])
    )
    border_labels = border_labels[border_labels > 0]
    connected_bg = np.isin(bg_labeled, border_labels)
    markers[connected_bg] = 1

    # Definite foreground seeds:
    # 1. Warm skin tones (high R-B chroma inside central portrait zone)
    yy, xx = np.ogrid[:h, :w]
    in_center_head = (
        (xx > w * 0.24)
        & (xx < w * 0.76)
        & (yy > h * 0.08)
        & (yy < h * 0.78)
    )
    skin_seed = in_center_head & ((r - b) > 24.0) & (lum > 45.0)
    markers[skin_seed] = 2

    # 2. Dark hair in upper-center head region
    hair_zone = (
        (((xx - w * 0.50) / (w * 0.22)) ** 2 + ((yy - h * 0.27) / (h * 0.23)) ** 2) < 1.0
    )
    hair_seed = hair_zone & (lum_smooth < 38.0) & (~connected_bg)
    markers[hair_seed] = 2

    # 3. Suit, white shirt collar, and tie in lower torso region
    suit_zone = (yy > h * 0.68) & (xx > w * 0.06) & (xx < w * 0.94)
    dark_suit_seed = suit_zone & (lum_smooth < 40.0) & (~connected_bg)
    white_shirt_seed = (
        (yy > h * 0.60)
        & (xx > w * 0.30)
        & (xx < w * 0.70)
        & (lum_smooth > 185.0)
    )
    # Central torso core
    torso_core = (yy > h * 0.76) & (xx > w * 0.22) & (xx < w * 0.78)
    markers[dark_suit_seed | white_shirt_seed | torso_core] = 2

    ws = segmentation.watershed(elevation, markers)
    fg_mask = ws == 2

    # Clean up mask holes and small islands
    fg_mask = ndimage.binary_fill_holes(fg_mask)
    fg_mask = morphology.remove_small_objects(fg_mask, max_size=2500)
    fg_mask = morphology.closing(fg_mask, morphology.disk(3))
    fg_mask = ndimage.binary_fill_holes(fg_mask)

    # Soft anti-aliased alpha edge
    alpha = (fg_mask.astype(np.float32) * 255.0).astype(np.uint8)
    alpha_img = Image.fromarray(alpha, mode="L").filter(ImageFilter.GaussianBlur(radius=1.0))

    rgba = img.convert("RGBA")
    rgba.putalpha(alpha_img)
    rgba.save(output_path)
    return output_path


if __name__ == "__main__":
    out = remove_studio_background("assets/raw/portrait.jpg", "assets/processed/portrait_cutout.png")
    print(f"Saved cutout to {out}")
