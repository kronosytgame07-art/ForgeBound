"""Generate FORGEBOUND's anatomical 64x64 modular pixel-art hero base, exact anchor JSON,
all 50 modular equipment spritesheets (10 slots x 5 tiers), and 32x32 pixel-art item icons.
"""
import json
import math
import os
from PIL import Image
from palette import C, TRANSPARENT, px, rect, line, ellipse, shaded_box, add_pixel_outline

SPRITE_ROOT = "/home/antigravity/forgebound/godot_project/assets/sprites"
DATA_ROOT = "/home/antigravity/forgebound/godot_project/assets/data"
HERO_DIR = os.path.join(SPRITE_ROOT, "hero")
EQUIP_DIR = os.path.join(SPRITE_ROOT, "equipment")
ICON_DIR = os.path.join(SPRITE_ROOT, "icons", "items")

for d in (HERO_DIR, EQUIP_DIR, ICON_DIR, DATA_ROOT):
    os.makedirs(d, exist_ok=True)

FRAME_W, FRAME_H = 64, 64
FRAMES_PER_ROW = 6
ANIMS = ["idle", "walk", "attack", "forge_strike", "victory"]

# Tier visual material palettes strictly derived from the FORGEBOUND palette
TIER_MATS = {
    1: {  # Fer Calciné / Cendre (Common)
        "dk": C["steel_dk"],
        "mid": C["steel"],
        "hi": C["steel_mid"],
        "spec": C["steel_hi"],
        "accent": C["leather"],
        "glow": None,
    },
    2: {  # Cuivre Ancien & Acier Forgé (Rare)
        "dk": C["copper_dk"],
        "mid": C["copper"],
        "hi": C["copper_hi"],
        "spec": C["gold_hi"],
        "accent": C["steel_mid"],
        "glow": C["ember_dk"],
    },
    3: {  # Acier Rouge Sang (Epic)
        "dk": C["blood_dk"],
        "mid": C["blood"],
        "hi": C["blood_hi"],
        "spec": C["ash"],
        "accent": C["gold"],
        "glow": C["ember"],
    },
    4: {  # Obsidienne Abyssale (Epic+/Ancient)
        "dk": C["abyss_dk"],
        "mid": C["abyss"],
        "hi": C["abyss_hi"],
        "spec": C["abyss_glow"],
        "accent": C["gold"],
        "glow": C["abyss_glow"],
    },
    5: {  # Draconique Légendaire (Or Ancien + Braise Incandescente)
        "dk": C["gold_dk"],
        "mid": C["gold"],
        "hi": C["gold_hi"],
        "spec": C["gold_spec"],
        "accent": C["blood"],
        "glow": C["ember"],
        "core": C["ember_core"],
    },
}


def compute_pose(anim: str, frame: int) -> dict:
    """Return exact anatomical pixel anchors inside a 64x64 frame facing RIGHT."""
    t = frame / float(FRAMES_PER_ROW)
    bob = 0
    lean = 0
    l_foot = (27, 56)
    r_foot = (35, 56)
    l_hand_off = (6, 4)
    r_hand_off = (-6, 5)
    weapon_angle = -24.0
    swing_arc = False
    cloak_phase = math.sin(t * math.tau)

    if anim == "idle":
        bob = 1 if frame in (2, 3, 4) else 0
        weapon_angle = -26.0 + math.sin(t * math.tau) * 4.5
        r_hand_off = (-5, 5 + bob)
        l_hand_off = (7, 4 + bob)
    elif anim == "walk":
        stride = math.sin(t * math.tau)
        bob = -1 if frame in (1, 4) else 0
        lean = 1
        l_foot = (27 + int(round(stride * 5)), 56 - max(0, int(round(stride * 2))))
        r_foot = (35 - int(round(stride * 5)), 56 - max(0, int(round(-stride * 2))))
        r_hand_off = (-5 - int(round(stride * 3)), 4 + bob)
        l_hand_off = (7 + int(round(stride * 3)), 4 + bob)
        weapon_angle = -20.0 - stride * 14.0
    elif anim == "attack":
        # 0: windup, 1: high backswing, 2: explosive cleave, 3: impact follow-through, 4-5: recover
        seq = [
            (0, -1, (-9, -3), (6, 3), -105.0, False),
            (-1, -2, (-11, -7), (5, 2), -145.0, False),
            (1, 3, (9, -1), (2, 6), 28.0, True),
            (1, 4, (11, 5), (1, 7), 58.0, True),
            (0, 2, (5, 6), (4, 5), 25.0, False),
            (0, 0, (-3, 5), (6, 4), -18.0, False),
        ]
        bob, lean, r_hand_off, l_hand_off, weapon_angle, swing_arc = seq[frame]
        if frame in (2, 3):
            r_foot = (38, 56)
            l_foot = (24, 56)
    elif anim == "forge_strike":
        # Overhead blacksmith hammer strike
        seq = [
            (0, 0, (-6, -4), (4, 2), -110.0, False),
            (-1, -1, (-4, -10), (3, 1), -155.0, False),
            (-1, 0, (1, -11), (4, 1), -168.0, False),
            (2, 3, (11, 4), (4, 5), 14.0, True),
            (2, 3, (10, 5), (4, 5), 18.0, False),
            (0, 1, (-2, 2), (5, 4), -48.0, False),
        ]
        bob, lean, r_hand_off, l_hand_off, weapon_angle, swing_arc = seq[frame]
    elif anim == "victory":
        pulse = -1 if frame in (1, 2, 4) else 0
        bob = pulse
        r_hand_off = (5, -8 + pulse)
        l_hand_off = (8, 3)
        weapon_angle = -88.0 + math.sin(t * math.tau) * 5.0

    cx = 31 + lean
    torso = (cx, 33 + bob)
    head = (cx + 1, 20 + bob)
    waist = (cx, 41 + bob)
    l_shoulder = (cx + 5, 29 + bob)   # front-facing far shoulder (offhand side)
    r_shoulder = (cx - 5, 29 + bob)   # near shoulder (main weapon side)
    l_hand = (torso[0] + l_hand_off[0], torso[1] + l_hand_off[1])
    r_hand = (torso[0] + r_hand_off[0], torso[1] + r_hand_off[1])

    return {
        "head": list(head),
        "torso": list(torso),
        "waist": list(waist),
        "l_shoulder": list(l_shoulder),
        "r_shoulder": list(r_shoulder),
        "l_hand": list(l_hand),
        "r_hand": list(r_hand),
        "l_foot": list(l_foot),
        "r_foot": list(r_foot),
        "weapon_angle": round(weapon_angle, 2),
        "swing_arc": swing_arc,
        "cloak_phase": round(cloak_phase, 3),
    }


