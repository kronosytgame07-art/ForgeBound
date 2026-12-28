"""Slice & animate 4 new dark-fantasy familiars across Evo I, II, III (12 sheets, 8x2 frames each)
AND slice the monumental 2D pixel-art Forge Medallion + 7 sculpted UI button sprites.
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/home/antigravity/forgebound/tools/art_pipeline")
from process_premium_bestiary_and_evos import (
    clean_magenta_chroma,
    extract_grid_sprites,
    fit_sprite,
    paste_region_xform,
    flash_hit,
    ensure_clean_cell,
    FRAMES,
)

ART_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a26590b3-20a8-48be-8976-304f09f4d288"
ASSETS = "/home/antigravity/forgebound/godot_project/assets"
FAM_DIR = os.path.join(ASSETS, "sprites/familiars")
BTN_DIR = os.path.join(ASSETS, "ui/buttons")
OUT_DIR = "/home/antigravity/forgebound/tools/art_pipeline"
os.makedirs(BTN_DIR, exist_ok=True)


def build_new_familiar_anim(base_56: Image.Image, species: str) -> Image.Image:
    """8-frame x 2-row (448x112) living pixel-art animation tailored to each of the 4 new species."""
    fw, fh = 56, 56
    sheet = Image.new("RGBA", (fw * FRAMES, fh * 2), (0, 0, 0, 0))

    for row in range(2):
        is_atk = (row == 1)
        for f in range(FRAMES):
            t = f / float(FRAMES)
            s = math.sin(t * math.tau)
            c = math.cos(t * math.tau)
            tile = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))

            if species == "basalt_basilisk":
                # GROUNDED reptilian prowl + tail lash + snapping magma-fang lunge!
                bob = -abs(s) * 2.0
                lunge = 5.5 if (is_atk and f in (2, 3, 4)) else 0
                # Tail + hind legs
                paste_region_xform(tile, base_56, (0, 18, 24, fh), (20, 36), (20 + lunge * 0.4, 36 + bob), angle_deg=s * 14.0)
                # Front legs
                paste_region_xform(tile, base_56, (24, 34, fw, fh), (36, 36), (36 + lunge, 36 + bob), angle_deg=-s * 18.0)
                # Armored spine + single/double/triple dragon-basilisk heads
                paste_region_xform(tile, base_56, (18, 0, fw, 38), (30, 30), (30 + lunge, 30 + bob), angle_deg=-s * 4.5 + (-10.0 if lunge else 0))

            elif species == "iron_griffin":
                # AIRBORNE sweeping steel-feathered wingbeats + fierce diving talon strike!
                flap = s * 26.0 if not is_atk else (-26.0 if f in (2, 3, 4) else 20.0)
                lift = -c * 3.4
                lunge = 4.5 if (is_atk and f in (3, 4)) else 0
                # Sweeping upper/rear wings
                paste_region_xform(tile, base_56, (0, 0, 34, 34), (27, 26), (27 + lunge * 0.4, 26 + lift), angle_deg=flap, sy=1.0 - max(0, s) * 0.16)
                # Tail + hind paws
                paste_region_xform(tile, base_56, (0, 30, 28, fh), (24, 34), (24 + lunge * 0.5, 34 + lift), angle_deg=-s * 7.0)
                # Armored eagle chest, head & front talons
                paste_region_xform(tile, base_56, (25, 10, fw, fh), (32, 30), (32 + lunge, 30 + lift), angle_deg=(-11.0 if lunge else -s * 3.5))

            elif species == "cinder_stag":
                # GROUNDED majestic 4-hoof gallop + blazing antler headbutt charge!
                gallop = s * 22.0
                bob = -abs(s) * 2.5
                charge = 6.0 if (is_atk and f in (2, 3, 4)) else 0
                # Hind legs
                paste_region_xform(tile, base_56, (0, 33, 27, fh), (19, 35), (19 + charge * 0.7, 35 + bob), angle_deg=gallop)
                # Front hooves
                paste_region_xform(tile, base_56, (27, 33, fw, fh), (37, 35), (37 + charge, 35 + bob), angle_deg=-gallop)
                # Armored stag body + blazing cathedral antlers
                paste_region_xform(tile, base_56, (0, 0, fw, 36), (29, 31), (29 + charge, 31 + bob), angle_deg=-s * 4.0 + (12.0 if charge else 0))

            else:  # abyssal_owl (2-wing / 4-wing silent nocturnal wingbeats!)
                flap_l = s * 24.0 if not is_atk else (-22.0 if f in (2, 3, 4) else 18.0)
                flap_r = -flap_l * 0.85
                lift = -c * 3.2
                lunge = 4.0 if (is_atk and f in (3, 4)) else 0
                # Left broad wing(s)
                paste_region_xform(tile, base_56, (0, 0, 27, 42), (26, 26), (26 + lunge * 0.4, 26 + lift), angle_deg=flap_l, sy=1.0 - max(0, s) * 0.14)
                # Right wingtip
                paste_region_xform(tile, base_56, (34, 0, fw, 34), (35, 24), (35 + lunge * 0.6, 24 + lift), angle_deg=flap_r)
                # Owl torso, crowned horned head & talons
                paste_region_xform(tile, base_56, (22, 12, 42, fh), (31, 30), (31 + lunge, 30 + lift), angle_deg=(-8.0 if lunge else s * 3.5))

            if is_atk and f in (3, 4):
                tile = flash_hit(tile, (255, 215, 130), 0.15)
            sheet.paste(ensure_clean_cell(tile), (f * fw, row * fh))
    return sheet


def extract_single_clean(im_path: str) -> Image.Image:
    rgba = clean_magenta_chroma(Image.open(im_path))
    bbox = rgba.getbbox()
    return rgba.crop(bbox)


def resize_pixel_crisp(im: Image.Image, target_w: int, target_h: int) -> Image.Image:
    out = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
    arr = np.array(out)
    arr[:, :, 3] = np.where(arr[:, :, 3] >= 110, 255, 0)
    return Image.fromarray(arr, "RGBA")


def main():
    new_fams = ["basalt_basilisk", "iron_griffin", "cinder_stag", "abyssal_owl"]
    preview_items = []

    sheets = [
        (1, "sheet_new_fams_e1_1798408616842.jpg"),
        (2, "sheet_new_fams_e2_1798408617062.jpg"),
        (3, "sheet_new_fams_e3_1798408630354.jpg"),
    ]
    for evo, fn in sheets:
        print(f"=== Slicing & animating 4 new familiars Evo {evo} ===")
        raw = extract_grid_sprites(os.path.join(ART_DIR, fn), 4, 1, new_fams)
        for sp in new_fams:
            ground = sp in ("basalt_basilisk", "cinder_stag")
            base_56 = fit_sprite(raw[sp], 56, 56, ground_align=ground, margin=2)
            anim = build_new_familiar_anim(base_56, sp)
            anim.save(os.path.join(FAM_DIR, f"fam_{sp}_e{evo}.png"))
            preview_items.append((f"{sp[:8]}_e{evo}", anim.crop((0, 0, 56, 56))))

    print("=== Slicing monumental 2D pixel-art Forge Medallion ===")
    med_raw = extract_single_clean(os.path.join(ART_DIR, "sheet_ui_forge_medallion_1798408691422.jpg"))
    med_144 = fit_sprite(med_raw, 144, 144, ground_align=False, margin=2)
    med_144.save(os.path.join(BTN_DIR, "btn_forge_medallion.png"))
    preview_items.append(("forge_medallion", med_144))

    print("=== Slicing 6 sculpted 2D pixel-art UI Button Plates ===")
    btn_names = ["btn_px_gold", "btn_px_copper", "btn_px_blood", "btn_px_dark", "btn_px_sq_dark", "btn_px_sq_gold"]
    btns_raw = extract_grid_sprites(os.path.join(ART_DIR, "sheet_ui_pixel_buttons_1798408691455.jpg"), 3, 2, btn_names)
    for bname in btn_names:
        obj = btns_raw[bname]
        if "_sq_" in bname:
            out = resize_pixel_crisp(obj, 64, 64)
        else:
            out = resize_pixel_crisp(obj, 128, 46)
        out.save(os.path.join(BTN_DIR, f"{bname}.png"))
        preview_items.append((bname, out))

    # Also build a matching 64x64 square hammered-copper plaque for SAC button cleanly from btn_px_copper!
    cop = Image.open(os.path.join(BTN_DIR, "btn_px_copper.png")).convert("RGBA")
    sq_cop = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    # Stitch left 32px + right 32px horizontally, and stretch middle 18px vertically for authentic riveted copper square!
    top_strip = Image.new("RGBA", (64, 23), (0, 0, 0, 0))
    top_strip.paste(cop.crop((0, 0, 32, 23)), (0, 0))
    top_strip.paste(cop.crop((96, 0, 128, 23)), (32, 0))
    mid_strip = Image.new("RGBA", (64, 18), (0, 0, 0, 0))
    mid_l = cop.crop((0, 16, 32, 30)).resize((32, 18), Image.Resampling.NEAREST)
    mid_r = cop.crop((96, 16, 128, 30)).resize((32, 18), Image.Resampling.NEAREST)
    mid_strip.paste(mid_l, (0, 0))
    mid_strip.paste(mid_r, (32, 0))
    bot_strip = Image.new("RGBA", (64, 23), (0, 0, 0, 0))
    bot_strip.paste(cop.crop((0, 23, 32, 46)), (0, 0))
    bot_strip.paste(cop.crop((96, 23, 128, 46)), (32, 0))
    sq_cop.paste(top_strip, (0, 0))
    sq_cop.paste(mid_strip, (0, 23))
    sq_cop.paste(bot_strip, (0, 41))
    sq_cop.save(os.path.join(BTN_DIR, "btn_px_sq_copper.png"))
    preview_items.append(("btn_px_sq_cop", sq_cop))

    # Build bright teal checkerboard preview of ALL 20 brand-new assets!
    cols = 5
    cell = 132
    rows = (len(preview_items) + cols - 1) // cols
    canvas = Image.new("RGBA", (cols * cell, rows * cell))
    px = canvas.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            px[x, y] = (34, 96, 108, 255) if ((x // 8 + y // 8) % 2 == 0) else (48, 124, 138, 255)
    dr = ImageDraw.Draw(canvas)
    for i, (lbl, im) in enumerate(preview_items):
        r, c = divmod(i, cols)
        x0, y0 = c * cell, r * cell
        show = im.copy()
        if show.width <= 64 and show.height <= 64:
            show = show.resize((96, 96), Image.Resampling.NEAREST)
        else:
            show.thumbnail((cell - 10, cell - 20), Image.Resampling.NEAREST)
        canvas.alpha_composite(show, (x0 + (cell - show.width) // 2, y0 + (cell - 16 - show.height) // 2))
        dr.text((x0 + 4, y0 + cell - 14), lbl[:16], fill=(255, 255, 255, 255))
    out_prev = os.path.join(OUT_DIR, "preview_new_fams_and_buttons.png")
    canvas.save(out_prev)
    print(f"ALL 12 NEW FAMILIARS + 8 PIXEL BUTTONS SAVED! Preview: {out_prev}")


if __name__ == "__main__":
    main()
