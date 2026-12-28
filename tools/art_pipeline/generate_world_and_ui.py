"""Generate FORGEBOUND Era 1 enemies, Dragon Boss, 5x3 Familiar evolution spritesheets,
animated Forge props/VFX, and the sculpted dark-fantasy pixel-art UI kit.
"""
import math
import os
from PIL import Image
from palette import C, TRANSPARENT, px, rect, line, ellipse, shaded_box, add_pixel_outline

SPRITE_ROOT = "/home/antigravity/forgebound/godot_project/assets/sprites"
UI_ROOT = "/home/antigravity/forgebound/godot_project/assets/ui"

ENEMY_DIR = os.path.join(SPRITE_ROOT, "enemies")
FAM_DIR = os.path.join(SPRITE_ROOT, "familiars")
FORGE_DIR = os.path.join(SPRITE_ROOT, "forge")
VFX_DIR = os.path.join(SPRITE_ROOT, "vfx")
ICON_UI_DIR = os.path.join(UI_ROOT, "icons")

for d in (ENEMY_DIR, FAM_DIR, FORGE_DIR, VFX_DIR, UI_ROOT, ICON_UI_DIR):
    os.makedirs(d, exist_ok=True)


# =============================================================================
# 1. ERA 1 ENEMIES & COLOSSAL BOSS (facing LEFT toward hero; 6 frames x 3 rows)
# Rows: 0 = idle/walk, 1 = attack, 2 = hurt/stagger
# =============================================================================

def draw_ash_ghoul(row, f):
    img = Image.new("RGBA", (64, 64), TRANSPARENT)
    bob = 1 if f in (2, 3) else 0
    lunge = -7 if (row == 1 and f in (2, 3)) else (4 if row == 2 and f in (1, 2) else 0)
    cx, cy = 34 + lunge, 35 + bob
    # Shadow
    ellipse(img, cx, 58, 10, 2.2, (11, 10, 13, 140))
    # Hunched skeletal ash body
    line(img, cx + 2, cy + 8, cx + 6, 56, C["steel_dk"], 3)
    line(img, cx - 3, cy + 8, cx - 5, 56, C["ash_dk"], 3)
    ellipse(img, cx + 1, cy + 1, 6, 9, C["steel_dk"], C["steel_mid"], C["charcoal_hi"])
    # Exposed ribs
    for ry in (-3, 0, 3):
        line(img, cx - 3, cy + ry, cx + 3, cy + ry, C["ash_dk"])
    # Skull-like head leaning forward
    ellipse(img, cx - 6, cy - 8, 5, 5, C["ash_dk"], C["ash"], C["steel_dk"])
    px(img, cx - 8, cy - 8, C["ember"])
    px(img, cx - 9, cy - 8, C["ember_core"])
    # Clawed arms lunging left
    claw_x = cx - 15 if (row == 1 and f in (2, 3)) else cx - 10
    claw_y = cy - 2 if (row == 1 and f in (2, 3)) else cy + 3 + (f % 2)
    line(img, cx - 2, cy - 3, claw_x, claw_y, C["steel_mid"], 2)
    line(img, claw_x, claw_y, claw_x - 4, claw_y - 2, C["ash"])
    line(img, claw_x, claw_y, claw_x - 4, claw_y + 2, C["ash"])
    if row == 2 and f in (1, 2):
        ellipse(img, cx - 2, cy, 4, 4, C["blood_glow"])
    return add_pixel_outline(img, C["void"])


def draw_ember_hound(row, f):
    img = Image.new("RGBA", (64, 64), TRANSPARENT)
    stride = int(round(math.sin(f * math.tau / 6.0) * 4))
    lunge = -9 if (row == 1 and f in (2, 3)) else (4 if row == 2 and f in (1, 2) else 0)
    cx, cy = 34 + lunge, 43 + (1 if f % 2 == 0 else 0)
    ellipse(img, cx, 58, 13, 2.4, (11, 10, 13, 140))
    # Four volcanic hound legs
    line(img, cx - 8, cy + 3, cx - 10 - stride, 56, C["charcoal_hi"], 3)
    line(img, cx - 4, cy + 4, cx - 4 + stride, 56, C["steel_dk"], 3)
    line(img, cx + 6, cy + 3, cx + 8 + stride, 56, C["charcoal_hi"], 3)
    line(img, cx + 10, cy + 4, cx + 11 - stride, 56, C["steel_dk"], 3)
    # Muscular basalt torso with molten magma veins
    ellipse(img, cx + 1, cy, 12, 6, C["charcoal_hi"], C["steel_dk"], C["void"])
    line(img, cx - 5, cy - 1, cx + 6, cy + 1, C["ember"])
    px(img, cx, cy, C["ember_core"])
    # Fiery spine mane
    for mx in range(-6, 10, 3):
        flick = (f + mx) % 3
        line(img, cx + mx, cy - 5, cx + mx + 2, cy - 9 - flick, C["ember"], 2)
        px(img, cx + mx + 2, cy - 10 - flick, C["ember_core"])
    # Wolf-dragon head & jaws
    ellipse(img, cx - 12, cy - 4, 6, 5, C["steel_dk"], C["steel_mid"], C["charcoal"])
    rect(img, cx - 19, cy - 4, cx - 13, cy - 1, C["steel_dk"])
    if row == 1 and f in (2, 3):
        rect(img, cx - 19, cy - 1, cx - 14, cy + 2, C["ember"])
    px(img, cx - 14, cy - 6, C["ember_core"])
    # Tail flame
    line(img, cx + 12, cy - 2, cx + 19, cy - 7 + (f % 2), C["ember"], 2)
    return add_pixel_outline(img, C["void"])