def draw_hero_base_frame(pose: dict) -> Image.Image:
    """Draw the bare anatomical Forgemaster Heir body (under-tunic, dark iron greaves silhouette, face/arms)."""
    img = Image.new("RGBA", (FRAME_W, FRAME_H), TRANSPARENT)
    hx, hy = pose["head"]
    tx, ty = pose["torso"]
    wx, wy = pose["waist"]
    lsx, lsy = pose["l_shoulder"]
    rsx, rsy = pose["r_shoulder"]
    lhx, lhy = pose["l_hand"]
    rhx, rhy = pose["r_hand"]
    lfx, lfy = pose["l_foot"]
    rfx, rfy = pose["r_foot"]

    # Ground shadow (soft charcoal oval)
    for x in range(20, 44):
        for y in range(57, 61):
            if ((x - 32) / 11.0) ** 2 + ((y - 59) / 2.2) ** 2 <= 1.0:
                px(img, x, y, (11, 10, 13, 140))

    # Rear arm (left arm)
    line(img, lsx, lsy, lhx, lhy, C["charcoal_hi"], thickness=3)
    line(img, lsx, lsy, lhx, lhy, C["steel_dk"], thickness=2)
    ellipse(img, lhx, lhy, 2, 2, C["ash_dk"], C["ash"], C["steel_dk"])

    # Legs (rear then front)
    line(img, wx - 2, wy + 1, lfx, lfy - 2, C["charcoal_hi"], thickness=4)
    line(img, wx - 2, wy + 1, lfx, lfy - 2, C["steel_dk"], thickness=2)
    rect(img, lfx - 2, lfy - 2, lfx + 3, lfy, C["leather_dk"])

    line(img, wx + 2, wy + 1, rfx, rfy - 2, C["steel_dk"], thickness=4)
    line(img, wx + 2, wy + 1, rfx, rfy - 2, C["steel"], thickness=2)
    rect(img, rfx - 2, rfy - 2, rfx + 4, rfy, C["leather"])

    # Torso under-gambeson
    shaded_box(img, tx - 5, ty - 5, tx + 5, wy + 2, C["charcoal_hi"], C["steel_dk"], C["steel"])
    # Belt base
    rect(img, wx - 5, wy - 1, wx + 5, wy + 1, C["leather_dk"])

    # Neck & head (heroic dark fantasy proportions)
    rect(img, hx - 2, hy + 4, hx + 1, ty - 4, C["leather"])
    ellipse(img, hx, hy, 4.5, 5.2, C["ash_dk"], C["ash"], C["steel_dk"])
    # Determined glowing amber eyes looking right
    px(img, hx + 2, hy - 1, C["charcoal"])
    px(img, hx + 3, hy - 1, C["ember_hi"])
    # Dark swept hair under helmet
    rect(img, hx - 5, hy - 5, hx + 3, hy - 3, C["charcoal"])
    rect(img, hx - 5, hy - 3, hx - 3, hy + 2, C["charcoal_hi"])

    # Near arm (right arm - weapon arm)
    line(img, rsx, rsy, rhx, rhy, C["steel_dk"], thickness=4)
    line(img, rsx, rsy, rhx, rhy, C["steel_mid"], thickness=2)
    ellipse(img, rhx, rhy, 2, 2, C["ash_dk"], C["ash"], C["steel_dk"])

    return add_pixel_outline(img, C["void"])


