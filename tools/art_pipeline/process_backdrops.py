"""Quantize and pixel-snap generated HD pixel-art backdrops into game-ready Godot PNG layers."""
import os
import glob
import numpy as np
from PIL import Image, ImageEnhance

ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a26590b3-20a8-48be-8976-304f09f4d288"
OUT_DIR = "/home/antigravity/forgebound/godot_project/assets/sprites/environments"
os.makedirs(OUT_DIR, exist_ok=True)


def find_latest(prefix):
    matches = sorted(glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}_*.jpg")) + glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}_*.png")))
    if not matches:
        raise FileNotFoundError(f"No generated image found for prefix {prefix}")
    return matches[-1]


def pixel_snap(img: Image.Image, target_w: int, target_h: int, colors: int = 48) -> Image.Image:
    """Downscale cleanly to exact HD pixel-art grid, enhance contrast slightly, and quantize crisp pixel colors."""
    # Crop to target aspect ratio centered
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h
    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        img = img.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / target_ratio)
        top = (src_h - new_h) // 2
        img = img.crop((0, top, src_w, top + new_h))

    small = img.resize((target_w, target_h), Image.Resampling.BILINEAR)
    small = ImageEnhance.Contrast(small).enhance(1.08)
    small = ImageEnhance.Sharpness(small).enhance(1.35)
    quant = small.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return quant.convert("RGBA")


def make_seamless_horizontal(img: Image.Image) -> Image.Image:
    """Create a horizontal mirror-blended loop so scrolling battle arenas never show a hard seam."""
    w, h = img.size
    out = Image.new("RGBA", (w * 2, h))
    out.paste(img, (0, 0))
    out.paste(img.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (w, 0))
    return out


def main():
    # 1. Era 1: Les Terres Calcinées (Battle Arena Backdrop + Parallax Layers)
    era1_src = Image.open(find_latest("era1_calcinated_bg")).convert("RGB")
    era1_full = pixel_snap(era1_src, 480, 270, colors=56)
    era1_full.save(os.path.join(OUT_DIR, "era1_calcinated_full.png"))

    # Seamless panorama for scrolling combat background (upper 75% sky/dragon mountain/ruins)
    sky_and_ruins = era1_full.crop((0, 0, 480, 206))
    make_seamless_horizontal(sky_and_ruins).save(os.path.join(OUT_DIR, "era1_parallax_far.png"))

    # Seamless ground ash & magma road strip (bottom 64px)
    ground_strip = era1_full.crop((0, 206, 480, 270))
    make_seamless_horizontal(ground_strip).save(os.path.join(OUT_DIR, "era1_ground_strip.png"))

    # 2. Monumental Forge Sanctum
    forge_src = Image.open(find_latest("forge_sanctum_bg")).convert("RGB")
    forge_px = pixel_snap(forge_src, 360, 270, colors=56)
    forge_px.save(os.path.join(OUT_DIR, "forge_sanctum_bg.png"))

    # 3. Title Screen Key Art
    title_src = Image.open(find_latest("forgebound_title_art")).convert("RGB")
    title_px = pixel_snap(title_src, 360, 640, colors=56)
    title_px.save(os.path.join(OUT_DIR, "title_key_art.png"))

    print("Processed all pixel-art environments cleanly into:", OUT_DIR)


if __name__ == "__main__":
    main()
