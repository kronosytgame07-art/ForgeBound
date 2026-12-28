"""Generate genuine articulated 8-frame pixel-art motion spritesheets:
- Hero Bodies (hero_body_1..5_anim.png): 84x84 x 8f x 3 rows (idle breathing, REAL alternating-leg walk stride, attack lunge)
- Familiars (fam_<species>_e1..3.png): 56x56 x 8f x 2 rows (Row 0: REAL wing-flapping / galloping / orbiting fists, Row 1: attack flare)
- Enemies & Boss Ignis-Vael: 8f x 4 rows (0: REAL walking/wing-flapping march, 1: combat idle, 2: attack, 3: hurt flash)
"""
import math
import os
import numpy as np
from PIL import Image

SPRITE_ROOT = "/home/antigravity/forgebound/godot_project/assets/sprites"
HERO_DIR = os.path.join(SPRITE_ROOT, "hero")
FAM_DIR = os.path.join(SPRITE_ROOT, "familiars")
ENEMY_DIR = os.path.join(SPRITE_ROOT, "enemies")

FRAMES = 8


def paste_region_transformed(canvas: Image.Image, src: Image.Image, box, pivot_in_src, dst_pivot, angle_deg=0.0, sx=1.0, sy=1.0):
    """Crop an anatomical region from src, scale/rotate around pivot_in_src with NEAREST pixels, and paste at dst_pivot."""
    x0, y0, x1, y1 = box
    crop = src.crop((x0, y0, x1, y1))
    cw, ch = crop.size
    if cw <= 0 or ch <= 0:
        return
    # Local pivot inside crop
    px_l = pivot_in_src[0] - x0
    py_l = pivot_in_src[1] - y0
    # Pad around pivot so rotation never clips
    pad = max(cw, ch)
    big = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
    big.paste(crop, (int(round(pad - px_l)), int(round(pad - py_l))), crop)
    if abs(sx - 1.0) > 0.01 or abs(sy - 1.0) > 0.01:
        nw = max(1, int(round(big.width * sx)))
        nh = max(1, int(round(big.height * sy)))
        scaled = big.resize((nw, nh), Image.Resampling.NEAREST)
        big2 = Image.new("RGBA", big.size, (0, 0, 0, 0))
        big2.paste(scaled, ((big.width - nw) // 2, (big.height - nh) // 2), scaled)
        big = big2
    if abs(angle_deg) > 0.2:
        big = big.rotate(angle_deg, resample=Image.Resampling.NEAREST, expand=False, center=(pad, pad))
    canvas.alpha_composite(big, (int(round(dst_pivot[0] - pad)), int(round(dst_pivot[1] - pad))))


def tint_flash(img: Image.Image, rgb, mix: float) -> Image.Image:
    arr = np.array(img).astype(np.float32)
    mask = arr[:, :, 3] > 100
    arr[mask, 0] = np.clip(arr[mask, 0] * (1 - mix) + rgb[0] * mix, 0, 255)
    arr[mask, 1] = np.clip(arr[mask, 1] * (1 - mix) + rgb[1] * mix, 0, 255)
    arr[mask, 2] = np.clip(arr[mask, 2] * (1 - mix) + rgb[2] * mix, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def build_articulated_hero_body_sheet(base_img: Image.Image) -> Image.Image:
    """Split 84x84 hero body into Upper Torso + Left Leg + Right Leg for authentic walking stride & combat stance!"""
    w, h = base_img.size  # 84x84
    sheet = Image.new("RGBA", (w * FRAMES, h * 3), (0, 0, 0, 0))

    # Anatomical split coordinates inside 84x84
    waist_y = 51
    mid_x = 42

    for f in range(FRAMES):
        t = f / float(FRAMES)
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)

        # --- ROW 0: IDLE (breathing torso + subtle knee weight shift) ---
        idle = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        paste_region_transformed(idle, base_img, (0, waist_y - 2, mid_x, h), (34, waist_y), (34, waist_y), angle_deg=0)
        paste_region_transformed(idle, base_img, (mid_x, waist_y - 2, w, h), (50, waist_y), (50, waist_y), angle_deg=0)
        paste_region_transformed(idle, base_img, (0, 0, w, waist_y + 2), (42, waist_y), (42, waist_y + s * 1.4), angle_deg=s * 1.2)
        sheet.paste(idle, (f * w, 0))

        # --- ROW 1: WALK (REAL alternating stepping legs + bobbing leaning torso!) ---
        walk = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        bob = -abs(s) * 3.2
        l_ang = s * 24.0   # Back/left leg swings forward & back
        r_ang = -s * 24.0  # Front/right leg swings opposite
        l_lift = max(0.0, c) * 4.0
        r_lift = max(0.0, -c) * 4.0
        # Draw rear leg first, then front leg, then leaning torso on top
        paste_region_transformed(walk, base_img, (0, waist_y - 3, mid_x + 2, h), (36, waist_y), (36 + s * 2.5, waist_y + bob - l_lift), angle_deg=l_ang)
        paste_region_transformed(walk, base_img, (mid_x - 2, waist_y - 3, w, h), (48, waist_y), (48 - s * 2.5, waist_y + bob - r_lift), angle_deg=r_ang)
        paste_region_transformed(walk, base_img, (0, 0, w, waist_y + 3), (42, waist_y), (43, waist_y + bob), angle_deg=-5.0 - s * 3.0)
        sheet.paste(walk, (f * w, h))

        # --- ROW 2: ATTACK LUNGE (windup crouch -> planted forward cleave lunge -> recovery) ---
        atk = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        seq = [
            (-4, 1, 10, -10, 6),
            (-7, 2, 16, -16, 11),
            (6, -1, -22, 26, -14),
            (11, 1, -28, 30, -18),
            (10, 2, -24, 24, -14),
            (6, 1, -14, 14, -8),
            (2, 0, -5, 5, -3),
            (0, 0, 0, 0, 0),
        ]
        dx, dy, la, ra, ta = seq[f]
        paste_region_transformed(atk, base_img, (0, waist_y - 3, mid_x + 2, h), (36, waist_y), (36 + dx * 0.6, waist_y + dy), angle_deg=la)
        paste_region_transformed(atk, base_img, (mid_x - 2, waist_y - 3, w, h), (48, waist_y), (48 + dx, waist_y + dy), angle_deg=ra)
        paste_region_transformed(atk, base_img, (0, 0, w, waist_y + 3), (42, waist_y), (42 + dx, waist_y + dy), angle_deg=ta)
        sheet.paste(atk, (f * w, h * 2))

    return sheet


def build_articulated_familiar_sheet(base_frame: Image.Image, species: str, evo: int) -> Image.Image:
    """Create 8-frame x 2-row spritesheet (Row 0: REAL wingbeats/gallop/floating fists, Row 1: attack flare)."""
    fw, fh = base_frame.size  # 56x56
    sheet = Image.new("RGBA", (fw * FRAMES, fh * 2), (0, 0, 0, 0))
    aura_rgb = None if evo == 1 else ((185, 143, 240) if evo == 2 else (255, 200, 96))

    for row in range(2):
        is_atk = (row == 1)
        for f in range(FRAMES):
            t = f / float(FRAMES)
            s = math.sin(t * math.tau)
            c = math.cos(t * math.tau)
            tile = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))

            if species == "ember_dragon":
                # REAL DRAGON WING FLAP! Left/top wings (x=0..30, y=0..34) articulate dramatically around shoulder (27, 25)
                flap = (s * 34.0) if not is_atk else (28.0 if f in (1, 2) else -32.0 if f in (3, 4) else s * 16.0)
                lift = -c * 3.5 + (-3 if is_atk and f in (2, 3) else 0)
                # Animated rear/main wing
                paste_region_transformed(tile, base_frame, (0, 0, 31, 35), (26, 26), (26, 26 + lift), angle_deg=flap, sy=1.0 - abs(s) * 0.14)
                # Body, tail, legs & head
                paste_region_transformed(tile, base_frame, (0, 32, fw, fh), (28, 36), (28, 36 + lift), angle_deg=s * 4.0)
                paste_region_transformed(tile, base_frame, (24, 0, fw, fh), (29, 28), (29 + (4 if is_atk and f in (3, 4) else 0), 28 + lift), angle_deg=(-8.0 if is_atk and f in (3, 4) else -s * 4.0))

            elif species == "spectral_raven":
                # REAL BIRD WINGBEATS! Huge dramatic feather wing sweeps
                flap = s * 38.0 if not is_atk else (-34.0 if f in (2, 3, 4) else 26.0)
                lift = -c * 4.5
                # Rear & upper wings
                paste_region_transformed(tile, base_frame, (0, 0, 34, 34), (27, 27), (27, 27 + lift), angle_deg=flap, sy=1.0 - max(0, s) * 0.22)
                # Body, beak & tail feathers
                paste_region_transformed(tile, base_frame, (22, 16, fw, fh), (30, 30), (30 + (5 if is_atk and f in (3, 4) else 0), 30 + lift), angle_deg=(-12.0 if is_atk and f in (3, 4) else s * 5.0))
                paste_region_transformed(tile, base_frame, (0, 30, 30, fh), (26, 33), (26, 33 + lift), angle_deg=-s * 8.0)

            elif species == "ash_wolf":
                # REAL 4-LEGGED WOLF GALLOP! Front & hind legs cycle briskly
                gallop = s * 28.0
                bob = -abs(s) * 3.0
                lunge_x = 6 if (is_atk and f in (2, 3, 4)) else 0
                # Hind legs
                paste_region_transformed(tile, base_frame, (0, 31, 28, fh), (20, 33), (20 + lunge_x, 33 + bob), angle_deg=gallop)
                # Front legs
                paste_region_transformed(tile, base_frame, (28, 31, fw, fh), (36, 33), (36 + lunge_x, 33 + bob), angle_deg=-gallop)
                # Torso, flaming mane & head
                paste_region_transformed(tile, base_frame, (0, 0, fw, 35), (28, 30), (28 + lunge_x, 30 + bob), angle_deg=-s * 5.5 + (-8 if lunge_x else 0))

            elif species == "obsidian_golem":
                # FLOATING DETACHED ROCK FISTS pumping & slamming!
                hover = s * 3.0
                l_punch = 7 if (is_atk and f in (3, 4)) else 0
                paste_region_transformed(tile, base_frame, (0, 16, 18, fh), (12, 30), (12 + l_punch, 30 + c * 4.0), angle_deg=s * 12.0)
                paste_region_transformed(tile, base_frame, (38, 16, fw, fh), (44, 30), (44 + l_punch, 30 - c * 4.0), angle_deg=-s * 12.0)
                paste_region_transformed(tile, base_frame, (15, 0, 41, fh), (28, 28), (28, 28 + hover), angle_deg=s * 3.0)

            else:
                # EMBER SPIRIT: Swirling flame dance + pulsing flare
                swirl = s * 10.0
                scale_p = 1.0 + (0.14 if is_atk and f in (2, 3, 4) else s * 0.06)
                paste_region_transformed(tile, base_frame, (0, 0, fw, fh), (28, 28), (28, 28 + c * 3.5), angle_deg=swirl, sx=scale_p, sy=1.0 + c * 0.08)

            if is_atk and f in (2, 3, 4):
                tile = tint_flash(tile, (255, 224, 138), 0.25)

            if aura_rgb:
                for i in range(4):
                    ang = (i / 4.0) * math.tau + f * 0.78
                    px_x = int(fw * 0.5 + math.cos(ang) * (fw * 0.36))
                    px_y = int(fh * 0.5 + math.sin(ang) * (fh * 0.32))
                    if 1 <= px_x < fw - 1 and 1 <= px_y < fh - 1:
                        tile.putpixel((px_x, px_y), (*aura_rgb, 235))

            sheet.paste(tile, (f * fw, row * fh))
    return sheet