def draw_helmet(pose: dict, tier: int, frame: int) -> Image.Image:
    img = Image.new("RGBA", (FRAME_W, FRAME_H), TRANSPARENT)
    hx, hy = pose["head"]
    m = TIER_MATS[tier]

    if tier == 1:
        # Capuche de Cendre (dark pointed hood with ash trim)
        for dy in range(-7, 5):
            w = 5 if dy < 0 else 4
            for dx in range(-w - 2, w):
                if dx > 2 and dy > -3:
                    continue
                col = m["hi"] if dy <= -4 else (m["mid"] if dx < 1 else m["dk"])
                px(img, hx + dx, hy + dy, col)
        px(img, hx - 7, hy - 3, m["dk"])
        px(img, hx - 8, hy - 2, m["dk"])
        # Inner shadow & glowing ember eye
        px(img, hx + 2, hy - 1, C["ember"])
    elif tier == 2:
        # Heaume d'Acier Forgé (gothic sallet helm + nasal guard)
        shaded_box(img, hx - 5, hy - 6, hx + 5, hy + 2, m["dk"], m["mid"], m["hi"], m["spec"])
        rect(img, hx - 6, hy + 1, hx + 3, hy + 3, m["dk"])
        rect(img, hx + 1, hy - 2, hx + 5, hy - 1, C["void"])
        px(img, hx + 3, hy - 2, C["ember_hi"])
        # Central crest ridge
        line(img, hx - 3, hy - 7, hx + 3, hy - 6, m["spec"])
    elif tier == 3:
        # Casque Cornu de Cuivre / Sang (horned gothic knight helm)
        shaded_box(img, hx - 5, hy - 6, hx + 5, hy + 4, m["dk"], m["mid"], m["hi"], m["spec"])
        rect(img, hx + 1, hy - 2, hx + 5, hy - 1, C["void"])
        px(img, hx + 3, hy - 2, C["ember_hi"])
        # Swept twin copper horns
        line(img, hx - 2, hy - 6, hx - 7, hy - 12, m["accent"], thickness=2)
        px(img, hx - 8, hy - 13, C["gold_spec"])
        line(img, hx + 2, hy - 6, hx + 6, hy - 11, m["accent"], thickness=2)
        px(img, hx + 7, hy - 12, C["gold_spec"])
    elif tier == 4:
        # Couronne d'Obsidienne (tall Blasphemous-style spiked obsidian helm + abyssal eye)
        shaded_box(img, hx - 5, hy - 7, hx + 5, hy + 4, m["dk"], m["mid"], m["hi"], m["spec"])
        # Gothic crown spires
        for sx in (-4, -1, 2, 4):
            h_sp = 5 if sx in (-1, 2) else 3
            line(img, hx + sx, hy - 7, hx + sx, hy - 7 - h_sp, m["accent"])
            px(img, hx + sx, hy - 8 - h_sp, m["spec"])
        rect(img, hx + 1, hy - 2, hx + 5, hy, C["void"])
        px(img, hx + 3, hy - 1, C["abyss_glow"])
        px(img, hx + 4, hy - 1, C["ash_hi"])
    else:
        # Tier 5 LEGENDARY: Heaume du Dragon Ancien (sculpted dragon skull-visor, swept gold-obsidian horns, pulsing ember plume!)
        shaded_box(img, hx - 6, hy - 7, hx + 6, hy + 4, C["charcoal_hi"], m["mid"], m["hi"], m["spec"], C["ember"])
        # Snout visor
        shaded_box(img, hx + 3, hy - 3, hx + 7, hy + 2, m["dk"], m["mid"], m["hi"])
        # Glowing dragon eyes
        px(img, hx + 3, hy - 2, C["ember_core"])
        px(img, hx + 4, hy - 2, C["ember"])
        # Swept great dragon horns
        line(img, hx - 3, hy - 6, hx - 10, hy - 13, C["gold_dk"], thickness=2)
        line(img, hx - 4, hy - 7, hx - 10, hy - 13, C["gold_hi"], thickness=1)
        px(img, hx - 11, hy - 14, C["ember_core"])
        line(img, hx + 1, hy - 7, hx - 4, hy - 14, C["gold"], thickness=2)
        px(img, hx - 5, hy - 15, C["gold_spec"])
        # Animated ember flame crest
        flick = (frame % 3) - 1
        line(img, hx - 6, hy - 4, hx - 11, hy - 6 + flick, C["ember"], thickness=2)
        px(img, hx - 12, hy - 7 + flick, C["ember_core"])

    return add_pixel_outline(img, C["void"])


