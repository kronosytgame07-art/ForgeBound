#!/usr/bin/env python3
"""
Generate bespoke dark-fantasy pixel art assets for FORGEBOUND:
1. Carved mossy-stone pixel art skill sockets (4 states) + mossy-stone Skill Tree backdrop + mossy familiar sockets.
2. 8 vivid bespoke 32x32 pixel art skill icons (zero empty boxes).
3. Dramatically distinct 3-stage visual evolutions (E1 -> E2 -> E3) for all 5 familiars (8 frames x 2 rows)
   with grounded stomping legs for terrestrial Obsidian Golem & Ash Wolf, and wing-flapping for flying species.
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageEnhance

ROOT = "/home/antigravity/forgebound/godot_project/assets"
UI_MOSSY = os.path.join(ROOT, "ui", "mossy")
UI_SKILLS = os.path.join(ROOT, "ui", "skills")
FAM_DIR = os.path.join(ROOT, "sprites", "familiars")
os.makedirs(UI_MOSSY, exist_ok=True)
os.makedirs(UI_SKILLS, exist_ok=True)

# FORGEBOUND Palette + Mossy Ancient Stone accents
BLACK = (16, 15, 21, 255)
COAL = (24, 23, 30, 255)
STONE_DARK = (46, 45, 54, 255)
STONE_MID = (70, 69, 80, 255)
STONE_LIGHT = (104, 102, 114, 255)
STONE_HI = (142, 138, 148, 255)
MOSS_DARK = (38, 66, 44, 255)
MOSS_MID = (64, 104, 62, 255)
MOSS_LIGHT = (106, 148, 86, 255)
MOSS_HI = (146, 182, 110, 255)
COPPER = (166, 94, 55, 255)
COPPER_HI = (214, 136, 86, 255)
EMBER = (240, 120, 50, 255)
EMBER_HI = (255, 198, 104, 255)
GOLD = (197, 163, 92, 255)
GOLD_HI = (255, 230, 146, 255)
BLOOD = (138, 46, 56, 255)
BLOOD_HI = (224, 92, 104, 255)
ABYSS = (88, 60, 126, 255)
ABYSS_HI = (188, 146, 242, 255)
ASH = (212, 208, 200, 255)
WHITE = (255, 248, 224, 255)


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), col)


def draw_moss_cluster(img, cx, cy, seed, size=5):
    rng = random.Random(seed)
    for _ in range(size * 4):
        ox = rng.randint(-size, size)
        oy = rng.randint(-size // 2, size // 2)
        if ox * ox + oy * oy * 2 <= size * size + 2:
            x, y = cx + ox, cy + oy
            if 1 <= x < img.width - 1 and 1 <= y < img.height - 1:
                c = MOSS_HI if oy < 0 and rng.random() < 0.38 else (MOSS_LIGHT if rng.random() < 0.55 else (MOSS_MID if rng.random() < 0.8 else MOSS_DARK))
                put(img, x, y, c)


def make_mossy_stone_socket(size: int, state: str, seed: int) -> Image.Image:
    """Create a carved octagonal pixel-art mossy stone tile socket."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rng = random.Random(seed)
    c_cut = 5

    # Determine inner trim / glow color by state
    if state == "locked":
        rim_outer, rim_hi, rim_lo, inner_bg = STONE_DARK, STONE_LIGHT, COAL, (22, 21, 28, 255)
    elif state == "avail":
        rim_outer, rim_hi, rim_lo, inner_bg = STONE_MID, COPPER_HI, COPPER, (30, 24, 30, 255)
    elif state == "unlocked":
        rim_outer, rim_hi, rim_lo, inner_bg = COPPER, GOLD_HI, EMBER, (40, 28, 26, 255)
    elif state == "maxed":
        rim_outer, rim_hi, rim_lo, inner_bg = GOLD, WHITE, EMBER, (48, 34, 24, 255)
    elif state == "fam_sel":
        rim_outer, rim_hi, rim_lo, inner_bg = COPPER, GOLD_HI, EMBER, (34, 26, 32, 255)
    else:  # fam_normal
        rim_outer, rim_hi, rim_lo, inner_bg = STONE_MID, STONE_HI, STONE_DARK, (24, 22, 30, 255)

    for y in range(size):
        for x in range(size):
            # Octagonal stone shape
            dx = min(x, size - 1 - x)
            dy = min(y, size - 1 - y)
            if dx + dy < c_cut:
                continue
            if dx + dy == c_cut or x == 0 or y == 0 or x == size - 1 or y == size - 1:
                put(img, x, y, BLACK)
                continue

            # Outer carved stone bezel (thickness 6px)
            dist = min(dx, dy)
            if dist <= 5:
                # Chiseled 3D bevel + pixel stone grain
                noise = rng.random()
                if y <= 5 or x <= 5:
                    col = STONE_HI if (dist == 1 and noise < 0.7) else (STONE_LIGHT if noise < 0.55 else STONE_MID)
                else:
                    col = STONE_DARK if (dist <= 2 or noise < 0.65) else STONE_MID
                # Carved cracks
                if (x == size // 2 and dist <= 3) or (y == size // 2 and dist <= 3):
                    col = COAL
                # Runic metallic inlay on ring dist == 4..5
                if dist in (4, 5):
                    col = rim_hi if (x + y < size and dist == 4) else (rim_outer if dist == 4 else rim_lo)
                put(img, x, y, col)
            elif dist == 6:
                put(img, x, y, BLACK)
            else:
                # Recessed stone well with subtle radial glow
                cx_d = (x - size / 2) / (size / 2)
                cy_d = (y - size / 2) / (size / 2)
                r = math.hypot(cx_d, cy_d)
                br = max(0.0, 1.0 - r * 0.9)
                gr = rng.randint(-5, 5)
                if state in ("unlocked", "maxed", "fam_sel"):
                    col = (
                        min(255, int(inner_bg[0] + br * 48 + gr)),
                        min(255, int(inner_bg[1] + br * 28 + gr)),
                        min(255, int(inner_bg[2] + br * 12 + gr)),
                        255,
                    )
                else:
                    col = (
                        max(10, min(255, int(inner_bg[0] + br * 18 + gr))),
                        max(10, min(255, int(inner_bg[1] + br * 16 + gr))),
                        max(10, min(255, int(inner_bg[2] + br * 22 + gr))),
                        255,
                    )
                put(img, x, y, col)

    # Add lush pixel-art creeping moss tufts on stone corners & edges!
    draw_moss_cluster(img, 7, 4, seed + 1, 5)
    draw_moss_cluster(img, 4, 8, seed + 2, 4)
    draw_moss_cluster(img, size - 8, 4, seed + 3, 4)
    draw_moss_cluster(img, size - 6, size - 5, seed + 4, 5)
    draw_moss_cluster(img, 8, size - 4, seed + 5, 4)
    # Trailing tiny moss vines hanging slightly over top bezel
    for vx in (9, 10, size - 11):
        for vy in range(4, 9):
            if rng.random() < 0.72:
                put(img, vx, vy, MOSS_LIGHT if vy < 6 else MOSS_DARK)

    # Corner rune rivets for unlocked / maxed
    if state in ("unlocked", "maxed", "fam_sel"):
        rivet_c = WHITE if state == "maxed" else GOLD_HI
        for rx, ry in [(6, 6), (size - 7, 6), (6, size - 7), (size - 7, size - 7)]:
            put(img, rx, ry, rivet_c)
            put(img, rx + 1, ry, EMBER)
    return img


def make_skill_tree_mossy_bg(w=360, h=220) -> Image.Image:
    """Create a rich dark ancient mossy stone masonry tablet background for the Skill Tree."""
    img = Image.new("RGBA", (w, h), COAL)
    rng = random.Random(404)
    bw, bh = 36, 22
    for row in range(h // bh + 2):
        offset = (bw // 2) if (row % 2 == 1) else 0
        for col_i in range(-1, w // bw + 2):
            bx = col_i * bw + offset
            by = row * bh
            base_tone = rng.randint(24, 34)
            for y in range(max(0, by), min(h, by + bh)):
                for x in range(max(0, bx), min(w, bx + bw)):
                    lx = x - bx
                    ly = y - by
                    # Mortar lines
                    if lx == 0 or ly == 0:
                        c = (13, 12, 18, 255)
                    elif ly == 1 or lx == 1:
                        c = (base_tone + 14, base_tone + 13, base_tone + 20, 255)
                    elif ly == bh - 1 or lx == bw - 1:
                        c = (base_tone - 8, base_tone - 8, base_tone - 6, 255)
                    else:
                        n = rng.randint(-4, 4)
                        c = (base_tone + n, base_tone + n - 1, base_tone + n + 5, 255)
                    # Subtle bottom hearth warm radial glow & vignette
                    dx = (x - w * 0.5) / (w * 0.6)
                    dy = (y - h * 0.85) / (h * 0.9)
                    glow = max(0.0, 1.0 - math.hypot(dx, dy))
                    r = min(255, max(8, int(c[0] + glow * 26)))
                    g = min(255, max(8, int(c[1] + glow * 13)))
                    b = min(255, max(10, int(c[2] + glow * 14)))
                    put(img, x, y, (r, g, b, 255))

    # Add creeping pixel moss along cracks and top/side edges of the stone sanctuary!
    for mx in range(12, w - 12, 24):
        if rng.random() < 0.72:
            draw_moss_cluster(img, mx + rng.randint(-6, 6), rng.randint(3, 14), mx * 7, rng.randint(4, 7))
        if rng.random() < 0.55:
            draw_moss_cluster(img, mx + rng.randint(-6, 6), h - rng.randint(4, 14), mx * 13, rng.randint(4, 6))
    for my in range(22, h - 18, 22):
        for mx in range(18, w - 18, 36):
            if rng.random() < 0.42:
                draw_moss_cluster(img, mx + rng.randint(-4, 4), my, mx * 31 + my, rng.randint(3, 5))

    # Subtle carved glowing stone pillar divider runes separating the 3 paths
    for div_x in (116, 244):
        for y in range(18, h - 18):
            if y % 4 != 0:
                put(img, div_x, y, (14, 13, 19, 255))
                put(img, div_x + 1, y, (52, 50, 62, 255))
    return img


def outline_icon(img: Image.Image) -> Image.Image:
    """Add crisp 1px dark outline around non-transparent pixels for high-contrast pixel readability."""
    w, h = img.size
    out = img.copy()
    px = img.load()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 200:
                        out.putpixel((x, y), BLACK)
                        break
    return out


def generate_skill_icons():
    """Draw 8 distinct, super-readable 32x32 pixel art skill icons."""
    def new_c():
        return Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. furnace_heat: Blazing Dragon Furnace Core
    im = new_c(); d = ImageDraw.Draw(im)
    d.polygon([(16, 3), (23, 11), (26, 20), (22, 28), (10, 28), (6, 20), (9, 11)], fill=EMBER)
    d.polygon([(16, 6), (21, 13), (23, 21), (19, 27), (13, 27), (9, 21), (11, 13)], fill=EMBER_HI)
    d.polygon([(16, 11), (19, 17), (18, 25), (14, 25), (13, 17)], fill=WHITE)
    d.rectangle([7, 25, 24, 28], fill=COPPER)
    d.rectangle([9, 26, 22, 27], fill=GOLD_HI)
    outline_icon(im).save(os.path.join(UI_SKILLS, "skill_furnace_heat.png"))

    # 2. ash_harvest: Golden Ingot Stack & Glowing Coins
    im = new_c(); d = ImageDraw.Draw(im)
    d.polygon([(5, 25), (9, 18), (23, 18), (27, 25)], fill=COPPER)
    d.polygon([(7, 24), (10, 19), (22, 19), (25, 24)], fill=GOLD)
    d.polygon([(10, 19), (12, 14), (20, 14), (22, 19)], fill=GOLD_HI)
    d.ellipse([5, 6, 15, 16], fill=GOLD, outline=COPPER)
    d.ellipse([7, 8, 13, 14], fill=GOLD_HI)
    d.ellipse([17, 5, 27, 15], fill=EMBER, outline=COPPER)
    d.ellipse([19, 7, 25, 13], fill=WHITE)
    outline_icon(im).save(os.path.join(UI_SKILLS, "skill_ash_harvest.png"))

    # 3. offline_echo: Ornate Gold & Ember Hourglass
    im = new_c(); d = ImageDraw.Draw(im)
    d.rectangle([7, 4, 24, 7], fill=GOLD_HI)
    d.rectangle([7, 25, 24, 28], fill=GOLD_HI)
    d.polygon([(9, 7), (22, 7), (16, 16)], fill=ABYSS_HI)
    d.polygon([(11, 9), (20, 9), (16, 14)], fill=EMBER_HI)
    d.polygon([(16, 16), (22, 25), (9, 25)], fill=STONE_LIGHT)
    d.polygon([(16, 18), (20, 24), (11, 24)], fill=GOLD_HI)
    d.line([(16, 14), (16, 22)], fill=WHITE, width=1)
    d.rectangle([8, 7, 9, 25], fill=COPPER)
    d.rectangle([22, 7, 23, 25], fill=COPPER)
    outline_icon(im).save(os.path.join(UI_SKILLS, "skill_offline_echo.png"))

    # 4. obsidian_edge: Flaming Obsidian Greatsword
    im = new_c(); d = ImageDraw.Draw(im)
    d.polygon([(26, 4), (27, 9), (13, 23), (9, 19), (21, 5)], fill=ASH)
    d.polygon([(25, 6), (26, 8), (13, 21), (11, 19)], fill=WHITE)
    d.line([(23, 7), (12, 18)], fill=EMBER, width=2)
    d.line([(6, 16), (16, 26)], fill=GOLD_HI, width=3)
    d.line([(5, 27), (11, 21)], fill=COPPER_HI, width=3)
    d.ellipse([3, 25, 7, 29], fill=GOLD_HI)
    # Flame trail along blade
    d.polygon([(18, 4), (22, 4), (17, 10)], fill=BLOOD_HI)
    d.polygon([(24, 12), (28, 10), (22, 17)], fill=EMBER_HI)
    outline_icon(im).save(os.path.join(UI_SKILLS, "skill_obsidian_edge.png"))

    # 5. blood_precision: Crimson Dragon Eye & Precision Crosshair
    im = new_c(); d = ImageDraw.Draw(im)
    d.ellipse([4, 9, 27, 23], fill=BLOOD_HI)
    d.ellipse([7, 11, 24, 21], fill=EMBER)
    d.ellipse([11, 12, 20, 20], fill=GOLD_HI)
    d.rectangle([15, 11, 16, 21], fill=BLACK)
    d.point((14, 13), fill=WHITE)
    # Golden precision crosshair ticks
    d.line([(16, 3), (16, 7)], fill=GOLD_HI, width=2)
    d.line([(16, 25), (16, 29)], fill=GOLD_HI, width=2)
    d.line([(2, 16), (6, 16)], fill=GOLD_HI, width=2)
    d.line([(26, 16), (30, 16)], fill=GOLD_HI, width=2)
    outline_icon(im).save(os.path.join(UI_SKILLS, "skill_blood_precision.png"))

    # 6. draconic_temper: Dragon-Scale Heater Shield
    im = new_c(); d = ImageDraw.Draw(im)
    d.polygon([(6, 5), (25, 5), (25, 18), (16, 28), (6, 18)], fill=GOLD_HI)
    d.polygon([(8, 7), (23, 7), (23, 17), (16, 25), (8, 17)], fill=BLOOD)
    d.polygon([(10, 9), (21, 9), (21, 16), (16, 22), (10, 16)], fill=COPPER)
    d.polygon([(16, 9), (20, 15), (16, 21), (12, 15)], fill=EMBER_HI)
    d.ellipse([14, 13, 17, 16], fill=WHITE)
    outline_icon(im).save(os.path.join(UI_SKILLS, "skill_draconic_temper.png"))

    # 7. familiar_bond: Winged Glowing Dragon Egg
    im = new_c(); d = ImageDraw.Draw(im)
    # Twin bright spectral wings
    d.polygon([(2, 11), (11, 14), (11, 21), (4, 21)], fill=ABYSS_HI)
    d.polygon([(30, 11), (21, 14), (21, 21), (28, 21)], fill=ABYSS_HI)
    d.polygon([(4, 13), (10, 16), (5, 19)], fill=WHITE)
    d.polygon([(28, 13), (22, 16), (27, 19)], fill=WHITE)
    # Central glowing egg
    d.ellipse([10, 6, 21, 25], fill=COPPER)
    d.ellipse([11, 8, 20, 23], fill=EMBER)
    d.line([(12, 14), (15, 17), (19, 13)], fill=GOLD_HI, width=2)
    d.ellipse([14, 10, 16, 12], fill=WHITE)
    outline_icon(im).save(os.path.join(UI_SKILLS, "skill_familiar_bond.png"))

    # 8. ancient_runes: Elder Dragon Abyssal Rune Crest
    im = new_c(); d = ImageDraw.Draw(im)
    d.polygon([(16, 3), (27, 16), (16, 29), (5, 16)], fill=ABYSS)
    d.polygon([(16, 5), (25, 16), (16, 27), (7, 16)], fill=ABYSS_HI)
    d.polygon([(16, 9), (21, 16), (16, 23), (11, 16)], fill=COAL)
    # Glowing golden elder rune inside diamond
    d.line([(16, 8), (16, 24)], fill=GOLD_HI, width=2)
    d.line([(12, 12), (20, 16)], fill=WHITE, width=2)
    d.line([(20, 12), (12, 20)], fill=GOLD_HI, width=2)
    outline_icon(im).save(os.path.join(UI_SKILLS, "skill_ancient_runes.png"))


# =============================================================================
# ENHANCED 3-STAGE FAMILIAR EVOLUTIONS (E1 -> E2 -> E3) & TERRESTRIAL GOLEM
# =============================================================================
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
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a > 20:
                px[x, y] = (
                    min(255, int(r * (1 - strength) + rgb[0] * strength)),
                    min(255, int(g * (1 - strength) + rgb[1] * strength)),
                    min(255, int(b * (1 - strength) + rgb[2] * strength)),
                    a,
                )
    return out


def add_evolution_visuals(base_56: Image.Image, species: str, evo: int) -> Image.Image:
    """Visually transform E1 -> E2 (Awakened Armored/Runic) -> E3 (Mythic Sovereign Elemental Form) with zero clipping."""
    if evo == 1:
        return base_56.copy()

    # Keep creature cleanly inside 56x56 with 6px headroom for majestic crests/halos
    sc = 1.04 if evo == 2 else 1.08
    nw, nh = int(round(56 * sc)), int(round(56 * sc))
    scaled = base_56.resize((nw, nh), Image.Resampling.NEAREST)
    out = Image.new("RGBA", (56, 56), (0, 0, 0, 0))
    ox = (56 - nw) // 2
    if species in ("ash_wolf", "obsidian_golem"):
        oy = 54 - nh
    else:
        # Leave clean 6px headroom for flying species E2/E3 aura & crown
        oy = max(5, (56 - nh) // 2 + 4)
    out.alpha_composite(scaled, (ox, oy))

    # Dramatic elemental color-alchemy per evolution stage!
    if evo == 2:
        tint_map = {
            "ember_dragon": ((240, 110, 42), 0.24, EMBER_HI, GOLD_HI),
            "spectral_raven": ((132, 82, 210), 0.30, ABYSS_HI, WHITE),
            "ash_wolf": ((220, 112, 54), 0.26, EMBER, GOLD_HI),
            "obsidian_golem": ((124, 82, 188), 0.28, ABYSS_HI, EMBER_HI),
            "ember_spirit": ((255, 162, 58), 0.28, GOLD_HI, WHITE),
        }
    else:
        tint_map = {
            "ember_dragon": ((255, 198, 72), 0.38, GOLD_HI, WHITE),
            "spectral_raven": ((186, 132, 255), 0.42, WHITE, GOLD_HI),
            "ash_wolf": ((255, 178, 76), 0.36, GOLD_HI, WHITE),
            "obsidian_golem": ((240, 138, 56), 0.36, GOLD_HI, WHITE),
            "ember_spirit": ((255, 232, 138), 0.44, WHITE, GOLD_HI),
        }
    tint_rgb, tint_str, c_hi, c_core = tint_map[species]
    out = ImageEnhance.Contrast(out).enhance(1.16 if evo == 2 else 1.28)
    out = tint_flash(out, tint_rgb, tint_str)

    # Rim-glow outline around silhouette (vivid elemental aura!)
    px = out.load()
    rim_pts = []
    for y in range(2, 54):
        for x in range(2, 54):
            if px[x, y][3] == 0:
                if any(px[x + dx, y + dy][3] > 180 for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]):
                    if evo == 3 or (x + y) % 2 == 0:
                        rim_pts.append((x, y))
    for rx, ry in rim_pts:
        out.putpixel((rx, ry), (c_hi[0], c_hi[1], c_hi[2], 165 if evo == 2 else 235))

    bbox = out.getbbox()
    if bbox:
        x0, y0, x1, y1 = bbox
        cx = (x0 + x1) // 2
        d = ImageDraw.Draw(out)
        if evo == 2:
            # E2 Awakened Elemental Runic Halo Arc behind/above creature
            d.arc([max(2, cx - 14), max(2, y0 - 2), min(53, cx + 14), min(53, y0 + 18)], start=200, end=340, fill=c_hi, width=2)
        else:
            # E3 Mythic Radiant Halo Ring + Sovereign Draconic Crown + Twin Floating Runes!
            top_y = max(2, min(14, y0 - 1))
            d.ellipse([max(2, cx - 18), max(2, top_y), min(53, cx + 18), min(53, top_y + 10)], outline=c_hi, width=1)
            d.polygon([
                (cx - 7, top_y + 6), (cx - 6, top_y + 1), (cx - 2, top_y + 4),
                (cx, max(1, top_y - 1)), (cx + 2, top_y + 4), (cx + 6, top_y + 1), (cx + 7, top_y + 6)
            ], fill=GOLD_HI, outline=BLACK)
            put(out, cx, top_y + 2, c_core)
            for sx_off in (-19, 19):
                gx = max(3, min(52, cx + sx_off))
                gy = max(10, min(42, (y0 + y1) // 2 - 2))
                d.polygon([(gx, gy - 4), (gx + 3, gy), (gx, gy + 4), (gx - 3, gy)], fill=c_hi, outline=BLACK)
                put(out, gx, gy, WHITE)
    return out


def rebuild_familiar_sheets_with_evos():
    """Rebuild all 15 familiar sheets (5 species x 3 evolutions, 8 frames x 2 rows) with distinct E1/E2/E3 visuals
    and strictly GROUNDED stomping animation for terrestrial Obsidian Golem & Ash Wolf."""
    FRAMES = 8
    species_list = ["ember_dragon", "spectral_raven", "ash_wolf", "obsidian_golem", "ember_spirit"]
    aura_colors = {
        "ember_dragon": (255, 198, 104),
        "spectral_raven": (190, 146, 245),
        "ash_wolf": (240, 120, 50),
        "obsidian_golem": (185, 143, 240),
        "ember_spirit": (255, 224, 138),
    }

    for sp in species_list:
        e1_path = os.path.join(FAM_DIR, f"fam_{sp}_e1.png")
        src_sheet = Image.open(e1_path).convert("RGBA")
        # Extract clean frame 0 from existing e1 sheet
        base_e1 = src_sheet.crop((0, 0, 56, 56))
        # Ensure ground species feet sit cleanly near bottom (y = 53)
        if sp in ("ash_wolf", "obsidian_golem"):
            bb = base_e1.getbbox()
            if bb and bb[3] < 53:
                shift_y = 53 - bb[3]
                aligned = Image.new("RGBA", (56, 56), (0, 0, 0, 0))
                aligned.alpha_composite(base_e1, (0, shift_y))
                base_e1 = aligned

        for evo in (1, 2, 3):
            evo_base = add_evolution_visuals(base_e1, sp, evo)
            sheet = Image.new("RGBA", (56 * FRAMES, 56 * 2), (0, 0, 0, 0))
            aura_rgb = aura_colors[sp] if evo >= 2 else None

            for row in range(2):
                is_atk = (row == 1)
                for f in range(FRAMES):
                    t = f / float(FRAMES)
                    s = math.sin(t * math.tau)
                    c = math.cos(t * math.tau)
                    tile = Image.new("RGBA", (56, 56), (0, 0, 0, 0))

                    if sp == "ember_dragon":
                        flap = s * (42.0 if evo == 3 else 36.0)
                        lift = -c * 4.0
                        paste_region_transformed(tile, evo_base, (0, 0, 40, 34), (24, 24), (24, 24 + lift), angle_deg=flap, sy=1.0 - max(0, s) * 0.20)
                        paste_region_transformed(tile, evo_base, (22, 16, 56, 56), (34, 32), (34 + (5 if is_atk and f in (2, 3, 4) else 0), 32 + lift), angle_deg=-s * 5.0)
                        paste_region_transformed(tile, evo_base, (0, 30, 32, 56), (26, 36), (26, 36 + lift), angle_deg=s * 10.0)

                    elif sp == "spectral_raven":
                        flap = s * (44.0 if evo == 3 else 38.0)
                        lift = -c * 4.5
                        paste_region_transformed(tile, evo_base, (0, 0, 42, 34), (26, 25), (26, 25 + lift), angle_deg=flap, sy=1.0 - max(0, s) * 0.22)
                        paste_region_transformed(tile, evo_base, (22, 14, 56, 56), (30, 30), (30 + (6 if is_atk and f in (2, 3, 4) else 0), 30 + lift), angle_deg=(-14.0 if is_atk and f in (2, 3, 4) else s * 5.0))
                        paste_region_transformed(tile, evo_base, (0, 30, 30, 56), (26, 34), (26, 34 + lift), angle_deg=-s * 8.0)

                    elif sp == "ash_wolf":
                        # TERRESTRIAL: crisp 4-legged gallop on the ground plane (feet grounded!)
                        gallop = s * 28.0
                        bob = -abs(s) * 2.5
                        lunge_x = 6 if (is_atk and f in (2, 3, 4)) else 0
                        paste_region_transformed(tile, evo_base, (0, 34, 28, 56), (20, 36), (20 + lunge_x, 36 + bob), angle_deg=gallop)
                        paste_region_transformed(tile, evo_base, (28, 34, 56, 56), (36, 36), (36 + lunge_x, 36 + bob), angle_deg=-gallop)
                        paste_region_transformed(tile, evo_base, (0, 0, 56, 38), (28, 32), (28 + lunge_x, 32 + bob), angle_deg=-s * 5.0 + (-10 if lunge_x else 0))

                    elif sp == "obsidian_golem":
                        # TERRESTRIAL: heavy grounded stone legs stomping + massive fists slamming the earth!
                        step = s * 18.0
                        stomp_y = -abs(s) * 2.0
                        slam_y = (-7 if f in (0, 1) else (6 if f in (2, 3, 4) else 0)) if is_atk else 0
                        # Left & right heavy legs planted on ground
                        paste_region_transformed(tile, evo_base, (8, 36, 29, 56), (22, 38), (22, 38 + stomp_y), angle_deg=step)
                        paste_region_transformed(tile, evo_base, (27, 36, 48, 56), (34, 38), (34, 38 + stomp_y), angle_deg=-step)
                        # Heavy torso + fists raising and slamming down!
                        paste_region_transformed(tile, evo_base, (0, 0, 56, 40), (28, 30), (28, 30 + stomp_y + slam_y * 0.45), angle_deg=s * 3.5 + (8 if slam_y > 0 else 0))

                    else:
                        # EMBER SPIRIT (Flying/Levitating): swirling golden-ember flame dance
                        swirl = s * 12.0
                        sc_p = 1.0 + (0.15 if is_atk and f in (2, 3, 4) else s * 0.06)
                        paste_region_transformed(tile, evo_base, (0, 0, 56, 56), (28, 28), (28, 28 + c * 3.5), angle_deg=swirl, sx=sc_p, sy=1.0 + c * 0.08)

                    if is_atk and f in (2, 3, 4):
                        tile = tint_flash(tile, (255, 224, 138), 0.28)

                    # Evolution orbiting sparks / mythic runes
                    if aura_rgb:
                        cnt = 3 if evo == 2 else 6
                        for i in range(cnt):
                            ang = (i / float(cnt)) * math.tau + f * 0.78
                            px_x = int(28 + math.cos(ang) * (20 if evo == 2 else 23))
                            px_y = int(28 + math.sin(ang) * (17 if evo == 2 else 20))
                            if 2 <= px_x < 54 and 2 <= px_y < 54:
                                tile.putpixel((px_x, px_y), (*aura_rgb, 240))
                                if evo == 3:
                                    tile.putpixel((px_x + 1, px_y), (255, 248, 220, 220))

                    sheet.paste(tile, (f * 56, row * 56))
            sheet.save(os.path.join(FAM_DIR, f"fam_{sp}_e{evo}.png"))


def build_preview_sheet():
    """Create a verification preview showing mossy tiles, all 8 skill icons, and all 5 familiars across E1 -> E2 -> E3."""
    p = Image.new("RGBA", (540, 390), COAL)
    d = ImageDraw.Draw(p)
    # Row 1: 4 mossy stone skill frames + 2 familiar mossy frames
    states = ["locked", "avail", "unlocked", "maxed"]
    for i, st in enumerate(states):
        fr = Image.open(os.path.join(UI_MOSSY, f"node_mossy_{st}.png"))
        p.alpha_composite(fr, (12 + i * 58, 12))
    # Row 2: All 8 bespoke skill icons mounted inside mossy unlocked sockets!
    skill_ids = ["furnace_heat", "ash_harvest", "offline_echo", "obsidian_edge", "blood_precision", "draconic_temper", "familiar_bond", "ancient_runes"]
    fr_u = Image.open(os.path.join(UI_MOSSY, "node_mossy_unlocked.png"))
    for i, sid in enumerate(skill_ids):
        bx = 12 + i * 64
        p.alpha_composite(fr_u, (bx, 72))
        ic = Image.open(os.path.join(UI_SKILLS, f"skill_{sid}.png"))
        p.alpha_composite(ic, (bx + 8, 80))

    # Rows 3..5: All 5 familiars E1 -> E2 -> E3 side by side!
    species_list = ["ember_dragon", "spectral_raven", "ash_wolf", "obsidian_golem", "ember_spirit"]
    for si, sp in enumerate(species_list):
        bx = 12 + si * 104
        for evo in (1, 2, 3):
            sh = Image.open(os.path.join(FAM_DIR, f"fam_{sp}_e{evo}.png"))
            f0 = sh.crop((0, 0, 56, 56))
            by = 136 + (evo - 1) * 78
            d.rectangle([bx, by, bx + 58, by + 58], fill=(28, 26, 36, 255), outline=GOLD if evo == 3 else COPPER)
            p.alpha_composite(f0, (bx + 1, by + 1))

    out_path = "/home/antigravity/forgebound/tools/art_pipeline/preview_mossy_and_evos.png"
    p.save(out_path)
    print(f"Saved preview to {out_path}")


if __name__ == "__main__":
    for idx, st in enumerate(["locked", "avail", "unlocked", "maxed"]):
        make_mossy_stone_socket(48, st, 100 + idx * 17).save(os.path.join(UI_MOSSY, f"node_mossy_{st}.png"))
    make_mossy_stone_socket(56, "fam_normal", 301).save(os.path.join(UI_MOSSY, "fam_mossy_slot.png"))
    make_mossy_stone_socket(56, "fam_sel", 309).save(os.path.join(UI_MOSSY, "fam_mossy_slot_sel.png"))
    make_skill_tree_mossy_bg(360, 220).save(os.path.join(UI_MOSSY, "skill_tree_mossy_bg.png"))
    generate_skill_icons()
    rebuild_familiar_sheets_with_evos()
    build_preview_sheet()
    print("ALL MOSSY-STONE UI, 8 SKILL ICONS, AND 15 FAMILIAR EVOLUTIONS GENERATED!")
