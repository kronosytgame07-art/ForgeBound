"""Extract clean weaponless HD modular hero armor bodies, extra HD helmets/offhands/wings,
and produce high-contrast atmospheric Era 1 backdrop layers for crisp figure-ground readability.
"""
import glob
import json
import os
import numpy as np
from PIL import Image, ImageEnhance
from process_master_sprites import chroma_key_magenta, extract_connected_sprites, pixel_fit

ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a26590b3-20a8-48be-8976-304f09f4d288"
SPRITE_ROOT = "/home/antigravity/forgebound/godot_project/assets/sprites"
HERO_DIR = os.path.join(SPRITE_ROOT, "hero")
EQUIP_HD = os.path.join(SPRITE_ROOT, "equipment_hd")
ICON_DIR = os.path.join(SPRITE_ROOT, "icons", "items")
ENV_DIR = os.path.join(SPRITE_ROOT, "environments")
DATA_DIR = "/home/antigravity/forgebound/godot_project/assets/data"

os.makedirs(EQUIP_HD, exist_ok=True)


def find_latest(prefix):
    matches = sorted(
        glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}_*.jpg"))
        + glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}_*.png"))
    )
    if not matches:
        raise FileNotFoundError(f"Missing generated asset: {prefix}")
    return matches[-1]


def boost_sprite_pop(img: Image.Image) -> Image.Image:
    """Slightly boost contrast & brightness on foreground characters so they pop against moody backgrounds."""
    rgb = img.convert("RGB")
    alpha = img.getchannel("A")
    rgb = ImageEnhance.Brightness(rgb).enhance(1.12)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.14)
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    return out


def make_high_contrast_environment():
    """Apply atmospheric cool-slate depth haze to Era 1 background so foreground warm/metallic sprites POP clearly."""
    far_p = os.path.join(ENV_DIR, "era1_parallax_far.png")
    grd_p = os.path.join(ENV_DIR, "era1_ground_strip.png")

    far = Image.open(far_p).convert("RGBA")
    arr = np.array(far, dtype=np.float32)
    # Desaturate & shift far mountains into cool moody abyssal slate-violet haze (#191826)
    lum = arr[:, :, 0] * 0.30 + arr[:, :, 1] * 0.59 + arr[:, :, 2] * 0.11
    # Blend 55% desaturated cool slate + 45% original tinted cool, dimmed to 0.56 brightness so characters shine!
    h, w, _ = arr.shape
    y_grad = np.linspace(0.0, 1.0, h)[:, None]  # Mist grows thicker near horizon (bottom of far bg)
    r = (arr[:, :, 0] * 0.42 + lum * 0.25) * 0.62 + 24.0 * y_grad
    g = (arr[:, :, 1] * 0.44 + lum * 0.28) * 0.65 + 24.0 * y_grad
    b = (arr[:, :, 2] * 0.58 + lum * 0.36) * 0.82 + 44.0 * y_grad
    out = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255), arr[:, :, 3]], axis=-1)
    Image.fromarray(out.astype(np.uint8), "RGBA").save(os.path.join(ENV_DIR, "era1_parallax_far_contrast.png"))

    # Ground strip: darker charcoal-slate basalt with a crisp top walkable ledge highlight
    grd = Image.open(grd_p).convert("RGBA")
    garr = np.array(grd, dtype=np.float32)
    garr[:, :, 0] = np.clip(garr[:, :, 0] * 0.68 + 10, 0, 255)
    garr[:, :, 1] = np.clip(garr[:, :, 1] * 0.70 + 10, 0, 255)
    garr[:, :, 2] = np.clip(garr[:, :, 2] * 0.82 + 18, 0, 255)
    # Subtle crisp stone rim at top edge of walkable road
    garr[0:2, :, 0] = np.clip(garr[0:2, :, 0] + 28, 0, 255)
    garr[0:2, :, 1] = np.clip(garr[0:2, :, 1] + 26, 0, 255)
    garr[0:2, :, 2] = np.clip(garr[0:2, :, 2] + 38, 0, 255)
    Image.fromarray(garr.astype(np.uint8), "RGBA").save(os.path.join(ENV_DIR, "era1_ground_contrast.png"))


