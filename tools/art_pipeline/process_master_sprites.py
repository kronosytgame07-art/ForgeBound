"""Chroma-key, slice, pixel-snap, and animate FORGEBOUND's masterwork pixel-art sprite sheets
into game-ready Godot 4 multi-frame RGBA PNG spritesheets with zero magenta fringe.
"""
import glob
import math
import os
import numpy as np
from PIL import Image, ImageEnhance

ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a26590b3-20a8-48be-8976-304f09f4d288"
SPRITE_ROOT = "/home/antigravity/forgebound/godot_project/assets/sprites"
HERO_DIR = os.path.join(SPRITE_ROOT, "hero")
EQUIP_MOD_DIR = os.path.join(SPRITE_ROOT, "equipment_hd")
ICON_DIR = os.path.join(SPRITE_ROOT, "icons", "items")
ENEMY_DIR = os.path.join(SPRITE_ROOT, "enemies")
FAM_DIR = os.path.join(SPRITE_ROOT, "familiars")

for d in (HERO_DIR, EQUIP_MOD_DIR, ICON_DIR, ENEMY_DIR, FAM_DIR):
    os.makedirs(d, exist_ok=True)


def find_latest(prefix):
    matches = sorted(
        glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}_*.jpg"))
        + glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}_*.png"))
    )
    if not matches:
        raise FileNotFoundError(f"Missing generated asset: {prefix}")
    return matches[-1]


