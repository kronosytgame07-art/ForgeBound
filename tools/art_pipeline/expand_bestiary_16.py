#!/usr/bin/env python3
"""
Expand FORGEBOUND Bestiary from 5 -> 16 Unique Hand-Crafted 2D Pixel Art Monsters & Bosses!
Builds 11 brand-new enemies & bosses (all facing LEFT, 8 frames x 4 rows: walk/fly, idle, attack, hurt)
by kitbashing real high-detail pixel-art sprites, HD modular armor/weapons/wings/cloaks,
bespoke pixel weaponry (recurve fire bow, crimson cultist staff, lava crown), and FORGEBOUND palette alchemy.
"""
import math
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

ROOT = "/home/antigravity/forgebound/godot_project/assets"
ENEMY_DIR = os.path.join(ROOT, "sprites", "enemies")
FAM_DIR = os.path.join(ROOT, "sprites", "familiars")
HERO_DIR = os.path.join(ROOT, "sprites", "hero")
GEAR_DIR = os.path.join(ROOT, "sprites", "equipment_hd")

FRAMES = 8
BLACK = (16, 15, 21, 255)
EMBER = (240, 120, 50, 255)
GOLD_HI = (255, 228, 138, 255)
BLOOD = (138, 42, 54, 255)
BLOOD_HI = (224, 88, 102, 255)
ABYSS = (84, 52, 124, 255)
ABYSS_HI = (192, 148, 248, 255)
WHITE = (255, 248, 224, 255)


def load_frame0(path: str, fw: int, fh: int) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    return im.crop((0, 0, min(fw, im.width), min(fh, im.height)))


def load_gear(name: str, size: int, flip_x: bool = True, rot: float = 0.0) -> Image.Image:
    im = Image.open(os.path.join(GEAR_DIR, f"{name}.png")).convert("RGBA")
    if flip_x:
        im = ImageOps.mirror(im)
    im = im.resize((size, size), Image.Resampling.NEAREST)
    if abs(rot) > 0.5:
        im = im.rotate(rot, resample=Image.Resampling.NEAREST, expand=True)
    return im


def tint_and_contrast(img: Image.Image, rgb, strength: float, contrast: float = 1.15, sat: float = 1.1) -> Image.Image:
    out = ImageEnhance.Contrast(img).enhance(contrast)
    out = ImageEnhance.Color(out).enhance(sat)
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a > 20:
                px[x, y] = (
                    min(255, int(r * (1.0 - strength) + rgb[0] * strength)),
                    min(255, int(g * (1.0 - strength) + rgb[1] * strength)),
                    min(255, int(b * (1.0 - strength) + rgb[2] * strength)),
                    a,
                )
    return out


def add_pixel_outline(img: Image.Image, col=BLACK) -> Image.Image:
    w, h = img.size
    out = img.copy()
    px = img.load()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 180:
                        out.putpixel((x, y), col)
                        break
    return out


def add_rim_aura(img: Image.Image, rgb, alpha: int = 165) -> Image.Image:
    w, h = img.size
    out = img.copy()
    px = img.load()
    pts = []
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if px[x, y][3] == 0:
                if any(px[x + dx, y + dy][3] > 190 for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]):
                    if (x + y) % 2 == 0:
                        pts.append((x, y))
    for x, y in pts:
        out.putpixel((x, y), (rgb[0], rgb[1], rgb[2], alpha))
    return out


def paste_region_transformed(dst: Image.Image, src: Image.Image, box, pivot, dst_pos, angle_deg=0.0, sx=1.0, sy=1.0):
    x0, y0, x1, y1 = box
    part = src.crop((x0, y0, x1, y1))
    if part.getbbox() is None:
        return
    pw, ph = part.size
    canvas = Image.new("RGBA", (pw * 4, ph * 4), (0, 0, 0, 0))
    cx, cy = canvas.width // 2, canvas.height // 2
    px, py = pivot[0] - x0, pivot[1] - y0
    canvas.paste(part, (int(cx - px), int(cy - py)))
    if abs(sx - 1.0) > 0.01 or abs(sy - 1.0) > 0.01:
        nw = max(2, int(round(canvas.width * sx)))
        nh = max(2, int(round(canvas.height * sy)))
        canvas = canvas.resize((nw, nh), Image.Resampling.NEAREST)
    if abs(angle_deg) > 0.2:
        canvas = canvas.rotate(angle_deg, resample=Image.Resampling.NEAREST, expand=True)
    dx = int(round(dst_pos[0] - canvas.width / 2))
    dy = int(round(dst_pos[1] - canvas.height / 2))
    dst.alpha_composite(canvas, (dx, dy))