def build_articulated_enemy_sheet(base_frame: Image.Image, kind: str) -> Image.Image:
    """Create 8-frame x 4-row enemy spritesheet:
    Row 0: REAL Walking / Running / Boss Wing-Flapping March
    Row 1: Combat Idle (breathing / menacing wing flaps)
    Row 2: Attack (lunge / throw / Boss dragon wing-flare & breath)
    Row 3: Hurt recoil + hit flash
    """
    fw, fh = base_frame.size
    sheet = Image.new("RGBA", (fw * FRAMES, fh * 4), (0, 0, 0, 0))

    for f in range(FRAMES):
        t = f / float(FRAMES)
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)

        # --- ROW 0: WALK / RUN / DRAGON WING-FLAP ---
        walk = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        if kind == "boss_ignis":
            # COLOSSAL SKELETAL DRAGON BOSS: BIG ARTICULATED WING FLAPS + STALKING LEGS!
            flap = s * 28.0
            bob = -c * 3.5
            # Huge upper-right skeletal wings (x=62..136, y=0..82) pivoting at shoulder (76, 56)
            paste_region_transformed(walk, base_frame, (64, 0, fw, 84), (76, 56), (76, 56 + bob), angle_deg=flap, sy=1.0 - max(0, s) * 0.14)
            # Stalking hind legs
            paste_region_transformed(walk, base_frame, (30, 88, 72, fh), (52, 92), (52, 92), angle_deg=s * 16.0)
            paste_region_transformed(walk, base_frame, (70, 88, fw, fh), (84, 92), (84, 92), angle_deg=-s * 16.0)
            # Ribcage, neck, skull & tail
            paste_region_transformed(walk, base_frame, (0, 12, 74, 96), (56, 62), (56, 62 + bob), angle_deg=-s * 3.0)
            paste_region_transformed(walk, base_frame, (72, 72, fw, 114), (82, 86), (82, 86 + bob * 0.5), angle_deg=s * 5.0)
        elif kind == "hound":
            # 4-legged volcanic hound bounding gallop (facing LEFT)
            paste_region_transformed(walk, base_frame, (0, 42, 36, fh), (24, 44), (24, 44 - abs(s) * 3.0), angle_deg=s * 28.0)
            paste_region_transformed(walk, base_frame, (36, 42, fw, fh), (50, 44), (50, 44 - abs(s) * 3.0), angle_deg=-s * 28.0)
            paste_region_transformed(walk, base_frame, (0, 0, fw, 46), (36, 36), (36, 36 - abs(s) * 3.5), angle_deg=s * 6.0)
        else:
            # Bipedal Ash Ghoul / Calcinated Knight / Slag Golem alternating stepping legs!
            wy = int(fh * 0.62)
            mx = fw // 2
            bob = -abs(s) * 3.2
            paste_region_transformed(walk, base_frame, (0, wy - 3, mx + 2, fh), (mx - 6, wy), (mx - 6, wy + bob), angle_deg=s * 22.0)
            paste_region_transformed(walk, base_frame, (mx - 2, wy - 3, fw, fh), (mx + 6, wy), (mx + 6, wy + bob), angle_deg=-s * 22.0)
            paste_region_transformed(walk, base_frame, (0, 0, fw, wy + 3), (mx, wy), (mx, wy + bob), angle_deg=4.0 + s * 3.5)
        sheet.paste(walk, (f * fw, 0))

        # --- ROW 1: COMBAT IDLE ---
        idle = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        if kind == "boss_ignis":
            # Continuous dramatic wing flapping even while hovering/standing in combat!
            flap = s * 26.0
            bob = -c * 3.0
            paste_region_transformed(idle, base_frame, (64, 0, fw, 84), (76, 56), (76, 56 + bob), angle_deg=flap, sy=1.0 - max(0, s) * 0.12)
            paste_region_transformed(idle, base_frame, (0, 12, 74, fh), (56, 70), (56, 70 + bob * 0.6), angle_deg=-s * 2.5)
            paste_region_transformed(idle, base_frame, (72, 76, fw, fh), (82, 92), (82, 92), angle_deg=s * 3.0)
        else:
            paste_region_transformed(idle, base_frame, (0, 0, fw, fh), (fw // 2, fh - 4), (fw // 2, fh - 4), sx=1.0 - s * 0.03, sy=1.0 + s * 0.04)
        sheet.paste(idle, (f * fw, fh))

        # --- ROW 2: ATTACK (windup right -> explosive strike left -> recover) ---
        atk = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        aseq = [(5, 0, -6), (9, -2, -11), (-12, 1, 10), (-15, 2, 13), (-10, 1, 8), (-4, 0, 3), (0, 0, 0), (0, 0, 0)]
        dx, dy, rot = aseq[f]
        if kind == "boss_ignis":
            flap = 30.0 if f in (0, 1) else (-24.0 if f in (2, 3, 4) else s * 14.0)
            paste_region_transformed(atk, base_frame, (64, 0, fw, 84), (76, 56), (76 + dx * 0.6, 56 + dy), angle_deg=flap)
            paste_region_transformed(atk, base_frame, (0, 12, 76, fh), (56, 70), (56 + dx, 70 + dy), angle_deg=rot * 0.6)
            paste_region_transformed(atk, base_frame, (72, 76, fw, fh), (82, 92), (82 + dx * 0.4, 92), angle_deg=0)
        else:
            paste_region_transformed(atk, base_frame, (0, 0, fw, fh), (fw // 2, fh - 4), (fw // 2 + dx, fh - 4 + dy), angle_deg=rot)
        if f in (2, 3):
            atk = tint_flash(atk, (255, 168, 76), 0.28)
        sheet.paste(atk, (f * fw, fh * 2))

        # --- ROW 3: HURT RECOIL ---
        hurt = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        hdx = [6, 9, 6, 3, 1, 0, 0, 0][f]
        hrot = [-9, -12, -7, -3, 0, 0, 0, 0][f]
        paste_region_transformed(hurt, base_frame, (0, 0, fw, fh), (fw // 2, fh - 4), (fw // 2 + hdx, fh - 4), angle_deg=hrot)
        if f in (0, 1, 2):
            hurt = tint_flash(hurt, (255, 240, 210), 0.72 if f == 0 else 0.42)
        sheet.paste(hurt, (f * fw, fh * 3))

    return sheet


def main():
    # 1. Articulated 8-frame Hero Body Sheets (hero_body_1..5_anim.png)
    for tier in range(1, 6):
        src = Image.open(os.path.join(HERO_DIR, f"hero_body_{tier}.png")).convert("RGBA")
        sheet = build_articulated_hero_body_sheet(src)
        sheet.save(os.path.join(HERO_DIR, f"hero_body_{tier}_anim.png"))

    # 2. Articulated 8-frame x 2-row Familiar Sheets (wingbeats, wolf gallop, floating fists!)
    for sp in ("ember_dragon", "spectral_raven", "ash_wolf", "obsidian_golem", "ember_spirit"):
        for evo in (1, 2, 3):
            p = os.path.join(FAM_DIR, f"fam_{sp}_e{evo}.png")
            old_sheet = Image.open(p).convert("RGBA")
            base_frame = old_sheet.crop((0, 0, 56, 56))
            new_sheet = build_articulated_familiar_sheet(base_frame, sp, evo)
            new_sheet.save(p)

    # 3. Articulated 8-frame x 4-row Enemies & Boss Ignis-Vael Sheets!
    enemy_kinds = [
        ("enemy_ash_ghoul.png", 72, 72, "biped"),
        ("enemy_ember_hound.png", 72, 72, "hound"),
        ("enemy_calcinated_knight.png", 76, 76, "biped"),
        ("enemy_slag_golem.png", 88, 88, "biped"),
        ("boss_ignis_remnant.png", 136, 136, "boss_ignis"),
    ]
    for fname, fw, fh, kind in enemy_kinds:
        p = os.path.join(ENEMY_DIR, fname)
        old_sheet = Image.open(p).convert("RGBA")
        base_frame = old_sheet.crop((0, 0, fw, fh))
        new_sheet = build_articulated_enemy_sheet(base_frame, kind)
        new_sheet.save(p)

    # 4. Visual check strip: Hero Walk 4 frames + Dragon Wing Flap 4 frames + Boss Wing Flap 3 frames
    check = Image.new("RGBA", (620, 220), (21, 20, 25, 255))
    hwalk = Image.open(os.path.join(HERO_DIR, "hero_body_3_anim.png"))
    for i, f in enumerate((0, 2, 4, 6)):
        check.alpha_composite(hwalk.crop((f * 84, 84, (f + 1) * 84, 168)), (10 + i * 86, 10))
    drg = Image.open(os.path.join(FAM_DIR, "fam_ember_dragon_e1.png"))
    for i, f in enumerate((0, 2, 4, 6)):
        check.alpha_composite(drg.crop((f * 56, 0, (f + 1) * 56, 56)), (10 + i * 62, 120))
    rvn = Image.open(os.path.join(FAM_DIR, "fam_spectral_raven_e1.png"))
    for i, f in enumerate((0, 2, 4, 6)):
        check.alpha_composite(rvn.crop((f * 56, 0, (f + 1) * 56, 56)), (280 + i * 62, 120))
    boss = Image.open(os.path.join(ENEMY_DIR, "boss_ignis_remnant.png"))
    check.alpha_composite(boss.crop((0, 0, 136, 136)), (380, 0))
    check.alpha_composite(boss.crop((2 * 136, 0, 3 * 136, 136)), (485, 0))
    check.resize((check.width * 2, check.height * 2), Image.Resampling.NEAREST).save(
        "/home/antigravity/forgebound/tools/art_pipeline/preview_living_animations.png"
    )
    print("Generated all 8-frame articulated walk, gallop, wing-flap, and attack spritesheets!")


if __name__ == "__main__":
    main()