def draw_pauldrons(pose: dict, tier: int, frame: int) -> Image.Image:
    img = Image.new("RGBA", (FRAME_W, FRAME_H), TRANSPARENT)
    lsx, lsy = pose["l_shoulder"]
    rsx, rsy = pose["r_shoulder"]
    m = TIER_MATS[tier]

    for sx, sy, side in ((lsx, lsy, 1), (rsx, rsy, -1)):
        w = 3 + (1 if tier >= 3 else 0)
        shaded_box(img, sx - w, sy - 3, sx + w, sy + 2, m["dk"], m["mid"], m["hi"], m["spec"])
        if tier >= 3:
            # Gothic spike or copper ridge
            line(img, sx + side * 2, sy - 3, sx + side * (4 + tier - 2), sy - 6, m["accent"])
            px(img, sx + side * (4 + tier - 2), sy - 6, m["spec"])
        if tier == 5:
            # Pulsing ember trim along ancient dragon-scale shoulder
            px(img, sx, sy, C["ember_core"] if frame % 2 == 0 else C["ember"])
            line(img, sx - w, sy + 2, sx + w, sy + 2, C["ember"])

    return add_pixel_outline(img, C["void"])


def draw_chestplate(pose: dict, tier: int, frame: int) -> Image.Image:
    img = Image.new("RGBA", (FRAME_W, FRAME_H), TRANSPARENT)
    tx, ty = pose["torso"]
    wx, wy = pose["waist"]
    m = TIER_MATS[tier]

    # Armored breastplate sculpted silhouette
    shaded_box(img, tx - 6, ty - 5, tx + 6, wy + 1, m["dk"], m["mid"], m["hi"], m["spec"])
    # Pectoral metal ridge & collar
    line(img, tx - 5, ty - 2, tx + 5, ty - 2, m["hi"])
    line(img, tx, ty - 5, tx, wy, m["dk"])
    if tier >= 2:
        # Forged central chevron / tabard accent
        rect(img, tx - 2, ty - 4, tx + 2, wy, m["accent"])
        line(img, tx - 2, ty - 4, tx - 2, wy, m["hi"])
    if tier >= 4:
        # Glowing abyssal or draconic core rune
        core_col = C["ember_core"] if (tier == 5 and frame % 2 == 0) else (m["glow"] or C["gold_spec"])
        rect(img, tx - 1, ty - 2, tx + 1, ty, core_col)
        if tier == 5:
            # Golden rib-plates & molten hearth
            for ry in (-3, -1, 1):
                line(img, tx - 5, ty + ry, tx - 2, ty + ry, C["gold_hi"])
                line(img, tx + 2, ty + ry, tx + 5, ty + ry, C["gold_hi"])
            px(img, tx, ty - 1, C["ember_core"])

    return add_pixel_outline(img, C["void"])


def draw_gloves(pose: dict, tier: int, frame: int) -> Image.Image:
    img = Image.new("RGBA", (FRAME_W, FRAME_H), TRANSPARENT)
    m = TIER_MATS[tier]
    for hx, hy in (pose["l_hand"], pose["r_hand"]):
        shaded_box(img, hx - 2, hy - 2, hx + 2, hy + 2, m["dk"], m["mid"], m["hi"], m["spec"])
        if tier == 5:
            px(img, hx, hy, C["ember_core"] if frame % 2 == 0 else C["ember"])
    return add_pixel_outline(img, C["void"])


def draw_belt(pose: dict, tier: int, frame: int) -> Image.Image:
    img = Image.new("RGBA", (FRAME_W, FRAME_H), TRANSPARENT)
    wx, wy = pose["waist"]
    m = TIER_MATS[tier]
    shaded_box(img, wx - 6, wy - 1, wx + 6, wy + 2, m["dk"], m["mid"], m["hi"])
    # Buckle & hanging tasset cloth
    shaded_box(img, wx - 2, wy - 1, wx + 2, wy + 2, C["gold_dk"], C["gold"], C["gold_hi"])
    if tier >= 3:
        # Hanging gothic tasset banner
        rect(img, wx - 2, wy + 2, wx + 2, wy + 7, m["accent"])
        line(img, wx, wy + 2, wx, wy + 7, m["hi"])
    if tier == 5:
        px(img, wx, wy, C["ember_core"])
    return add_pixel_outline(img, C["void"])