def chroma_key_magenta(img: Image.Image) -> Image.Image:
    """Remove flat #FF00FF magenta background cleanly with zero pink edge spill."""
    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Magenta dominance metric: high R and B, low G
    magenta_score = np.minimum(r, b) - g
    bg_mask = (magenta_score > 58) & (r > 130) & (b > 130)

    # Soft fringe / halo pixels adjacent to background
    fringe_mask = (~bg_mask) & (magenta_score > 22) & (r > 85) & (b > 85)

    out = arr.copy()
    out[bg_mask, 3] = 0.0

    # Despill fringe pixels into clean dark charcoal outline
    out[fringe_mask, 0] = np.minimum(out[fringe_mask, 0], out[fringe_mask, 1] + 22)
    out[fringe_mask, 2] = np.minimum(out[fringe_mask, 2], out[fringe_mask, 1] + 28)
    # Faint semi-magenta edge pixels become clean transparent or crisp dark pixel outline
    very_magenta_fringe = fringe_mask & (magenta_score > 40)
    out[very_magenta_fringe, 3] = 0.0

    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def extract_connected_sprites(rgba_img: Image.Image, expected_count: int, y_range=None):
    """Extract sprites cleanly via 2D connected components merged by horizontal center proximity."""
    from collections import deque

    arr = np.array(rgba_img)
    h, w, _ = arr.shape
    y0, y1 = y_range if y_range else (0, h)
    mask = arr[y0:y1, :, 3] > 20
    sh, sw = mask.shape
    visited = np.zeros((sh, sw), dtype=np.uint8)
    components = []

    for y in range(sh):
        xs = np.where(mask[y] & (visited[y] == 0))[0]
        for x in xs:
            if visited[y, x]:
                continue
            q = deque([(y, int(x))])
            visited[y, x] = 1
            pts = []
            minx = maxx = int(x)
            miny = maxy = y
            while q:
                cy, cx = q.popleft()
                pts.append((cy, cx))
                if cx < minx: minx = cx
                if cx > maxx: maxx = cx
                if cy < miny: miny = cy
                if cy > maxy: maxy = cy
                for ny in (cy - 1, cy, cy + 1):
                    if 0 <= ny < sh:
                        for nx in (cx - 1, cx, cx + 1):
                            if 0 <= nx < sw and mask[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = 1
                                q.append((ny, nx))
            if len(pts) >= 12:
                components.append({
                    "pts": pts,
                    "area": len(pts),
                    "cx": (minx + maxx) * 0.5,
                    "bbox": (minx, miny, maxx + 1, maxy + 1),
                })

    # Pick the top expected_count largest components as primary sprite bodies, sorted left-to-right
    components.sort(key=lambda c: c["area"], reverse=True)
    primaries = sorted(components[:expected_count], key=lambda c: c["cx"])
    extras = components[expected_count:]

    # Assign small floating extras (e.g. ember runes, flame sparks) to their nearest primary sprite
    groups = [[p] for p in primaries]
    for ex in extras:
        best_i = min(range(len(primaries)), key=lambda i: abs(ex["cx"] - primaries[i]["cx"]))
        groups[best_i].append(ex)

    crops = []
    for grp in groups:
        minx = min(c["bbox"][0] for c in grp)
        miny = min(c["bbox"][1] for c in grp)
        maxx = max(c["bbox"][2] for c in grp)
        maxy = max(c["bbox"][3] for c in grp)
        out_arr = np.zeros((maxy - miny, maxx - minx, 4), dtype=np.uint8)
        for c in grp:
            for cy, cx in c["pts"]:
                out_arr[cy - miny, cx - minx] = arr[y0 + cy, cx]
        crops.append(Image.fromarray(out_arr, "RGBA"))
    return crops


def find_horizontal_slices(rgba_img: Image.Image, expected_count: int, y_range=None):
    """Wrapper using 2D connected components for spotless sprite separation."""
    return extract_connected_sprites(rgba_img, expected_count, y_range=y_range)


def pixel_fit(sprite: Image.Image, frame_w: int, frame_h: int, margin: int = 4, bottom_align: bool = True) -> Image.Image:
    """Downscale cleanly with crisp pixel edges and fit inside (frame_w, frame_h)."""
    sw, sh = sprite.size
    max_w = frame_w - margin * 2
    max_h = frame_h - margin * 2
    scale = min(max_w / max(1, sw), max_h / max(1, sh))
    nw = max(1, int(round(sw * scale)))
    nh = max(1, int(round(sh * scale)))

    # Crisp pixel downscale using BOX then hard alpha threshold to eliminate blurry halos
    resized = sprite.resize((nw, nh), Image.Resampling.BOX)
    arr = np.array(resized)
    alpha = arr[:, :, 3]
    arr[alpha < 115, 3] = 0
    arr[alpha >= 115, 3] = 255
    clean = Image.fromarray(arr, "RGBA")

    canvas = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    px_x = (frame_w - nw) // 2
    px_y = (frame_h - margin - nh) if bottom_align else (frame_h - nh) // 2
    canvas.paste(clean, (px_x, px_y), clean)
    return canvas


def deform_frame(base: Image.Image, dx=0, dy=0, sx=1.0, sy=1.0, rot_deg=0.0, flash_rgb=None, aura_rgb=None, frame_idx=0) -> Image.Image:
    """Create crisp pixel-art animation frame via grounded squash/stretch, tilt, hit flash, or ember aura."""
    w, h = base.size
    nw = max(1, int(round(w * sx)))
    nh = max(1, int(round(h * sy)))
    img = base.resize((nw, nh), Image.Resampling.NEAREST)
    if abs(rot_deg) > 0.1:
        img = img.rotate(rot_deg, resample=Image.Resampling.NEAREST, expand=False, center=(nw // 2, int(nh * 0.85)))

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ox = (w - nw) // 2 + int(round(dx))
    oy = (h - nh) + int(round(dy))
    out.paste(img, (ox, oy), img)

    arr = np.array(out)
    mask = arr[:, :, 3] > 128

    if flash_rgb is not None:
        fr, fg, fb, mix = flash_rgb
        arr[mask, 0] = np.clip(arr[mask, 0] * (1 - mix) + fr * mix, 0, 255)
        arr[mask, 1] = np.clip(arr[mask, 1] * (1 - mix) + fg * mix, 0, 255)
        arr[mask, 2] = np.clip(arr[mask, 2] * (1 - mix) + fb * mix, 0, 255)

    out = Image.fromarray(arr.astype(np.uint8), "RGBA")

    if aura_rgb is not None:
        # Animated floating pixel embers around evolved/legendary entities
        ar, ag, ab = aura_rgb
        for i in range(6):
            ang = (i / 6.0) * math.tau + frame_idx * 0.65
            px_x = int(w * 0.5 + math.cos(ang) * (w * 0.34))
            px_y = int(h * 0.52 + math.sin(ang) * (h * 0.30) - (frame_idx % 3))
            if 1 <= px_x < w - 1 and 1 <= px_y < h - 1:
                out.putpixel((px_x, px_y), (ar, ag, ab, 230))
                if i % 2 == 0:
                    out.putpixel((px_x, px_y - 1), (255, 224, 138, 220))

    return out


def build_enemy_sheet(base_frame: Image.Image, is_boss=False) -> Image.Image:
    """Build 6-frame x 3-row spritesheet (0: idle, 1: attack lunge + fire, 2: hurt flash)."""
    fw, fh = base_frame.size
    sheet = Image.new("RGBA", (fw * 6, fh * 3), (0, 0, 0, 0))

    # Row 0: Idle breathing / menacing hover
    for f in range(6):
        s = math.sin(f * math.tau / 6.0)
        dy = int(round(s * (2.5 if is_boss else 1.2)))
        sy = 1.0 + s * 0.035
        sx = 1.0 - s * 0.02
        tile = deform_frame(base_frame, dx=0, dy=dy, sx=sx, sy=sy, aura_rgb=(240, 120, 50) if is_boss else None, frame_idx=f)
        sheet.paste(tile, (f * fw, 0))

    # Row 1: Attack windup -> explosive lunge left -> recover
    atk_seq = [
        (4, 0, 0.96, 1.04, -4.0, None),
        (7, -2, 0.94, 1.06, -8.0, (240, 120, 50, 0.25)),
        (-10 if not is_boss else -14, 1, 1.08, 0.95, 7.0, (255, 168, 76, 0.35)),
        (-12 if not is_boss else -16, 2, 1.10, 0.94, 9.0, (240, 120, 50, 0.2)),
        (-5, 0, 1.02, 0.98, 3.0, None),
        (0, 0, 1.0, 1.0, 0.0, None),
    ]
    for f, (dx, dy, sx, sy, rot, fl) in enumerate(atk_seq):
        tile = deform_frame(base_frame, dx=dx, dy=dy, sx=sx, sy=sy, rot_deg=rot, flash_rgb=fl, frame_idx=f)
        sheet.paste(tile, (f * fw, fh))

    # Row 2: Hurt stagger & blood-ember flash
    hurt_seq = [
        (4, -2, 0.95, 1.05, -6.0, (255, 224, 138, 0.72)),
        (7, -1, 0.92, 1.06, -10.0, (217, 87, 99, 0.60)),
        (5, 0, 0.96, 1.02, -5.0, (217, 87, 99, 0.35)),
        (2, 0, 0.99, 1.0, -2.0, None),
        (0, 0, 1.0, 1.0, 0.0, None),
        (0, 0, 1.0, 1.0, 0.0, None),
    ]
    for f, (dx, dy, sx, sy, rot, fl) in enumerate(hurt_seq):
        tile = deform_frame(base_frame, dx=dx, dy=dy, sx=sx, sy=sy, rot_deg=rot, flash_rgb=fl, frame_idx=f)
        sheet.paste(tile, (f * fw, fh * 2))

    return sheet


def build_hero_tier_sheet(base_frame: Image.Image, tier: int) -> Image.Image:
    """Build 6-frame x 5-row HD pixel-art hero spritesheet (idle, walk, attack, forge_strike, victory)."""
    fw, fh = base_frame.size
    sheet = Image.new("RGBA", (fw * 6, fh * 5), (0, 0, 0, 0))
    aura = (240, 120, 50) if tier >= 5 else ((164, 120, 212) if tier == 4 else None)

    # Row 0: Idle breathing
    for f in range(6):
        s = math.sin(f * math.tau / 6.0)
        tile = deform_frame(base_frame, dy=int(round(s * 1.0)), sx=1.0 - s * 0.02, sy=1.0 + s * 0.03, aura_rgb=aura, frame_idx=f)
        sheet.paste(tile, (f * fw, 0))

    # Row 1: Walk heroic stride
    for f in range(6):
        s = math.sin(f * math.tau / 6.0)
        tile = deform_frame(base_frame, dx=int(round(s * 2)), dy=-abs(int(round(s * 3))), sx=1.02, sy=0.98 + abs(s) * 0.04, rot_deg=-4.0 - s * 3.0, aura_rgb=aura, frame_idx=f)
        sheet.paste(tile, (f * fw, fh))

    # Row 2: Attack cleave lunge RIGHT
    atk_seq = [
        (-5, -1, 0.96, 1.04, 8.0, None),
        (-8, -3, 0.94, 1.06, 14.0, (255, 200, 120, 0.2)),
        (10, 1, 1.10, 0.94, -12.0, (255, 224, 138, 0.35)),
        (12, 2, 1.08, 0.95, -14.0, (240, 120, 50, 0.22)),
        (5, 0, 1.02, 0.99, -5.0, None),
        (0, 0, 1.0, 1.0, 0.0, None),
    ]
    for f, (dx, dy, sx, sy, rot, fl) in enumerate(atk_seq):
        tile = deform_frame(base_frame, dx=dx, dy=dy, sx=sx, sy=sy, rot_deg=rot, flash_rgb=fl, aura_rgb=aura, frame_idx=f)
        sheet.paste(tile, (f * fw, fh * 2))

    # Row 3: Forge Strike (rise & slam)
    forge_seq = [
        (-2, -2, 0.96, 1.06, 10.0, None),
        (-3, -5, 0.94, 1.10, 16.0, (255, 224, 138, 0.2)),
        (0, -6, 0.95, 1.10, 14.0, (255, 224, 138, 0.3)),
        (7, 3, 1.12, 0.90, -14.0, (240, 120, 50, 0.45)),
        (6, 2, 1.08, 0.93, -10.0, None),
        (1, 0, 1.0, 1.0, 0.0, None),
    ]
    for f, (dx, dy, sx, sy, rot, fl) in enumerate(forge_seq):
        tile = deform_frame(base_frame, dx=dx, dy=dy, sx=sx, sy=sy, rot_deg=rot, flash_rgb=fl, aura_rgb=aura, frame_idx=f)
        sheet.paste(tile, (f * fw, fh * 3))

    # Row 4: Victory radiant stance
    for f in range(6):
        s = math.sin(f * math.tau / 6.0)
        tile = deform_frame(base_frame, dy=-2 + int(round(s * 2)), sx=1.02, sy=1.04, flash_rgb=(255, 240, 188, 0.16 if f % 2 == 0 else 0.05), aura_rgb=(255, 200, 100), frame_idx=f)
        sheet.paste(tile, (f * fw, fh * 4))

    return sheet


def tint_evolution(img: Image.Image, evo: int) -> Image.Image:
    """Visually evolve familiar sprites across Evo I -> Evo II (richer forge heat) -> Evo III (ancient gold/ember ascension)."""
    if evo == 1:
        return img
    arr = np.array(img).astype(np.float32)
    mask = arr[:, :, 3] > 128
    if evo == 2:
        arr[mask, 0] = np.clip(arr[mask, 0] * 1.14 + 12, 0, 255)
        arr[mask, 1] = np.clip(arr[mask, 1] * 1.06, 0, 255)
        arr[mask, 2] = np.clip(arr[mask, 2] * 1.08 + 8, 0, 255)
    elif evo == 3:
        # Ancient golden-ember royal ascension
        arr[mask, 0] = np.clip(arr[mask, 0] * 1.22 + 22, 0, 255)
        arr[mask, 1] = np.clip(arr[mask, 1] * 1.16 + 14, 0, 255)
        arr[mask, 2] = np.clip(arr[mask, 2] * 0.92 + 6, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def main():
    # 1. Process Enemies & Boss Ignis-Vael
    enemies_raw = chroma_key_magenta(Image.open(find_latest("sheet_enemies_boss")))
    enemy_crops = find_horizontal_slices(enemies_raw, 5)
    enemy_specs = [
        ("enemy_ash_ghoul.png", 72, 72, False),
        ("enemy_ember_hound.png", 72, 72, False),
        ("enemy_calcinated_knight.png", 76, 76, False),
        ("enemy_slag_golem.png", 88, 88, False),
        ("boss_ignis_remnant.png", 136, 136, True),
    ]
    for crop, (fname, fw, fh, is_boss) in zip(enemy_crops, enemy_specs):
        fitted = pixel_fit(crop, fw, fh, margin=4, bottom_align=True)
        sheet = build_enemy_sheet(fitted, is_boss=is_boss)
        sheet.save(os.path.join(ENEMY_DIR, fname))

    # 2. Process 5 Original Draconic Familiars x 3 Visual Evolutions
    fams_raw = chroma_key_magenta(Image.open(find_latest("sheet_familiars")))
    fam_crops = find_horizontal_slices(fams_raw, 5)
    fam_species = ["ember_dragon", "spectral_raven", "ash_wolf", "obsidian_golem", "ember_spirit"]
    for crop, sp in zip(fam_crops, fam_species):
        for evo in (1, 2, 3):
            margin = 7 - evo * 2  # Slightly grows in stature on Evo II & III
            fitted = pixel_fit(tint_evolution(crop, evo), 56, 56, margin=max(2, margin), bottom_align=False)
            sheet = Image.new("RGBA", (56 * 6, 56), (0, 0, 0, 0))
            aura = None if evo == 1 else ((164, 120, 212) if evo == 2 else (240, 120, 50))
            for f in range(6):
                s = math.sin(f * math.tau / 6.0)
                tile = deform_frame(
                    fitted,
                    dy=int(round(s * 3.0)),
                    sx=1.0 - s * 0.03,
                    sy=1.0 + s * 0.04,
                    aura_rgb=aura,
                    frame_idx=f,
                )
                sheet.paste(tile, (f * 56, 0))
            sheet.save(os.path.join(FAM_DIR, f"fam_{sp}_e{evo}.png"))

    # 3. Process 5 Masterwork Hero Armor Tiers (Forgemaster Knight)
    hero_raw = chroma_key_magenta(Image.open(find_latest("sheet_hero_tiers")))
    hero_crops = find_horizontal_slices(hero_raw, 5)
    for idx, crop in enumerate(hero_crops):
        tier = idx + 1
        fitted = pixel_fit(crop, 80, 80, margin=4, bottom_align=True)
        sheet = build_hero_tier_sheet(fitted, tier)
        sheet.save(os.path.join(HERO_DIR, f"hero_tier_{tier}.png"))

    # 4. Process 10 Masterwork Modular Weapons, Shields & Helmets (2x5 grid)
    gear_raw = chroma_key_magenta(Image.open(find_latest("sheet_modular_gear")))
    gh = gear_raw.height
    top_weapons = find_horizontal_slices(gear_raw, 5, y_range=(0, gh // 2))
    bot_gear = find_horizontal_slices(gear_raw, 5, y_range=(gh // 2, gh))

    weapon_ids = [
        "weapon_iron_blade",
        "weapon_copper_hammer",
        "weapon_blood_axe",
        "weapon_obsidian_blade",
        "weapon_dragon_cleaver",
    ]
    bot_ids = [
        "offhand_iron_buckler",
        "offhand_copper_shield",
        "helmet_copper_horned",
        "helmet_obsidian_crown",
        "helmet_ancient_dragon",
    ]
    for crop, sid in list(zip(top_weapons, weapon_ids)) + list(zip(bot_gear, bot_ids)):
        # Save high-res crisp modular attachment sprite (48x48) AND crisp 32x32 inventory icon!
        mod_sp = pixel_fit(crop, 48, 48, margin=2, bottom_align=False)
        mod_sp.save(os.path.join(EQUIP_MOD_DIR, f"{sid}.png"))
        ic_sp = pixel_fit(crop, 32, 32, margin=2, bottom_align=False)
        ic_sp.save(os.path.join(ICON_DIR, f"{sid}.png"))

    # 5. Export a crisp composite visual inspection showcase sheet!
    showcase = Image.new("RGBA", (600, 260), (21, 20, 25, 255))
    # Row 1: Hero Tier 1, Hero Tier 3, Hero Tier 5, Boss Ignis-Vael
    h1 = Image.open(os.path.join(HERO_DIR, "hero_tier_1.png")).crop((0, 0, 80, 80))
    h3 = Image.open(os.path.join(HERO_DIR, "hero_tier_3.png")).crop((0, 0, 80, 80))
    h5 = Image.open(os.path.join(HERO_DIR, "hero_tier_5.png")).crop((0, 0, 80, 80))
    boss = Image.open(os.path.join(ENEMY_DIR, "boss_ignis_remnant.png")).crop((0, 0, 136, 136))
    showcase.alpha_composite(h1, (20, 40))
    showcase.alpha_composite(h3, (120, 40))
    showcase.alpha_composite(h5, (220, 40))
    showcase.alpha_composite(boss, (420, 10))
    # Row 2: 5 Familiars Evo 3 + 4 Enemies
    for i, sp in enumerate(fam_species):
        fm = Image.open(os.path.join(FAM_DIR, f"fam_{sp}_e3.png")).crop((0, 0, 56, 56))
        showcase.alpha_composite(fm, (16 + i * 62, 165))
    for i, fn in enumerate(["enemy_ash_ghoul.png", "enemy_ember_hound.png", "enemy_calcinated_knight.png"]):
        en = Image.open(os.path.join(ENEMY_DIR, fn)).crop((0, 0, 72, 72))
        showcase.alpha_composite(en, (350 + i * 80, 165))
    showcase.resize((showcase.width * 2, showcase.height * 2), Image.Resampling.NEAREST).save(
        "/home/antigravity/forgebound/tools/art_pipeline/preview_master_showcase.png"
    )
    print("Master pixel-art sprite processing complete! Zero magenta fringe.")


if __name__ == "__main__":
    main()