def main():
    # 1. Extract 5 clean weaponless modular HD hero bodies (84x84)
    bodies_raw = chroma_key_magenta(Image.open(find_latest("sheet_hero_bodies_modular")))
    body_crops = extract_connected_sprites(bodies_raw, 5)
    for idx, crop in enumerate(body_crops):
        fitted = boost_sprite_pop(pixel_fit(crop, 84, 84, margin=4, bottom_align=True))
        fitted.save(os.path.join(HERO_DIR, f"hero_body_{idx + 1}.png"))

    # 2. Extract all 10 extra HD modular gear pieces (helmets, offhands, accessories/wings)
    extra_raw = chroma_key_magenta(Image.open(find_latest("sheet_modular_armor_extra")))
    eh = extra_raw.height
    top5 = extract_connected_sprites(extra_raw, 5, y_range=(0, eh // 2))
    bot5 = extract_connected_sprites(extra_raw, 5, y_range=(eh // 2, eh))

    top_ids = [
        ("helmet_ash_hood", 36),
        ("helmet_steel_helm", 36),
        ("offhand_ember_dagger", 40),
        ("offhand_abyssal_tome", 38),
        ("offhand_draconic_aegis", 44),
    ]
    bot_ids = [
        ("acc_ash_cloak", 64),
        ("acc_ember_pendant", 28),
        ("acc_rune_halo", 44),
        ("acc_soul_chains", 56),
        ("acc_draconic_wings", 82),
    ]

    for crop, (sid, dim) in list(zip(top5, top_ids)) + list(zip(bot5, bot_ids)):
        mod = boost_sprite_pop(pixel_fit(crop, dim, dim, margin=2, bottom_align=False))
        mod.save(os.path.join(EQUIP_HD, f"{sid}.png"))
        ic = boost_sprite_pop(pixel_fit(crop, 32, 32, margin=2, bottom_align=False))
        ic.save(os.path.join(ICON_DIR, f"{sid}.png"))

    # Also boost brightness/contrast on existing modular weapons/shields/helmets in equipment_hd/
    for fname in os.listdir(EQUIP_HD):
        if fname.endswith(".png") and fname.startswith(("weapon_", "helmet_copper", "helmet_obsidian", "helmet_ancient", "offhand_iron", "offhand_copper")):
            p = os.path.join(EQUIP_HD, fname)
            boost_sprite_pop(Image.open(p)).save(p)

    # 3. Export exact modular HD anchor coordinates inside the 84x84 hero frame (bottom-centered at 42, 80)
    hd_anchors = {
        "frame_w": 84,
        "frame_h": 84,
        "head": [44, 15],
        "r_hand": [26, 48],     # Near (left-side in 3/4 view) weapon grip or front hand
        "weapon_hand": [56, 47], # Forward right hand gripping weapon
        "offhand_hand": [26, 46],# Rear/shield hand
        "back": [38, 36],       # Cloak / wings / halo anchor
        "chest": [43, 35],
    }
    with open(os.path.join(DATA_DIR, "modular_hd_anchors.json"), "w", encoding="utf-8") as fp:
        json.dump(hd_anchors, fp, indent=2)

    # 4. Generate high-contrast Era 1 atmospheric parallax & ground
    make_high_contrast_environment()

    # 5. Composite visual test preview: Hero on high-contrast Era 1 background with modular Legendary Helmet + Weapon + Shield + Wings!
    bg = Image.open(os.path.join(ENV_DIR, "era1_parallax_far_contrast.png")).crop((0, 0, 360, 206))
    grd = Image.open(os.path.join(ENV_DIR, "era1_ground_contrast.png")).crop((0, 0, 360, 64))
    comp = Image.new("RGBA", (360, 240), (21, 20, 25, 255))
    comp.paste(bg, (0, 0))
    comp.paste(grd, (0, 176))

    # Draw Tier 3 body + Legendary Dragon Helm + Molten Greatsword + Dragon Aegis + Draconic Wings!
    hx, hy = 98, 208
    wings = Image.open(os.path.join(EQUIP_HD, "acc_draconic_wings.png"))
    body = Image.open(os.path.join(HERO_DIR, "hero_body_3.png"))
    helm = Image.open(os.path.join(EQUIP_HD, "helmet_ancient_dragon.png")).resize((26, 26), Image.Resampling.NEAREST)
    wpn = Image.open(os.path.join(EQUIP_HD, "weapon_dragon_cleaver.png")).rotate(-48, resample=Image.Resampling.NEAREST, expand=True)
    shd = Image.open(os.path.join(EQUIP_HD, "offhand_draconic_aegis.png")).resize((28, 28), Image.Resampling.NEAREST)
    boss = Image.open(os.path.join(SPRITE_ROOT, "enemies", "boss_ignis_remnant.png")).crop((0, 0, 136, 136))

    comp.alpha_composite(wings, (hx - 41, hy - 78))
    comp.alpha_composite(body, (hx - 42, hy - 84))
    comp.alpha_composite(helm, (hx - 11, hy - 84))
    comp.alpha_composite(shd, (hx - 28, hy - 48))
    comp.alpha_composite(wpn, (hx + 2, hy - 76))
    comp.alpha_composite(boss, (204, 80))

    comp.resize((720, 480), Image.Resampling.NEAREST).save(
        "/home/antigravity/forgebound/tools/art_pipeline/preview_modular_contrast_test.png"
    )
    print("HD modular bodies, extra modular gear, and high-contrast Era 1 layers complete!")


if __name__ == "__main__":
    main()