def draw_greaves(pose: dict, tier: int, frame: int) -> Image.Image:
    img = Image.new("RGBA", (FRAME_W, FRAME_H), TRANSPARENT)
    wx, wy = pose["waist"]
    lfx, lfy = pose["l_foot"]
    rfx, rfy = pose["r_foot"]
    m = TIER_MATS[tier]

    for sx, fx, fy, is_front in ((wx - 2, lfx, lfy, False), (wx + 2, rfx, rfy, True)):
        mx = int((sx + fx) / 2)
        my = int((wy + 2 + fy - 4) / 2)
        line(img, sx, wy + 2, fx, fy - 4, m["dk"], thickness=4)
        line(img, sx, wy + 2, fx, fy - 4, m["mid"] if is_front else m["dk"], thickness=2)
        # Knee cop plate
        shaded_box(img, mx - 2, my - 2, mx + 2, my + 1, m["dk"], m["mid"], m["hi"], m["spec"])
        if tier == 5:
            px(img, mx, my - 1, C["ember"])
    return add_pixel_outline(img, C["void"])


def draw_boots(pose: dict, tier: int, frame: int) -> Image.Image:
    img = Image.new("RGBA", (FRAME_W, FRAME_H), TRANSPARENT)
    m = TIER_MATS[tier]
    for fx, fy in (pose["l_foot"], pose["r_foot"]):
        shaded_box(img, fx - 3, fy - 4, fx + 4, fy + 1, m["dk"], m["mid"], m["hi"], m["spec"])
        if tier >= 3:
            px(img, fx + 4, fy, m["accent"])
        if tier == 5:
            line(img, fx - 2, fy + 1, fx + 4, fy + 1, C["ember"])
    return add_pixel_outline(img, C["void"])