def draw_calcinated_knight(row, f):
    img = Image.new("RGBA", (64, 64), TRANSPARENT)
    bob = 1 if f in (2, 3, 4) else 0
    lunge = -8 if (row == 1 and f in (2, 3)) else (4 if row == 2 and f in (1, 2) else 0)
    cx, cy = 34 + lunge, 32 + bob
    ellipse(img, cx, 58, 11, 2.3, (11, 10, 13, 140))
    # Armored legs
    line(img, cx - 3, cy + 10, cx - 5, 56, C["steel_dk"], 4)
    line(img, cx + 3, cy + 10, cx + 5, 56, C["charcoal_hi"], 4)
    # Tattered crimson-ash cape
    for dy in range(0, 20):
        rect(img, cx + 4, cy - 4 + dy, cx + 10 + (dy // 5), cy - 4 + dy, C["blood_dk"] if dy % 2 == 0 else C["blood"])
    # Torso gothic armor
    shaded_box(img, cx - 6, cy - 5, cx + 6, cy + 9, C["charcoal_hi"], C["steel_dk"], C["steel_mid"], C["steel_hi"])
    line(img, cx - 4, cy, cx + 4, cy, C["ember_dk"])
    # Horned cracked knight helmet
    shaded_box(img, cx - 5, cy - 16, cx + 5, cy - 6, C["charcoal"], C["steel_dk"], C["steel_hi"])
    px(img, cx - 3, cy - 11, C["ember_core"])
    line(img, cx + 1, cy - 16, cx + 6, cy - 22, C["copper"], 2)
    line(img, cx - 2, cy - 16, cx - 5, cy - 21, C["copper"], 2)
    # Great calcinated halberd / sword swinging left
    ang = -155.0 if (row == 1 and f in (2, 3)) else (-70.0 if (row == 1 and f == 1) else -125.0 + math.sin(f) * 6)
    rad = math.radians(ang)
    hx, hy = cx - 7, cy + 2
    for d in range(-6, 24):
        px(img, hx + d * math.cos(rad), hy + d * math.sin(rad), C["steel_hi"] if d > 6 else C["copper_dk"])
        if d > 8:
            px(img, hx + d * math.cos(rad) + 1, hy + d * math.sin(rad), C["ember"] if d > 18 else C["steel_dk"])
    return add_pixel_outline(img, C["void"])


def draw_slag_golem(row, f):
    img = Image.new("RGBA", (80, 80), TRANSPARENT)
    bob = 1 if f in (2, 3) else 0
    lunge = -8 if (row == 1 and f in (2, 3)) else (4 if row == 2 and f in (1, 2) else 0)
    cx, cy = 42 + lunge, 40 + bob
    ellipse(img, cx, 72, 18, 3.5, (11, 10, 13, 150))
    # Massive basalt legs
    shaded_box(img, cx - 14, cy + 14, cx - 4, 71, C["void"], C["charcoal_hi"], C["steel_dk"])
    shaded_box(img, cx + 4, cy + 14, cx + 14, 71, C["void"], C["charcoal_hi"], C["steel_dk"])
    # Colossal furnace torso with molten slag cracks
    shaded_box(img, cx - 18, cy - 14, cx + 18, cy + 15, C["charcoal"], C["steel_dk"], C["steel_mid"], C["steel_hi"])
    # Glowing lava core & fissures
    ellipse(img, cx - 2, cy, 6, 7, C["ember"], C["ember_core"], C["blood"])
    line(img, cx - 12, cy - 8, cx - 2, cy, C["ember"])
    line(img, cx + 12, cy - 6, cx + 2, cy, C["ember"])
    line(img, cx - 10, cy + 10, cx - 2, cy + 4, C["ember_dk"])
    # Heavy stone head sunken between shoulders
    shaded_box(img, cx - 9, cy - 22, cx + 7, cy - 12, C["charcoal"], C["steel_dk"], C["steel_hi"])
    rect(img, cx - 7, cy - 18, cx - 2, cy - 16, C["ember_core"])
    # Huge slamming fist
    fist_x = cx - 28 if (row == 1 and f in (2, 3)) else cx - 20
    fist_y = cy + 14 if (row == 1 and f in (2, 3)) else cy + 2 + bob * 2
    line(img, cx - 15, cy - 6, fist_x, fist_y, C["steel_dk"], 7)
    shaded_box(img, fist_x - 7, fist_y - 6, fist_x + 6, fist_y + 7, C["charcoal"], C["copper_dk"], C["copper_hi"])
    if row == 1 and f in (2, 3):
        ellipse(img, fist_x - 3, fist_y + 7, 9, 3, C["ember"], C["ember_core"])
    return add_pixel_outline(img, C["void"])


def draw_boss_ignis_remnant(row, f):
    """128x128 Colossal Boss: Ignis-Vael, Vestige du Dragon des Cendres."""
    img = Image.new("RGBA", (128, 128), TRANSPARENT)
    t = f / 6.0
    hover = int(round(math.sin(t * math.tau) * 3))
    lunge = -10 if (row == 1 and f in (2, 3)) else (5 if row == 2 and f in (1, 2) else 0)
    cx, cy = 72 + lunge, 66 + hover

    # Ground lava aura shadow
    ellipse(img, 68, 117, 36, 5, (11, 10, 13, 170))
    ellipse(img, 68, 117, 24, 2.5, (240, 120, 50, 95))

    # Sweeping skeletal obsidian dragon wings
    wing_flap = int(round(math.sin(t * math.tau) * 8))
    # Rear wing
    line(img, cx + 4, cy - 14, cx + 36, cy - 48 + wing_flap, C["steel_dk"], 4)
    line(img, cx + 36, cy - 48 + wing_flap, cx + 48, cy - 16 + wing_flap, C["charcoal_hi"], 3)
    for rib in range(3):
        rx = cx + 16 + rib * 9
        ry = cy - 28 - rib * 6 + wing_flap
        line(img, rx, ry, rx + 12, ry + 26, C["abyss_dk"], 4)
        line(img, rx, ry, rx + 10, ry + 22, C["ember_dk"], 1)
    # Front towering wing
    line(img, cx + 10, cy - 10, cx + 42, cy - 42 - wing_flap // 2, C["steel_mid"], 5)
    line(img, cx + 42, cy - 42 - wing_flap // 2, cx + 52, cy - 4 - wing_flap // 2, C["steel_dk"], 4)
    for rib in range(4):
        rx = cx + 18 + rib * 8
        ry = cy - 20 - rib * 5 - wing_flap // 2
        line(img, rx, ry, rx + 6, ry + 28, C["steel_dk"], 3)
        line(img, rx + 2, ry + 4, rx + 6, ry + 26, C["blood_dk"], 2)

    # Serpentine obsidian tail curving behind
    for s in range(18):
        tx = cx + 12 + s * 2
        ty = cy + 20 + int(math.sin(s * 0.4 + f) * 5) - (s // 3)
        ellipse(img, tx, ty, max(2, 6 - s // 4), max(2, 5 - s // 4), C["charcoal_hi"], C["steel_mid"], C["void"])

    # Heavy draconic legs planted on volcanic floor
    shaded_box(img, cx - 10, cy + 20, cx + 4, 114, C["void"], C["charcoal_hi"], C["steel_dk"])
    shaded_box(img, cx + 10, cy + 18, cx + 24, 114, C["void"], C["charcoal_hi"], C["steel_dk"])
    # Molten claws
    for claw_x in (cx - 12, cx - 8, cx + 8):
        line(img, claw_x, 114, claw_x - 5, 116, C["ash"], 2)

    # Colossal skeletal ribcage with blazing molten dragon-heart inside!
    ellipse(img, cx + 2, cy + 4, 22, 18, C["charcoal_hi"], C["steel_dk"], C["void"])
    ellipse(img, cx - 2, cy + 4, 12, 10, C["ember"], C["ember_core"], C["blood"])
    for r_idx in range(-2, 3):
        ry = cy + 4 + r_idx * 6
        line(img, cx - 16, ry, cx + 14, ry - 2, C["ash_dk"], 3)
        line(img, cx - 16, ry - 1, cx + 14, ry - 3, C["ash"], 1)

    # Armored dragon neck & skull head facing LEFT
    hx, hy = cx - 26, cy - 16 + (4 if row == 1 and f in (2, 3) else 0)
    line(img, cx - 8, cy - 6, hx + 6, hy + 4, C["steel_dk"], 12)
    line(img, cx - 8, cy - 8, hx + 6, hy + 2, C["steel_mid"], 5)
    # Violet abyssal fissures along neck
    line(img, cx - 14, cy - 10, hx + 8, hy + 2, C["abyss_glow"], 1)

    # Dragon Skull Head
    shaded_box(img, hx - 18, hy - 11, hx + 10, hy + 3, C["steel_dk"], C["ash_dk"], C["ash"], C["ash_hi"])
    # Horns swept back
    line(img, hx + 4, hy - 10, hx + 22, hy - 26, C["gold_dk"], 4)
    line(img, hx + 4, hy - 11, hx + 21, hy - 26, C["gold_hi"], 2)
    line(img, hx - 2, hy - 10, hx + 12, hy - 24, C["steel_mid"], 3)
    # Blazing Dragon Eye
    rect(img, hx - 8, hy - 7, hx - 4, hy - 4, C["ember_core"])
    px(img, hx - 6, hy - 6, C["void"])
    # Articulated Lower Jaw + Fire Breath on Attack!
    jaw_open = 10 if (row == 1 and f in (1, 2, 3)) else 3
    shaded_box(img, hx - 16, hy + 3 + jaw_open, hx + 6, hy + 8 + jaw_open, C["steel_dk"], C["ash_dk"], C["ash"])
    # Teeth
    for tx in range(hx - 15, hx + 2, 4):
        px(img, tx, hy + 4, C["ash_hi"])
        px(img, tx + 1, hy + 2 + jaw_open, C["ash_hi"])
    # Molten throat glow
    if row == 1 and f in (2, 3):
        for bx in range(hx - 48, hx - 14):
            spread = max(2, int((hx - 14 - bx) * 0.32))
            for by in range(hy + 2 - spread, hy + 7 + spread):
                if (bx + by + f) % 2 == 0:
                    px(img, bx, by, C["ember_core"] if abs(by - (hy + 4)) < spread * 0.45 else C["ember"])
    else:
        ellipse(img, hx - 8, hy + 4, 5, 3, C["ember"], C["ember_core"])

    return add_pixel_outline(img, C["void"])


# =============================================================================
# 2. FIVE ORIGINAL DRACONIC FAMILIARS x 3 VISUAL EVOLUTIONS (48x48 x 6 frames)
# =============================================================================

def draw_familiar_frame(species: str, evo: int, f: int) -> Image.Image:
    img = Image.new("RGBA", (48, 48), TRANSPARENT)
    bob = int(round(math.sin(f * math.tau / 6.0) * 2.5))
    cx, cy = 24, 26 + bob
    size_bonus = (evo - 1) * 2

    if species == "ember_dragon":
        # Jeune dragon -> Drake de Cendre -> Wyrm de Braise Ancien
        body_c = [C["copper"], C["blood"], C["gold"]][evo - 1]
        hi_c = [C["copper_hi"], C["ember"], C["gold_hi"]][evo - 1]
        dk_c = [C["copper_dk"], C["blood_dk"], C["gold_dk"]][evo - 1]
        flap = int(round(math.sin(f * math.tau / 6.0) * 4))
        # Wings
        line(img, cx - 3, cy - 2, cx - 12 - size_bonus, cy - 10 + flap, dk_c, 3)
        line(img, cx - 3, cy - 2, cx - 12 - size_bonus, cy - 10 + flap, hi_c, 1)
        line(img, cx - 5, cy, cx - 10 - size_bonus, cy - 3 + flap, C["ember"], 2)
        # Body & tail
        ellipse(img, cx, cy + 2, 6 + evo, 5 + evo // 2, body_c, hi_c, dk_c)
        line(img, cx - 6, cy + 4, cx - 14, cy + 7 - flap // 2, body_c, 2)
        px(img, cx - 15, cy + 7 - flap // 2, C["ember_core"])
        # Head & horns
        ellipse(img, cx + 6, cy - 4, 5, 4, body_c, hi_c, dk_c)
        px(img, cx + 8, cy - 5, C["ember_core"])
        if evo >= 2:
            line(img, cx + 4, cy - 7, cx, cy - 13 - evo, C["gold_hi"], 2)
        if evo == 3:
            # Ancient ember crown aura
            for a in range(6):
                ang = a * math.tau / 6 + f * 0.4
                px(img, cx + math.cos(ang) * 14, cy + math.sin(ang) * 12, C["ember_core"])

    elif species == "spectral_raven":
        # Corbeau Spectral -> Corbeau Abyssal -> Souverain des Ombres
        body_c = [C["abyss_dk"], C["abyss"], C["abyss_hi"]][evo - 1]
        glow_c = [C["abyss_glow"], C["ash"], C["gold_spec"]][evo - 1]
        flap = int(round(math.cos(f * math.tau / 6.0) * 5))
        # Wings
        line(img, cx - 2, cy, cx - 14 - size_bonus, cy - 6 + flap, body_c, 4)
        line(img, cx + 2, cy - 2, cx + 11 + size_bonus, cy - 9 + flap, body_c, 3)
        line(img, cx - 4, cy, cx - 13 - size_bonus, cy - 6 + flap, glow_c, 1)
        # Body & beak
        ellipse(img, cx, cy + 1, 5 + evo // 2, 6, body_c, C["abyss_hi"], C["void"])
        ellipse(img, cx + 4, cy - 6, 4, 4, body_c, C["abyss_hi"], C["void"])
        line(img, cx + 8, cy - 6, cx + 13, cy - 5, C["ash"], 2)
        px(img, cx + 6, cy - 7, C["ember_core"] if evo == 3 else glow_c)
        if evo >= 2:
            for i in range(3):
                px(img, cx - 6 + i * 3, cy + 9 + ((f + i) % 3), C["abyss_glow"])

    elif species == "ash_wolf":
        # Loup des Cendres -> Loup de Givre-Cendre -> Fenrir Calciné
        cy = 32 + (1 if f % 2 == 0 else 0)
        fur = [C["steel_mid"], C["ash_dk"], C["ash"]][evo - 1]
        dk = [C["steel_dk"], C["steel"], C["steel_mid"]][evo - 1]
        # Legs
        st = int(round(math.sin(f * math.tau / 6.0) * 2))
        line(img, cx - 6, cy + 4, cx - 7 - st, 43, dk, 2)
        line(img, cx + 5, cy + 4, cx + 6 + st, 43, dk, 2)
        # Body & fiery/ash mane
        ellipse(img, cx, cy, 9 + evo, 5 + evo // 2, fur, C["ash_hi"], dk)
        ellipse(img, cx + 8, cy - 5, 5, 4, fur, C["ash_hi"], dk)
        px(img, cx + 10, cy - 6, C["ember_core"])
        # Tail
        line(img, cx - 9, cy - 1, cx - 15, cy - 6 + st, C["ember"] if evo == 3 else fur, 3)
        if evo >= 2:
            for s in range(3):
                line(img, cx - 3 + s * 4, cy - 5, cx - 1 + s * 4, cy - 10 - evo, C["ember"] if evo == 3 else C["gold"], 2)

    elif species == "obsidian_golem":
        # Golem d'Obsidienne -> Sentinelle Runique -> Colosse Draconique
        shaded_box(img, cx - 8 - evo, cy - 7 - evo, cx + 8 + evo, cy + 9, C["void"], C["charcoal_hi"], C["abyss_hi"], C["ash"])
        # Floating rock arms
        arm_y = cy + (2 if f % 2 == 0 else -1)
        shaded_box(img, cx - 15 - evo, arm_y - 3, cx - 10, arm_y + 4, C["void"], C["abyss_dk"], C["abyss_hi"])
        shaded_box(img, cx + 10, arm_y - 3, cx + 15 + evo, arm_y + 4, C["void"], C["abyss_dk"], C["abyss_hi"])
        # Runic core
        core = [C["abyss_glow"], C["ember"], C["gold_spec"]][evo - 1]
        rect(img, cx - 2, cy - 2, cx + 2, cy + 2, core)
        px(img, cx + 3, cy - 5, core)
        px(img, cx - 3, cy - 5, core)

    else:
        # Esprit de Braise -> Phénix de Cendre -> Âme Draconique Pure
        outer = [C["ember_dk"], C["ember"], C["gold"]][evo - 1]
        inner = [C["ember"], C["ember_hi"], C["ember_core"]][evo - 1]
        ellipse(img, cx, cy, 6 + evo * 2, 7 + evo * 2, outer, inner, C["blood_dk"])
        ellipse(img, cx, cy + 1, 4 + evo, 5 + evo, inner, C["ember_core"], outer)
        # Rising flame tongues
        for t_i in range(-2, 3):
            fh = 6 + ((f + t_i * 2) % 5) + evo * 2
            line(img, cx + t_i * 2, cy - 4, cx + t_i * 3, cy - 4 - fh, inner, 2)
        # Expressive dark glowing eyes
        px(img, cx + 2, cy, C["void"])
        px(img, cx + 5, cy, C["void"])

    return add_pixel_outline(img, C["void"])


# =============================================================================
# 3. ANIMATED FORGE PROPS & COMBAT VFX SPRITESHEETS
# =============================================================================

def generate_forge_and_vfx():
    # 3a. Furnace roaring flame overlay (8 frames x 96x96)
    furn = Image.new("RGBA", (96 * 8, 96), TRANSPARENT)
    for f in range(8):
        tile = Image.new("RGBA", (96, 96), TRANSPARENT)
        for i in range(18):
            ang = (i / 18.0) * math.tau + f * 0.4
            rx = 48 + int(math.cos(ang) * (10 + (i % 7) * 3))
            ry = 62 - int(((f * 6 + i * 9) % 42))
            col = C["ember_core"] if ry > 46 else (C["ember"] if ry > 30 else C["copper"])
            px(tile, rx, ry, col)
            px(tile, rx + 1, ry, col)
        # Pulsing molten pour stream center
        pulse = 1 if f % 2 == 0 else 0
        rect(tile, 43 - pulse, 52, 53 + pulse, 88, (240, 120, 50, 190))
        rect(tile, 46, 54, 50, 86, (255, 224, 138, 220))
        furn.paste(tile, (f * 96, 0))
    furn.save(os.path.join(FORGE_DIR, "forge_furnace_overlay.png"))

    # 3b. Runic Anvil + Strike Shockwave (6 frames x 80x64)
    anvil = Image.new("RGBA", (80 * 6, 64), TRANSPARENT)
    for f in range(6):
        tile = Image.new("RGBA", (80, 64), TRANSPARENT)
        # Stone pedestal
        shaded_box(tile, 20, 44, 60, 58, C["void"], C["charcoal_hi"], C["steel_dk"])
        # Massive dark iron anvil horn + top face
        shaded_box(tile, 14, 24, 66, 33, C["charcoal"], C["steel_dk"], C["steel_hi"], C["steel_spec"])
        shaded_box(tile, 6, 25, 16, 30, C["charcoal"], C["steel_dk"], C["steel_mid"])  # Horn left
        shaded_box(tile, 26, 33, 54, 44, C["void"], C["charcoal_hi"], C["steel"])  # Waist
        # Glowing ancient runes carved into anvil waist
        rune_col = C["ember_core"] if f in (1, 2, 3) else C["ember"]
        for rx in (31, 39, 47):
            line(tile, rx, 36, rx, 41, rune_col)
            px(tile, rx + 1, 38, rune_col)
        # Impact spark burst on frames 1..3
        if f in (1, 2, 3):
            r = f * 7
            for a in range(12):
                ang = a * math.tau / 12.0
                sx = int(40 + math.cos(ang) * r)
                sy = int(24 + math.sin(ang) * (r * 0.6))
                px(tile, sx, sy, C["ember_core"] if a % 2 == 0 else C["ember"])
                px(tile, sx + 1, sy, C["gold_hi"])
            ellipse(tile, 40, 24, 10 - f * 2, 4, (255, 224, 138, 180))
        tile = add_pixel_outline(tile, C["void"])
        anvil.paste(tile, (f * 80, 0))
    anvil.save(os.path.join(FORGE_DIR, "forge_anvil_anim.png"))

    # 3c. Pulsing Draconic Crystal (6 frames x 48x64)
    crys = Image.new("RGBA", (48 * 6, 64), TRANSPARENT)
    for f in range(6):
        tile = Image.new("RGBA", (48, 64), TRANSPARENT)
        bob = int(round(math.sin(f * math.tau / 6.0) * 3))
        cx, cy = 24, 32 + bob
        # Faceted hexagonal crystal
        for dy in range(-18, 19):
            w = max(1, int(9 - abs(dy) * 0.48))
            for dx in range(-w, w + 1):
                col = C["abyss_glow"] if dx < -w // 2 else (C["abyss_hi"] if dx < 1 else C["abyss_dk"])
                if abs(dx) <= 1 and abs(dy) <= 6 and f % 2 == 0:
                    col = C["gold_spec"]
                px(tile, cx + dx, cy + dy, col)
        tile = add_pixel_outline(tile, C["void"])
        crys.paste(tile, (f * 48, 0))
    crys.save(os.path.join(FORGE_DIR, "forge_crystal_anim.png"))

    # 3d. Combat VFX: Slash Arc (6f x 64x64)
    slash = Image.new("RGBA", (64 * 6, 64), TRANSPARENT)
    for f in range(6):
        tile = Image.new("RGBA", (64, 64), TRANSPARENT)
        start_a = -110 + f * 28
        end_a = start_a + 95
        for deg in range(start_a, end_a, 2):
            rad = math.radians(deg)
            for rad_r in range(18, 28 - f):
                x = 24 + int(math.cos(rad) * rad_r)
                y = 32 + int(math.sin(rad) * rad_r)
                col = C["ember_core"] if rad_r >= 24 else (C["ember"] if rad_r >= 21 else C["blood_glow"])
                alpha = max(40, 255 - f * 38)
                px(tile, x, y, (col[0], col[1], col[2], alpha))
        slash.paste(tile, (f * 64, 0))
    slash.save(os.path.join(VFX_DIR, "vfx_slash.png"))

    # 3e. Legendary Reveal Beam (6f x 64x128)
    beam = Image.new("RGBA", (64 * 6, 128), TRANSPARENT)
    for f in range(6):
        tile = Image.new("RGBA", (64, 128), TRANSPARENT)
        bw = [4, 14, 24, 20, 12, 4][f]
        for y in range(0, 128):
            for x in range(32 - bw, 32 + bw):
                dist = abs(x - 32) / max(1.0, bw)
                if dist < 0.35:
                    col = (255, 240, 188, 225)
                elif dist < 0.7:
                    col = (240, 120, 50, 165)
                else:
                    col = (197, 163, 92, 90)
                px(tile, x, y, col)
        beam.paste(tile, (f * 64, 0))
    beam.save(os.path.join(VFX_DIR, "vfx_legendary_beam.png"))


# =============================================================================
# 4. PREMIUM SCULPTED PIXEL-ART UI KIT (9-Slice Panels, Buttons, Slots, Icons)
# =============================================================================

def make_9slice_panel(filename, fill, border_dk, border_mid, border_hi, corner_accent):
    img = Image.new("RGBA", (48, 48), TRANSPARENT)
    rect(img, 2, 2, 45, 45, fill)
    # Subtle stone/metal pixel grain
    for y in range(5, 43):
        for x in range(5, 43):
            if (x * 7 + y * 13) % 19 == 0:
                px(img, x, y, (fill[0] + 6, fill[1] + 6, fill[2] + 8, fill[3]))
    # Outer dark outline
    rect(img, 1, 0, 46, 0, C["void"])
    rect(img, 1, 47, 46, 47, C["void"])
    rect(img, 0, 1, 0, 46, C["void"])
    rect(img, 47, 1, 47, 46, C["void"])
    # Beveled sculpted metallic frame (3px thick)
    rect(img, 1, 1, 46, 1, border_hi)
    rect(img, 1, 1, 1, 46, border_hi)
    rect(img, 2, 2, 45, 2, border_mid)
    rect(img, 2, 2, 2, 45, border_mid)
    rect(img, 1, 46, 46, 46, border_dk)
    rect(img, 46, 1, 46, 46, border_dk)
    rect(img, 2, 45, 45, 45, border_dk)
    rect(img, 45, 2, 45, 45, border_dk)
    # Inner dark recess line
    rect(img, 3, 3, 44, 3, C["void"])
    rect(img, 3, 44, 44, 44, C["void"])
    rect(img, 3, 3, 3, 44, C["void"])
    rect(img, 44, 3, 44, 44, C["void"])
    # Forged corner rivets & gothic brackets
    for cx, cy in ((3, 3), (44, 3), (3, 44), (44, 44)):
        rect(img, cx - 2, cy - 2, cx + 2, cy + 2, border_dk)
        rect(img, cx - 1, cy - 1, cx + 1, cy + 1, corner_accent)
        px(img, cx - 1, cy - 1, C["gold_spec"])
    img.save(os.path.join(UI_ROOT, filename))


def make_button(filename, top_col, mid_col, bot_col, trim_col, pressed=False):
    img = Image.new("RGBA", (48, 28), TRANSPARENT)
    y_off = 1 if pressed else 0
    rect(img, 1, y_off, 46, 27, C["void"])
    shaded_box(img, 2, 1 + y_off, 45, 25, bot_col, mid_col, top_col, C["gold_spec"] if not pressed else trim_col)
    # Carved horizontal highlight & bottom bevel
    line(img, 4, 2 + y_off, 43, 2 + y_off, top_col)
    line(img, 4, 24, 43, 24, bot_col)
    # Side rivets
    for rx in (5, 42):
        rect(img, rx, 12 + y_off, rx + 1, 13 + y_off, trim_col)
    img.save(os.path.join(UI_ROOT, filename))


def make_rarity_slot(filename, rim_dk, rim_mid, rim_hi, glow=None):
    img = Image.new("RGBA", (40, 40), TRANSPARENT)
    rect(img, 0, 0, 39, 39, C["void"])
    rect(img, 1, 1, 38, 38, rim_dk)
    rect(img, 2, 2, 37, 37, rim_mid)
    line(img, 2, 2, 37, 2, rim_hi)
    line(img, 2, 2, 2, 37, rim_hi)
    rect(img, 4, 4, 35, 35, (21, 20, 25, 235))
    # Inner corner ornaments
    for cx, cy in ((3, 3), (36, 3), (3, 36), (36, 36)):
        px(img, cx, cy, glow or rim_hi)
    if glow:
        for i in range(6, 34, 4):
            px(img, i, 3, glow)
            px(img, i, 36, glow)
    img.save(os.path.join(UI_ROOT, filename))


def make_ui_icons():
    """Hand-pixeled 24x24 dark-fantasy icons for Tabs, Currencies, Stats, and Clan Emblems."""
    def save_icon(name, draw_fn):
        im = Image.new("RGBA", (24, 24), TRANSPARENT)
        draw_fn(im)
        add_pixel_outline(im, C["void"]).save(os.path.join(ICON_UI_DIR, f"{name}.png"))

    # Tabs
    def ic_battle(im):
        line(im, 4, 19, 19, 4, C["steel_hi"], 2)
        line(im, 5, 18, 18, 5, C["ash_hi"], 1)
        line(im, 19, 19, 4, 4, C["copper_hi"], 2)
        rect(im, 5, 15, 8, 18, C["gold"])
        rect(im, 15, 15, 18, 18, C["gold"])

    def ic_forge(im):
        # Anvil + glowing hammer
        shaded_box(im, 4, 13, 20, 17, C["charcoal_hi"], C["steel"], C["steel_spec"])
        shaded_box(im, 8, 17, 16, 20, C["charcoal"], C["steel_dk"], C["steel_mid"])
        line(im, 7, 11, 15, 4, C["copper"], 2)
        shaded_box(im, 13, 3, 20, 8, C["ember_dk"], C["ember"], C["ember_core"])

    def ic_hero(im):
        # Knight helmet
        shaded_box(im, 6, 5, 17, 18, C["steel_dk"], C["steel_mid"], C["ash"])
        rect(im, 8, 10, 16, 12, C["void"])
        px(im, 10, 11, C["ember_core"])
        px(im, 14, 11, C["ember_core"])
        line(im, 11, 3, 11, 6, C["gold_hi"], 2)

    def ic_familiars(im):
        # Dragon crest / wing
        ellipse(im, 12, 13, 6, 5, C["ember_dk"], C["ember"], C["blood_dk"])
        line(im, 11, 8, 5, 3, C["gold_hi"], 2)
        line(im, 13, 8, 19, 3, C["gold_hi"], 2)
        px(im, 10, 12, C["ember_core"])
        px(im, 14, 12, C["ember_core"])

    def ic_tech(im):
        # Ancient glowing rune star
        for deg in range(0, 360, 45):
            r = math.radians(deg)
            line(im, 12, 12, 12 + math.cos(r) * 8, 12 + math.sin(r) * 8, C["abyss_glow"], 1)
        ellipse(im, 12, 12, 4, 4, C["abyss"], C["abyss_glow"], C["abyss_dk"])
        rect(im, 11, 11, 13, 13, C["gold_spec"])

    def ic_clans(im):
        # Heraldic gothic shield banner
        shaded_box(im, 5, 4, 18, 15, C["blood_dk"], C["blood"], C["blood_hi"])
        for dy in range(5):
            rect(im, 5 + dy, 15 + dy, 18 - dy, 15 + dy, C["blood"])
        line(im, 12, 6, 12, 17, C["gold_hi"], 2)
        line(im, 7, 10, 17, 10, C["gold_hi"], 2)

    def ic_pvp(im):
        # Crowned skull / ranked crest
        shaded_box(im, 6, 5, 17, 9, C["gold_dk"], C["gold"], C["gold_spec"])
        ellipse(im, 12, 14, 5, 5, C["ash_dk"], C["ash"], C["steel_dk"])
        px(im, 10, 13, C["ember"])
        px(im, 14, 13, C["ember"])

    def ic_codex(im):
        # Ancient grimoire
        shaded_box(im, 5, 4, 19, 20, C["copper_dk"], C["copper"], C["copper_hi"])
        rect(im, 7, 6, 17, 18, C["charcoal_hi"])
        rect(im, 10, 9, 14, 14, C["gold_hi"])

    # Currencies
    def ic_gold(im):
        ellipse(im, 12, 12, 7, 7, C["gold"], C["gold_spec"], C["gold_dk"])
        rect(im, 11, 8, 12, 16, C["gold_dk"])

    def ic_embers(im):
        ellipse(im, 12, 14, 6, 6, C["ember"], C["ember_core"], C["blood"])
        line(im, 12, 10, 12, 4, C["ember_hi"], 2)
        px(im, 12, 3, C["ember_core"])

    def ic_shards(im):
        for dy in range(-8, 9):
            w = max(1, 5 - abs(dy) // 2)
            rect(im, 12 - w, 12 + dy, 12 + w, 12 + dy, C["abyss_hi"] if dy < 0 else C["abyss"])
        line(im, 11, 6, 11, 16, C["abyss_glow"])

    def ic_anvil(im):
        shaded_box(im, 4, 10, 20, 15, C["charcoal"], C["steel_mid"], C["ash"])
        shaded_box(im, 8, 15, 16, 19, C["charcoal"], C["steel_dk"], C["steel"])
        px(im, 12, 12, C["ember_core"])

    # Emblems
    for name, fn in [
        ("tab_battle", ic_battle),
        ("tab_forge", ic_forge),
        ("tab_hero", ic_hero),
        ("tab_familiars", ic_familiars),
        ("tab_tech", ic_tech),
        ("tab_clans", ic_clans),
        ("tab_pvp", ic_pvp),
        ("tab_codex", ic_codex),
        ("cur_gold", ic_gold),
        ("cur_embers", ic_embers),
        ("cur_shards", ic_shards),
        ("cur_anvil", ic_anvil),
        ("emblem_anvil", ic_forge),
        ("emblem_dragon", ic_familiars),
        ("emblem_obsidian", ic_shards),
    ]:
        save_icon(name, fn)


def generate_ui_kit():
    make_9slice_panel("panel_dark_steel.png", (21, 20, 25, 242), C["charcoal"], C["steel_dk"], C["steel_mid"], C["copper"])
    make_9slice_panel("panel_copper_frame.png", (26, 21, 24, 245), C["copper_dk"], C["copper"], C["copper_hi"], C["gold"])
    make_9slice_panel("panel_gold_ornate.png", (24, 20, 25, 248), C["gold_dk"], C["gold"], C["gold_hi"], C["ember"])
    make_9slice_panel("panel_abyss_frame.png", (24, 18, 34, 245), C["abyss_dk"], C["abyss"], C["abyss_hi"], C["abyss_glow"])

    make_button("btn_copper_normal.png", C["copper_hi"], C["copper"], C["copper_dk"], C["gold_hi"], False)
    make_button("btn_copper_pressed.png", C["copper"], C["copper_dk"], C["void"], C["ember"], True)
    make_button("btn_blood_normal.png", C["blood_hi"], C["blood"], C["blood_dk"], C["gold"], False)
    make_button("btn_blood_pressed.png", C["blood"], C["blood_dk"], C["void"], C["ember"], True)
    make_button("btn_gold_normal.png", C["gold_hi"], C["gold"], C["gold_dk"], C["ember_core"], False)
    make_button("btn_gold_pressed.png", C["gold"], C["gold_dk"], C["void"], C["ember"], True)
    make_button("btn_dark_normal.png", C["steel_mid"], C["steel_dk"], C["charcoal"], C["copper"], False)
    make_button("btn_dark_pressed.png", C["steel_dk"], C["charcoal"], C["void"], C["ember"], True)

    make_rarity_slot("slot_empty.png", C["charcoal"], C["steel_dk"], C["steel"])
    make_rarity_slot("slot_common.png", C["steel_dk"], C["steel_mid"], C["ash_dk"])
    make_rarity_slot("slot_rare.png", C["copper_dk"], C["copper"], C["copper_hi"], C["ember"])
    make_rarity_slot("slot_epic.png", C["abyss_dk"], C["abyss"], C["abyss_glow"], C["abyss_glow"])
    make_rarity_slot("slot_legendary.png", C["gold_dk"], C["gold"], C["gold_spec"], C["ember_core"])
    make_rarity_slot("slot_mythic.png", C["blood_dk"], C["ember"], C["ember_core"], C["gold_spec"])

    make_ui_icons()


def main():
    # 1. Generate Enemies + Boss
    enemy_specs = [
        ("enemy_ash_ghoul.png", 64, 64, draw_ash_ghoul),
        ("enemy_ember_hound.png", 64, 64, draw_ember_hound),
        ("enemy_calcinated_knight.png", 64, 64, draw_calcinated_knight),
        ("enemy_slag_golem.png", 80, 80, draw_slag_golem),
        ("boss_ignis_remnant.png", 128, 128, draw_boss_ignis_remnant),
    ]
    for fname, fw, fh, fn in enemy_specs:
        sheet = Image.new("RGBA", (fw * 6, fh * 3), TRANSPARENT)
        for row in range(3):
            for f in range(6):
                sheet.paste(fn(row, f), (f * fw, row * fh))
        sheet.save(os.path.join(ENEMY_DIR, fname))

    # 2. Generate 5 Familiars x 3 Visual Evolutions
    species_list = ["ember_dragon", "spectral_raven", "ash_wolf", "obsidian_golem", "ember_spirit"]
    for sp in species_list:
        for evo in (1, 2, 3):
            sheet = Image.new("RGBA", (48 * 6, 48), TRANSPARENT)
            for f in range(6):
                sheet.paste(draw_familiar_frame(sp, evo, f), (f * 48, 0))
            sheet.save(os.path.join(FAM_DIR, f"fam_{sp}_e{evo}.png"))

    # 3. Forge animated props & VFX
    generate_forge_and_vfx()

    # 4. Sculpted Pixel Art UI Kit
    generate_ui_kit()

    # 5. Export Boss + Familiars preview sheet for visual inspection
    boss = Image.open(os.path.join(ENEMY_DIR, "boss_ignis_remnant.png"))
    boss_prev = Image.new("RGBA", (128 * 3, 128), C["charcoal"])
    for idx, (r, f) in enumerate(((0, 0), (1, 2), (0, 3))):
        boss_prev.alpha_composite(boss.crop((f * 128, r * 128, (f + 1) * 128, (r + 1) * 128)), (idx * 128, 0))
    boss_prev.resize((boss_prev.width * 2, boss_prev.height * 2), Image.Resampling.NEAREST).save(
        "/home/antigravity/forgebound/tools/art_pipeline/preview_boss_ignis.png"
    )
    print("Generated all Enemies, Boss Ignis-Vael, 15 Familiar Evolution sheets, Forge VFX, and Pixel-Art UI Kit!")


if __name__ == "__main__":
    main()