def tint_flash(img: Image.Image, rgb, strength: float) -> Image.Image:
    return tint_and_contrast(img, rgb, strength, contrast=1.0, sat=1.0)


def draw_recurve_fire_bow() -> Image.Image:
    im = Image.new("RGBA", (34, 46), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Dark copper-steel recurve bow facing LEFT
    d.arc([6, 4, 28, 42], start=95, end=265, fill=(166, 94, 55, 255), width=3)
    d.arc([8, 6, 26, 40], start=105, end=255, fill=(212, 166, 102, 255), width=1)
    # Bowstring
    d.line([(17, 6), (22, 23), (17, 40)], fill=(212, 208, 200, 220), width=1)
    # Blazing fire arrow nocked & pointing LEFT!
    d.line([(3, 23), (23, 23)], fill=(212, 208, 200, 255), width=2)
    d.polygon([(0, 23), (7, 19), (7, 27)], fill=EMBER)
    d.polygon([(2, 23), (6, 21), (6, 25)], fill=GOLD_HI)
    return add_pixel_outline(im)


def draw_crimson_staff() -> Image.Image:
    im = Image.new("RGBA", (26, 56), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(13, 14), (13, 52)], fill=(70, 62, 74, 255), width=3)
    d.line([(12, 16), (12, 50)], fill=(140, 130, 144, 255), width=1)
    # Gothic crescent prongs + glowing crimson ruby orb
    d.arc([4, 2, 22, 20], start=20, end=160, fill=(197, 163, 92, 255), width=2)
    d.ellipse([7, 4, 19, 16], fill=BLOOD)
    d.ellipse([9, 6, 17, 14], fill=BLOOD_HI)
    d.ellipse([11, 7, 14, 10], fill=WHITE)
    return add_pixel_outline(im)