def draw_rotated_weapon(img, gx, gy, angle_deg, tier, frame, swing_arc):
    """Draw a crisp pixel-art weapon anchored precisely at grip (gx, gy) and rotated along angle_deg."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def put_local(lx, ly, col):
        rx = gx + lx * ca - ly * sa
        ry = gy + lx * sa + ly * ca
        px(img, rx, ry, col)

    m = TIER_MATS[tier]
    # Pommel & leather grip (-5 to +3)
    for lx in range(-5, 3):
        put_local(lx, 0, C["leather"])
        put_local(lx, 1, C["leather_dk"])
    put_local(-6, 0, C["gold"] if tier >= 2 else C["steel_hi"])

    # Crossguard (x = 3..4)
    gw = 4 if tier >= 4 else 3
    for ly in range(-gw, gw + 1):
        put_local(3, ly, m["hi"])
        put_local(4, ly, m["dk"])

    if tier == 1:
        # Épée de Fer Calciné
        for lx in range(5, 22):
            w = 1 if lx < 19 else 0
            for ly in range(-w, w + 1):
                col = C["steel_spec"] if ly == -w else (C["steel_hi"] if ly == 0 else C["steel_dk"])
                put_local(lx, ly, col)
    elif tier == 2:
        # Marteau de Cuivre Ancien (heavy runic forge warhammer)
        for lx in range(5, 17):
            put_local(lx, 0, C["leather_hi"])
            put_local(lx, 1, C["leather_dk"])
        for lx in range(15, 23):
            for ly in range(-5, 6):
                col = m["spec"] if ly == -5 or lx == 15 else (m["hi"] if ly < 0 else (m["mid"] if ly < 4 else m["dk"]))
                put_local(lx, ly, col)
        put_local(19, 0, C["ember_hi"])
    elif tier == 3:
        # Hache Rouge Sang (crescent executioner battleaxe)
        for lx in range(5, 22):
            put_local(lx, 0, C["steel_mid"])
        for lx in range(14, 24):
            span = 6 if 17 <= lx <= 21 else 4
            for ly in range(-span, span + 1):
                if abs(ly) >= 2:
                    col = C["ash"] if abs(ly) == span else (m["hi"] if ly < 0 else m["mid"])
                    put_local(lx, ly, col)
        put_local(19, 0, C["gold_hi"])
    elif tier == 4:
        # Lame d'Obsidienne (jagged gothic greatsword with abyssal core)
        for lx in range(5, 27):
            w = 2 if lx < 22 else (1 if lx < 25 else 0)
            for ly in range(-w, w + 1):
                if ly == 0 and lx < 23:
                    col = C["abyss_glow"] if (lx + frame) % 3 == 0 else C["abyss_hi"]
                elif ly == -w:
                    col = C["ash"]
                else:
                    col = C["charcoal_hi"] if ly > 0 else m["mid"]
                put_local(lx, ly, col)
    else:
        # Tier 5 LEGENDARY: Fendoir des Anciens (colossal molten draconic greatsword!)
        for lx in range(5, 30):
            w = 3 if lx < 23 else (2 if lx < 27 else 1)
            for ly in range(-w, w + 1):
                if abs(ly) <= 1 and lx < 26:
                    # Pulsing molten rune channel
                    col = C["ember_core"] if (lx + frame * 2) % 4 == 0 else C["ember"]
                elif ly == -w:
                    col = C["gold_spec"]
                elif ly == w:
                    col = C["ember_hi"]
                else:
                    col = C["charcoal_hi"] if lx % 2 == 0 else C["gold_dk"]
                put_local(lx, ly, col)
        # Floating ember sparks off legendary blade
        for s_idx in range(3):
            slx = 12 + ((frame * 5 + s_idx * 7) % 16)
            sly = -5 if s_idx % 2 == 0 else 5
            put_local(slx, sly, C["ember_core"] if s_idx == 0 else C["ember"])

    # Fiery swing motion blur trail during attack cleave frames
    if swing_arc:
        trail_col = C["ember_core"] if tier >= 5 else (C["abyss_glow"] if tier == 4 else C["ember"])
        for a_off in (-35, -25, -15):
            arad = math.radians(angle_deg + a_off)
            for dist in range(14, 26 + tier):
                tx = gx + dist * math.cos(arad)
                ty = gy + dist * math.sin(arad)
                px(img, tx, ty, (trail_col[0], trail_col[1], trail_col[2], 175))


def draw_main_weapon(pose: dict, tier: int, frame: int) -> Image.Image:
    img = Image.new("RGBA", (FRAME_W, FRAME_H), TRANSPARENT)
    rhx, rhy = pose["r_hand"]
    draw_rotated_weapon(img, rhx, rhy, pose["weapon_angle"], tier, frame, pose["swing_arc"])
    return add_pixel_outline(img, C["void"])


def draw_offhand(pose: dict, tier: int, frame: int) -> Image.Image:
    img = Image.new("RGBA", (FRAME_W, FRAME_H), TRANSPARENT)
    lhx, lhy = pose["l_hand"]
    m = TIER_MATS[tier]

    if tier in (1, 2, 5):
        # Pavois / Écu Runique / Égide Draconique
        rw = 4 if tier == 1 else (5 if tier == 2 else 6)
        rh = 6 if tier == 1 else (7 if tier == 2 else 8)
        shaded_box(img, lhx - rw + 2, lhy - rh + 1, lhx + rw + 1, lhy + rh - 1, m["dk"], m["mid"], m["hi"], m["spec"])
        # Shield boss & cross/dragon crest
        line(img, lhx + 1, lhy - rh + 2, lhx + 1, lhy + rh - 2, m["accent"])
        line(img, lhx - rw + 3, lhy, lhx + rw, lhy, m["accent"])
        if tier == 5:
            px(img, lhx + 1, lhy, C["ember_core"])
            px(img, lhx + 1, lhy - 1, C["ember"])
            px(img, lhx + 1, lhy + 1, C["ember"])
    elif tier == 3:
        # Dague de Braise
        line(img, lhx - 2, lhy + 2, lhx + 9, lhy - 5, C["ember"], thickness=2)
        line(img, lhx, lhy + 1, lhx + 8, lhy - 4, C["ember_core"], thickness=1)
    else:
        # Grimoire Abyssal (floating open dark tome)
        bob = 1 if frame % 2 == 0 else -1
        shaded_box(img, lhx - 3, lhy - 5 + bob, lhx + 5, lhy + 3 + bob, m["dk"], m["mid"], m["hi"])
        rect(img, lhx - 1, lhy - 3 + bob, lhx + 3, lhy + 1 + bob, C["ash"])
        px(img, lhx + 1, lhy - 1 + bob, C["abyss_glow"])

    return add_pixel_outline(img, C["void"])


def draw_accessory(pose: dict, tier: int, frame: int) -> Image.Image:
    img = Image.new("RGBA", (FRAME_W, FRAME_H), TRANSPARENT)
    tx, ty = pose["torso"]
    hx, hy = pose["head"]
    sway = int(round(pose["cloak_phase"] * 2.5))
    m = TIER_MATS[tier]

    if tier == 1:
        # Cape de Cendre (billowing tattered dark fantasy cloak behind shoulders)
        for dy in range(0, 22):
            x0 = tx - 7 - int(dy * 0.35) + (sway if dy > 8 else 0)
            x1 = tx - 2 - int(dy * 0.1) + (sway // 2 if dy > 10 else 0)
            for x in range(x0, x1 + 1):
                if dy > 18 and (x + dy) % 2 == 0:
                    continue
                col = C["steel_dk"] if x == x1 else (C["charcoal_hi"] if dy < 14 else C["ash_dk"])
                px(img, x, ty - 4 + dy, col)
    elif tier == 2:
        # Éclat de Braise orbital
        ang = frame * math.tau / FRAMES_PER_ROW
        ox = int(tx - 10 + math.cos(ang) * 3)
        oy = int(ty - 10 + math.sin(ang) * 4)
        ellipse(img, ox, oy, 2.5, 3.5, C["ember"], C["ember_core"], C["copper"])
    elif tier == 3:
        # Halo de Runes Anciennes behind head
        for i in range(12):
            ang = i * math.tau / 12 + frame * 0.25
            rx = int(hx - 2 + math.cos(ang) * 10)
            ry = int(hy + math.sin(ang) * 10)
            px(img, rx, ry, C["gold_hi"] if i % 2 == 0 else C["ember"])
    elif tier == 4:
        # Chaînes d'Âmes (orbiting abyssal chains & wisps)
        for i in range(6):
            ang = i * math.tau / 6 + frame * 0.4
            rx = int(tx - 4 + math.cos(ang) * 11)
            ry = int(ty + math.sin(ang) * 13)
            px(img, rx, ry, C["abyss_glow"])
            px(img, rx - 1, ry, C["abyss"])
    else:
        # Tier 5 LEGENDARY: Ailes de Braise Draconique (glowing skeletal ember wings!)
        flap = int(round(math.sin(frame * math.tau / FRAMES_PER_ROW) * 2.5))
        # Left & right jagged dragon wing ribs + molten membrane glow
        wing_pts = [
            (tx - 6, ty - 4, tx - 19, ty - 16 + flap),
            (tx - 6, ty - 2, tx - 21, ty - 7 + flap),
            (tx - 6, ty + 1, tx - 17, ty + 3 + flap),
        ]
        for x0, y0, x1, y1 in wing_pts:
            line(img, x0, y0, x1, y1, C["gold_dk"], thickness=2)
            line(img, x0, y0 - 1, x1, y1 - 1, C["gold_hi"], thickness=1)
            # Ember membrane glow
            line(img, (x0 + x1) // 2, (y0 + y1) // 2 + 2, x1, y1 + 3, C["ember"], thickness=2)
            px(img, x1, y1 + 1, C["ember_core"])

    return add_pixel_outline(img, C["void"])


SLOT_DEFS = {
    "helmet": (
        draw_helmet,
        ["helmet_ash_hood", "helmet_steel_helm", "helmet_copper_horned", "helmet_obsidian_crown", "helmet_ancient_dragon"],
    ),
    "pauldrons": (
        draw_pauldrons,
        ["pauldrons_iron_plates", "pauldrons_copper_mantle", "pauldrons_blood_spikes", "pauldrons_abyssal_guard", "pauldrons_draconic_wings"],
    ),
    "chestplate": (
        draw_chestplate,
        ["chest_forger_tunic", "chest_steel_cuirass", "chest_crimson_plate", "chest_obsidian_mail", "chest_dragonheart_plate"],
    ),
    "gloves": (
        draw_gloves,
        ["gloves_leather_wraps", "gloves_iron_gauntlets", "gloves_copper_claws", "gloves_abyssal_grasp", "gloves_ember_sovereign"],
    ),
    "belt": (
        draw_belt,
        ["belt_forger_strap", "belt_steel_chain", "belt_copper_rune", "belt_blood_sigil", "belt_ancient_scale"],
    ),
    "greaves": (
        draw_greaves,
        ["greaves_ash_cloth", "greaves_steel_plates", "greaves_copper_guard", "greaves_obsidian_stride", "greaves_dragon_bone"],
    ),
    "boots": (
        draw_boots,
        ["boots_soot", "boots_iron_sabatons", "boots_ember_tread", "boots_abyssal_greaves", "boots_ash_king"],
    ),
    "main_weapon": (
        draw_main_weapon,
        ["weapon_iron_blade", "weapon_copper_hammer", "weapon_blood_axe", "weapon_obsidian_blade", "weapon_dragon_cleaver"],
    ),
    "offhand": (
        draw_offhand,
        ["offhand_iron_buckler", "offhand_copper_shield", "offhand_ember_dagger", "offhand_abyssal_tome", "offhand_draconic_aegis"],
    ),
    "accessory": (
        draw_accessory,
        ["acc_ash_cloak", "acc_ember_pendant", "acc_rune_halo", "acc_soul_chains", "acc_draconic_wings"],
    ),
}


def extract_icon_from_frame(frame_img: Image.Image) -> Image.Image:
    """Crop the tight non-transparent bounding box of an item sprite and center it cleanly into a 32x32 pixel-art icon."""
    bbox = frame_img.getbbox()
    icon = Image.new("RGBA", (32, 32), TRANSPARENT)
    if not bbox:
        return icon
    crop = frame_img.crop(bbox)
    cw, ch = crop.size
    max_dim = max(cw, ch)
    scale = 26.0 / max_dim if max_dim > 26 else (2.0 if max_dim <= 12 else 1.0)
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    resized = crop.resize((nw, nh), Image.Resampling.NEAREST)
    icon.paste(resized, ((32 - nw) // 2, (32 - nh) // 2), resized)
    return icon


def main():
    anchors = {"frame_width": FRAME_W, "frame_height": FRAME_H, "frames_per_row": FRAMES_PER_ROW, "animations": {}}

    # 1. Build hero_base.png + anchors JSON
    base_sheet = Image.new("RGBA", (FRAME_W * FRAMES_PER_ROW, FRAME_H * len(ANIMS)), TRANSPARENT)
    poses_grid = {}
    for row_idx, anim in enumerate(ANIMS):
        anchors["animations"][anim] = {"row": row_idx, "frames": []}
        for f in range(FRAMES_PER_ROW):
            pose = compute_pose(anim, f)
            poses_grid[(anim, f)] = pose
            anchors["animations"][anim]["frames"].append(pose)
            frame_img = draw_hero_base_frame(pose)
            base_sheet.paste(frame_img, (f * FRAME_W, row_idx * FRAME_H))

    base_sheet.save(os.path.join(HERO_DIR, "hero_base.png"))
    with open(os.path.join(DATA_ROOT, "hero_anchors.json"), "w", encoding="utf-8") as fp:
        json.dump(anchors, fp, indent=2)

    # 2. Build all 50 modular equipment spritesheets + 50 32x32 inventory icons
    generated_count = 0
    for slot, (draw_fn, sprite_ids) in SLOT_DEFS.items():
        slot_dir = os.path.join(EQUIP_DIR, slot)
        os.makedirs(slot_dir, exist_ok=True)
        for tier_idx, sprite_id in enumerate(sprite_ids):
            tier = tier_idx + 1
            sheet = Image.new("RGBA", (FRAME_W * FRAMES_PER_ROW, FRAME_H * len(ANIMS)), TRANSPARENT)
            idle_frame0 = None
            for row_idx, anim in enumerate(ANIMS):
                for f in range(FRAMES_PER_ROW):
                    f_img = draw_fn(poses_grid[(anim, f)], tier, f)
                    if anim == "idle" and f == 0:
                        idle_frame0 = f_img
                    sheet.paste(f_img, (f * FRAME_W, row_idx * FRAME_H))
            sheet.save(os.path.join(slot_dir, f"{sprite_id}.png"))
            icon = extract_icon_from_frame(idle_frame0)
            icon.save(os.path.join(ICON_DIR, f"{sprite_id}.png"))
            generated_count += 1

    # 3. Also export a composite preview sheet of Legendary-geared Hero so we can visually inspect alignment!
    preview = Image.new("RGBA", (FRAME_W * 6, FRAME_H * 2), C["charcoal"])
    layer_order = [
        ("accessory", "acc_draconic_wings"),
        ("base", None),
        ("greaves", "greaves_dragon_bone"),
        ("boots", "boots_ash_king"),
        ("chestplate", "chest_dragonheart_plate"),
        ("belt", "belt_ancient_scale"),
        ("pauldrons", "pauldrons_draconic_wings"),
        ("gloves", "gloves_ember_sovereign"),
        ("helmet", "helmet_ancient_dragon"),
        ("offhand", "offhand_draconic_aegis"),
        ("main_weapon", "weapon_dragon_cleaver"),
    ]
    loaded_layers = []
    for slot, sid in layer_order:
        if slot == "base":
            loaded_layers.append(base_sheet)
        else:
            loaded_layers.append(Image.open(os.path.join(EQUIP_DIR, slot, f"{sid}.png")))

    # Composite idle (row 0) and attack (row 2)
    for out_row, src_row in ((0, 0), (1, 2)):
        for f in range(6):
            tile = Image.new("RGBA", (FRAME_W, FRAME_H), C["charcoal"])
            box = (f * FRAME_W, src_row * FRAME_H, (f + 1) * FRAME_W, (src_row + 1) * FRAME_H)
            for lyr in loaded_layers:
                tile.alpha_composite(lyr.crop(box))
            preview.paste(tile, (f * FRAME_W, out_row * FRAME_H))

    preview.resize((preview.width * 3, preview.height * 3), Image.Resampling.NEAREST).save(
        "/home/antigravity/forgebound/tools/art_pipeline/preview_legendary_hero.png"
    )
    print(f"Generated hero_base.png + hero_anchors.json + {generated_count} modular equipment spritesheets & icons!")


if __name__ == "__main__":
    main()