def build_enemy_sheet(base_frame: Image.Image, anim_kind: str) -> Image.Image:
    """Create 8-frame x 4-row enemy spritesheet:
    Row 0: Walk / Gallop / Wing-Flap Approach
    Row 1: Combat Idle (breathing / continuous wingbeats / floating hover)
    Row 2: Attack (lunge / bow draw / staff raise / boss cleave)
    Row 3: Hurt recoil + hit flash
    """
    fw, fh = base_frame.size
    sheet = Image.new("RGBA", (fw * FRAMES, fh * 4), (0, 0, 0, 0))

    for f in range(FRAMES):
        t = f / float(FRAMES)
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)

        # --- ROW 0: WALK / FLY / GALLOP ---
        walk = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        if anim_kind == "winged":
            flap = s * 32.0
            bob = -c * 4.0
            # Wings region (upper right half since facing LEFT)
            paste_region_transformed(walk, base_frame, (int(fw * 0.36), 0, fw, int(fh * 0.64)), (int(fw * 0.56), int(fh * 0.44)), (int(fw * 0.56), int(fh * 0.44 + bob)), angle_deg=flap, sy=1.0 - max(0, s) * 0.16)
            # Head & body (left & lower half)
            paste_region_transformed(walk, base_frame, (0, int(fh * 0.10), int(fw * 0.62), fh), (int(fw * 0.42), int(fh * 0.54)), (int(fw * 0.42), int(fh * 0.54 + bob * 0.7)), angle_deg=-s * 4.0)
            paste_region_transformed(walk, base_frame, (int(fw * 0.56), int(fh * 0.58), fw, fh), (int(fw * 0.66), int(fh * 0.72)), (int(fw * 0.66), int(fh * 0.72 + bob * 0.4)), angle_deg=s * 7.0)
        elif anim_kind == "hover":
            bob = math.sin(t * math.tau) * 4.5
            paste_region_transformed(walk, base_frame, (0, 0, fw, fh), (fw // 2, fh // 2), (fw // 2, fh // 2 + bob), angle_deg=s * 5.0)
        elif anim_kind == "quadruped":
            wy = int(fh * 0.58)
            bob = -abs(s) * 3.0
            paste_region_transformed(walk, base_frame, (0, wy, fw // 2, fh), (fw // 3, wy + 2), (fw // 3, wy + 2 + bob), angle_deg=s * 28.0)
            paste_region_transformed(walk, base_frame, (fw // 2, wy, fw, fh), (int(fw * 0.68), wy + 2), (int(fw * 0.68), wy + 2 + bob), angle_deg=-s * 28.0)
            paste_region_transformed(walk, base_frame, (0, 0, fw, wy + 4), (fw // 2, wy - 6), (fw // 2, wy - 6 + bob), angle_deg=s * 6.0)
        else:
            # Bipedal alternating leg walk!
            wy = int(fh * 0.64)
            mx = fw // 2
            bob = -abs(s) * 2.8
            paste_region_transformed(walk, base_frame, (0, wy - 3, mx + 2, fh), (mx - 6, wy), (mx - 6, wy + bob), angle_deg=s * 22.0)
            paste_region_transformed(walk, base_frame, (mx - 2, wy - 3, fw, fh), (mx + 6, wy), (mx + 6, wy + bob), angle_deg=-s * 22.0)
            paste_region_transformed(walk, base_frame, (0, 0, fw, wy + 3), (mx, wy), (mx, wy + bob), angle_deg=3.5 + s * 3.5)
        sheet.paste(walk, (f * fw, 0))

        # --- ROW 1: COMBAT IDLE ---
        idle = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        if anim_kind == "winged":
            flap = s * 28.0
            bob = -c * 3.5
            paste_region_transformed(idle, base_frame, (int(fw * 0.36), 0, fw, int(fh * 0.64)), (int(fw * 0.56), int(fh * 0.44)), (int(fw * 0.56), int(fh * 0.44 + bob)), angle_deg=flap, sy=1.0 - max(0, s) * 0.14)
            paste_region_transformed(idle, base_frame, (0, int(fh * 0.10), int(fw * 0.62), fh), (int(fw * 0.42), int(fh * 0.54)), (int(fw * 0.42), int(fh * 0.54 + bob * 0.6)), angle_deg=-s * 3.0)
            paste_region_transformed(idle, base_frame, (int(fw * 0.56), int(fh * 0.58), fw, fh), (int(fw * 0.66), int(fh * 0.72)), (int(fw * 0.66), int(fh * 0.72 + bob * 0.4)), angle_deg=s * 5.0)
        elif anim_kind == "hover":
            paste_region_transformed(idle, base_frame, (0, 0, fw, fh), (fw // 2, fh // 2), (fw // 2, fh // 2 + s * 3.5), angle_deg=c * 3.5)
        else:
            paste_region_transformed(idle, base_frame, (0, 0, fw, fh), (fw // 2, fh - 4), (fw // 2, fh - 4), sx=1.0 - s * 0.025, sy=1.0 + s * 0.035)
        sheet.paste(idle, (f * fw, fh))

        # --- ROW 2: ATTACK ---
        atk = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        aseq = [(4, 0, -6), (8, -2, -10), (-11, 1, 9), (-14, 2, 12), (-9, 1, 7), (-4, 0, 3), (0, 0, 0), (0, 0, 0)]
        dx, dy, rot = aseq[f]
        paste_region_transformed(atk, base_frame, (0, 0, fw, fh), (fw // 2, fh - 4), (fw // 2 + dx, fh - 4 + dy), angle_deg=rot)
        if f in (2, 3):
            atk = tint_flash(atk, (255, 174, 82), 0.28)
        sheet.paste(atk, (f * fw, fh * 2))

        # --- ROW 3: HURT ---
        hurt = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        hdx = [5, 8, 5, 2, 1, 0, 0, 0][f]
        hrot = [-8, -11, -6, -2, 0, 0, 0, 0][f]
        paste_region_transformed(hurt, base_frame, (0, 0, fw, fh), (fw // 2, fh - 4), (fw // 2 + hdx, fh - 4), angle_deg=hrot)
        if f in (0, 1):
            hurt = tint_flash(hurt, (255, 240, 220), 0.42)
        sheet.paste(hurt, (f * fw, fh * 3))

    return sheet


def make_all_new_enemies():
    # Base references already extracted in clean crisp pixel art
    ghoul0 = load_frame0(os.path.join(ENEMY_DIR, "enemy_ash_ghoul.png"), 72, 72)
    knight0 = load_frame0(os.path.join(ENEMY_DIR, "enemy_calcinated_knight.png"), 76, 76)
    golem0 = load_frame0(os.path.join(ENEMY_DIR, "enemy_slag_golem.png"), 88, 88)
    dragon_fam0 = ImageOps.mirror(load_frame0(os.path.join(FAM_DIR, "fam_ember_dragon_e2.png"), 56, 56))
    raven_fam0 = ImageOps.mirror(load_frame0(os.path.join(FAM_DIR, "fam_spectral_raven_e2.png"), 56, 56))
    wolf_fam0 = ImageOps.mirror(load_frame0(os.path.join(FAM_DIR, "fam_ash_wolf_e3.png"), 56, 56))
    spirit_fam0 = ImageOps.mirror(load_frame0(os.path.join(FAM_DIR, "fam_ember_spirit_e2.png"), 56, 56))
    body3 = ImageOps.mirror(Image.open(os.path.join(HERO_DIR, "hero_body_3.png")).convert("RGBA"))
    body4 = ImageOps.mirror(Image.open(os.path.join(HERO_DIR, "hero_body_4.png")).convert("RGBA"))
    body5 = ImageOps.mirror(Image.open(os.path.join(HERO_DIR, "hero_body_5.png")).convert("RGBA"))

    created = []

    # 1. enemy_ash_archer (72x72, Ranged Skeletal Fire Archer — crisp skull + recurve fire bow!)
    c = Image.new("RGBA", (72, 72), (0, 0, 0, 0))
    body = tint_and_contrast(ghoul0, (195, 142, 96), 0.24, 1.18)
    c.alpha_composite(load_gear("acc_ash_cloak", 48, True), (22, 16))
    c.alpha_composite(body, (8, 2))
    c.alpha_composite(draw_recurve_fire_bow(), (5, 16))
    build_enemy_sheet(add_rim_aura(c, (240, 120, 50), 120), "biped").save(os.path.join(ENEMY_DIR, "enemy_ash_archer.png"))
    created.append(("enemy_ash_archer", 72, 72, c))

    # 2. enemy_blood_cultist (76x76, Gothic Crimson Dark Mage — Ranged Blood Orbs)
    c = Image.new("RGBA", (76, 76), (0, 0, 0, 0))
    cloak = tint_and_contrast(load_gear("acc_ash_cloak", 58, True), (150, 32, 46), 0.55, 1.2)
    b_cult = tint_and_contrast(body3.resize((68, 68), Image.Resampling.NEAREST), (138, 36, 48), 0.42, 1.2)
    c.alpha_composite(cloak, (20, 14))
    c.alpha_composite(b_cult, (8, 8))
    c.alpha_composite(tint_and_contrast(load_gear("helmet_ash_hood", 26, True), (156, 36, 48), 0.52), (28, 6))
    c.alpha_composite(draw_crimson_staff(), (2, 14))
    build_enemy_sheet(add_rim_aura(c, (224, 88, 102), 140), "biped").save(os.path.join(ENEMY_DIR, "enemy_blood_cultist.png"))
    created.append(("enemy_blood_cultist", 76, 76, c))

    # 3. enemy_cinder_wyvern (84x84, Flying Winged Crimson Drake — Airborne Ranged Fireballs!)
    c = Image.new("RGBA", (84, 84), (0, 0, 0, 0))
    wyv = dragon_fam0.resize((78, 78), Image.Resampling.NEAREST)
    wyv = tint_and_contrast(wyv, (168, 42, 46), 0.36, 1.24, 1.2)
    c.alpha_composite(wyv, (3, 3))
    build_enemy_sheet(add_rim_aura(c, (240, 120, 50), 150), "winged").save(os.path.join(ENEMY_DIR, "enemy_cinder_wyvern.png"))
    created.append(("enemy_cinder_wyvern", 84, 84, c))

    # 4. enemy_abyssal_raven (76x76, Giant Abyssal Plague Bird — Airborne Swoop & Shadow Blades!)
    c = Image.new("RGBA", (76, 76), (0, 0, 0, 0))
    rv = raven_fam0.resize((70, 70), Image.Resampling.NEAREST)
    rv = tint_and_contrast(rv, (108, 62, 168), 0.34, 1.24, 1.2)
    c.alpha_composite(rv, (3, 3))
    build_enemy_sheet(add_rim_aura(c, (192, 148, 248), 160), "winged").save(os.path.join(ENEMY_DIR, "enemy_abyssal_raven.png"))
    created.append(("enemy_abyssal_raven", 76, 76, c))

    # 5. enemy_ember_wraith (76x76, Floating Hooded Flame Wraith — Airborne Homing Orbs!)
    c = Image.new("RGBA", (76, 76), (0, 0, 0, 0))
    sp = spirit_fam0.resize((66, 66), Image.Resampling.NEAREST)
    sp = tint_and_contrast(sp, (130, 62, 190), 0.44, 1.25)
    c.alpha_composite(load_gear("acc_soul_chains", 62, True), (7, 8))
    c.alpha_composite(sp, (5, 5))
    c.alpha_composite(tint_and_contrast(load_gear("helmet_obsidian_crown", 24, True), (185, 143, 240), 0.35), (26, 5))
    build_enemy_sheet(add_rim_aura(c, (192, 148, 248), 165), "hover").save(os.path.join(ENEMY_DIR, "enemy_ember_wraith.png"))
    created.append(("enemy_ember_wraith", 76, 76, c))

    # 6. enemy_fenrir_alpha (80x80, Huge Horned Volcanic Dire Wolf — Fast Pouncing Melee!)
    c = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
    wf = wolf_fam0.resize((76, 76), Image.Resampling.NEAREST)
    wf = tint_and_contrast(wf, (150, 44, 46), 0.34, 1.26, 1.2)
    c.alpha_composite(wf, (2, 4))
    build_enemy_sheet(add_rim_aura(c, (240, 120, 50), 150), "quadruped").save(os.path.join(ENEMY_DIR, "enemy_fenrir_alpha.png"))
    created.append(("enemy_fenrir_alpha", 80, 80, c))

    # 7. enemy_obsidian_sentinel (84x84, Towering Obsidian Armored Knight + Abyssal Blade & Aegis!)
    c = Image.new("RGBA", (84, 84), (0, 0, 0, 0))
    b4 = tint_and_contrast(body4.resize((76, 76), Image.Resampling.NEAREST), (90, 58, 138), 0.32, 1.22)
    c.alpha_composite(load_gear("acc_soul_chains", 64, True), (16, 12))
    c.alpha_composite(b4, (6, 8))
    c.alpha_composite(load_gear("helmet_obsidian_crown", 28, True), (29, 4))
    c.alpha_composite(load_gear("weapon_obsidian_blade", 50, True, rot=22), (-4, 18))
    c.alpha_composite(load_gear("offhand_draconic_aegis", 32, True), (44, 34))
    build_enemy_sheet(add_rim_aura(c, (192, 148, 248), 155), "biped").save(os.path.join(ENEMY_DIR, "enemy_obsidian_sentinel.png"))
    created.append(("enemy_obsidian_sentinel", 84, 84, c))

    # 8. enemy_blood_berserker (84x84, Hulking Crimson Champion wielding Giant Blood Axe!)
    c = Image.new("RGBA", (84, 84), (0, 0, 0, 0))
    k_br = tint_and_contrast(knight0.resize((78, 78), Image.Resampling.NEAREST), (165, 38, 46), 0.36, 1.22)
    c.alpha_composite(tint_and_contrast(load_gear("acc_ash_cloak", 58, True), (138, 32, 42), 0.55), (26, 14))
    c.alpha_composite(k_br, (5, 6))
    c.alpha_composite(load_gear("helmet_copper_horned", 28, True), (26, 4))
    c.alpha_composite(load_gear("weapon_blood_axe", 52, True, rot=18), (-6, 16))
    build_enemy_sheet(add_rim_aura(c, (224, 88, 102), 145), "biped").save(os.path.join(ENEMY_DIR, "enemy_blood_berserker.png"))
    created.append(("enemy_blood_berserker", 84, 84, c))

    # 9. BOSS: boss_malakor (124x124, Seigneur Malakor le Parjure — Winged Fallen Paladin King!)
    c = Image.new("RGBA", (124, 124), (0, 0, 0, 0))
    wings = tint_and_contrast(load_gear("acc_draconic_wings", 104, True), (160, 36, 48), 0.42, 1.25)
    b5 = tint_and_contrast(body5.resize((104, 104), Image.Resampling.NEAREST), (140, 34, 48), 0.38, 1.26)
    c.alpha_composite(wings, (16, 6))
    c.alpha_composite(b5, (14, 20))
    c.alpha_composite(tint_and_contrast(load_gear("helmet_ancient_dragon", 38, True), (185, 42, 52), 0.36), (44, 10))
    c.alpha_composite(load_gear("weapon_dragon_cleaver", 72, True, rot=24), (-4, 28))
    c.alpha_composite(load_gear("offhand_draconic_aegis", 42, True), (72, 54))
    build_enemy_sheet(add_rim_aura(c, (240, 120, 50), 195), "winged").save(os.path.join(ENEMY_DIR, "boss_malakor.png"))
    created.append(("boss_malakor", 124, 124, c))

    # 10. BOSS: boss_pyroclast (124x124, Pyroclaste, Titan de Magma — Towering Molten Colossus!)
    c = Image.new("RGBA", (124, 124), (0, 0, 0, 0))
    c.alpha_composite(tint_and_contrast(load_gear("acc_rune_halo", 92, True), (240, 120, 50), 0.55, 1.25), (16, 4))
    gol = golem0.resize((112, 112), Image.Resampling.NEAREST)
    gol = tint_and_contrast(gol, (235, 96, 38), 0.36, 1.32, 1.30)
    c.alpha_composite(gol, (6, 12))
    c.alpha_composite(tint_and_contrast(load_gear("helmet_copper_horned", 38, True), (245, 138, 52), 0.45, 1.25), (43, 4))
    build_enemy_sheet(add_rim_aura(c, (255, 198, 104), 195), "biped").save(os.path.join(ENEMY_DIR, "boss_pyroclast.png"))
    created.append(("boss_pyroclast", 124, 124, c))

    # 11. BOSS: boss_vorthax (124x124, Vorthax, Archimage Abyssal — Floating Elder Rune Dragon-Lich!)
    c = Image.new("RGBA", (124, 124), (0, 0, 0, 0))
    c.alpha_composite(load_gear("acc_rune_halo", 78, True), (24, 4))
    c.alpha_composite(load_gear("acc_soul_chains", 96, True), (14, 18))
    b4_boss = tint_and_contrast(body4.resize((98, 98), Image.Resampling.NEAREST), (112, 60, 188), 0.44, 1.28)
    c.alpha_composite(b4_boss, (16, 20))
    c.alpha_composite(load_gear("helmet_obsidian_crown", 36, True), (46, 12))
    c.alpha_composite(load_gear("offhand_abyssal_tome", 40, True), (8, 36))
    c.alpha_composite(draw_crimson_staff().resize((34, 72), Image.Resampling.NEAREST), (82, 30))
    build_enemy_sheet(add_rim_aura(c, (192, 148, 248), 205), "hover").save(os.path.join(ENEMY_DIR, "boss_vorthax.png"))
    created.append(("boss_vorthax", 124, 124, c))

    # Build a crisp contact preview sheet of all 11 brand-new enemies & bosses!
    prev = Image.new("RGBA", (720, 340), (21, 20, 25, 255))
    pd = ImageDraw.Draw(prev)
    # Row 1: 8 normal/elite monsters
    for idx in range(8):
        name, fw, fh, img = created[idx]
        bx = 10 + idx * 88
        pd.rectangle([bx, 12, bx + 84, 100], fill=(32, 28, 42, 255), outline=(166, 94, 55, 255))
        sc = img.resize((80, 80), Image.Resampling.NEAREST)
        prev.alpha_composite(sc, (bx + 2, 14))
    # Row 2: 3 massive new Bosses + existing Boss Ignis-Vael for scale comparison!
    ignis0 = load_frame0(os.path.join(ENEMY_DIR, "boss_ignis_remnant.png"), 136, 136)
    bosses = [created[8][3], created[9][3], created[10][3], ignis0]
    for bi, bimg in enumerate(bosses):
        bx = 24 + bi * 172
        pd.rectangle([bx, 126, bx + 156, 290], fill=(34, 24, 34, 255), outline=(229, 201, 130, 255))
        sc = bimg.resize((148, 148), Image.Resampling.NEAREST)
        prev.alpha_composite(sc, (bx + 4, 132))
    out_prev = "/home/antigravity/forgebound/tools/art_pipeline/preview_bestiary_16.png"
    prev.save(out_prev)
    print(f"Created 11 new animated 8x4 monsters & bosses! Preview: {out_prev}")


if __name__ == "__main__":
    make_all_new_enemies()
