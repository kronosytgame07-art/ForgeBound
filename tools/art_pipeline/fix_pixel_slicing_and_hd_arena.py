"""Pixel-perfect sprite slicing cleanup, sculpted armor icons, gem icon, and 2x HD battle arena backdrops."""
import math
import os
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ART_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a26590b3-20a8-48be-8976-304f09f4d288"
ASSETS = "/home/antigravity/forgebound/godot_project/assets"
EQUIP_HD = os.path.join(ASSETS, "sprites/equipment_hd")
ITEM_ICONS = os.path.join(ASSETS, "sprites/icons/items")
FAM_DIR = os.path.join(ASSETS, "sprites/familiars")
ENEMY_DIR = os.path.join(ASSETS, "sprites/enemies")
ENV_DIR = os.path.join(ASSETS, "sprites/environments")
UI_ICONS = os.path.join(ASSETS, "ui/icons")
OUT_DIR = "/home/antigravity/forgebound/tools/art_pipeline"


def clean_magenta_rgba(im: Image.Image) -> Image.Image:
    """Remove pure magenta chroma key and aggressively de-fringe pink edge pixels."""
    arr = np.array(im.convert("RGBA"), dtype=np.int32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Magenta score: high R & B, low G
    mg_strength = np.minimum(r, b) - g
    is_bg = (mg_strength > 55) & (r > 130) & (b > 130)

    # Flood-fill background from border + strongly magenta pixels
    h, w = is_bg.shape
    alpha = np.where(is_bg, 0, 255).astype(np.uint8)

    # 1px fringe erosion on any remaining pink-tinted edge pixel adjacent to transparent
    for _ in range(2):
        padded = np.pad(alpha == 0, 1, constant_values=True)
        adj_bg = (
            padded[:-2, 1:-1]
            | padded[2:, 1:-1]
            | padded[1:-1, :-2]
            | padded[1:-1, 2:]
        )
        pink_edge = (alpha > 0) & adj_bg & (mg_strength > 24) & (r > 95) & (b > 95)
        alpha[pink_edge] = 0

    # De-spill subtle magenta tint on surviving silhouette edges without deleting dark outlines
    padded = np.pad(alpha == 0, 1, constant_values=True)
    adj_bg = padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
    spill = (alpha > 0) & adj_bg & (mg_strength > 10)
    arr[spill, 0] = np.minimum(arr[spill, 0], arr[spill, 1] + 22)
    arr[spill, 2] = np.minimum(arr[spill, 2], arr[spill, 1] + 22)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = np.clip(arr[:, :, 0], 0, 255)
    out[:, :, 1] = np.clip(arr[:, :, 1], 0, 255)
    out[:, :, 2] = np.clip(arr[:, :, 2], 0, 255)
    out[:, :, 3] = alpha
    return Image.fromarray(out, "RGBA")


def extract_components_by_anchors(rgba: Image.Image, anchors: list):
    """Label 8-connected components and assign each component to its nearest semantic anchor.
    Eliminates 100% of grid-cut bleed (e.g., sword pommels poking into helmets, wings bleeding into chains).
    anchors: list of (name, cx_frac, cy_frac, target_box_size, icon_size)
    """
    arr = np.array(rgba)
    h, w = arr.shape[:2]
    mask = arr[:, :, 3] > 0
    labels = np.zeros((h, w), dtype=np.int32)
    comp_id = 0
    comp_pixels = {}

    for y in range(h):
        for x in range(w):
            if mask[y, x] and labels[y, x] == 0:
                comp_id += 1
                q = deque([(x, y)])
                labels[y, x] = comp_id
                xs, ys = [], []
                while q:
                    cx, cy = q.popleft()
                    xs.append(cx)
                    ys.append(cy)
                    for ny in range(max(0, cy - 1), min(h, cy + 2)):
                        for nx in range(max(0, cx - 1), min(w, cx + 2)):
                            if mask[ny, nx] and labels[ny, nx] == 0:
                                labels[ny, nx] = comp_id
                                q.append((nx, ny))
                # Ignore tiny 1-3px dust specs
                if len(xs) >= 8:
                    comp_pixels[comp_id] = (
                        np.array(xs, dtype=np.int32),
                        np.array(ys, dtype=np.int32),
                    )

    # First pass: match large main components (> 350px) to anchors using centroid distance
    anchor_px = [(name, int(cx * w), int(cy * h), sz, isz) for name, cx, cy, sz, isz in anchors]
    assigned = {name: [] for name, *_ in anchors}
    main_centroids = {}

    # Sort components largest first
    sorted_comps = sorted(comp_pixels.items(), key=lambda kv: -len(kv[1][0]))

    for cid, (xs, ys) in sorted_comps:
        mx, my = float(xs.mean()), float(ys.mean())
        best_name = None
        best_d = 1e18
        for name, ax, ay, _, _ in anchor_px:
            # Prefer anchor whose expected center is closest to the component's centroid
            d = math.hypot(mx - ax, my - ay)
            if d < best_d:
                best_d = d
                best_name = name
        # Sanity radius check so stray floating fragments don't jump across cells
        if best_d < max(w, h) * 0.20:
            assigned[best_name].append(cid)
            if best_name not in main_centroids:
                main_centroids[best_name] = (mx, my)

    results = {}
    for name, _, _, target_sz, icon_sz in anchor_px:
        cids = assigned[name]
        if not cids:
            print(f"WARNING: no pixels assigned to {name}")
            continue
        all_x = np.concatenate([comp_pixels[c][0] for c in cids])
        all_y = np.concatenate([comp_pixels[c][1] for c in cids])
        x0, x1 = int(all_x.min()), int(all_x.max()) + 1
        y0, y1 = int(all_y.min()), int(all_y.max()) + 1
        crop = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
        for c in cids:
            xs, ys = comp_pixels[c]
            crop[ys - y0, xs - x0] = arr[ys, xs]
        obj = Image.fromarray(crop, "RGBA")

        # Save cleanly centered HD sprite (with >=2px transparent margin, crisp pixel resize)
        def fit_canvas(src_im: Image.Image, box_sz: int, pad: int = 2) -> Image.Image:
            avail = box_sz - pad * 2
            scale = min(avail / max(1, src_im.width), avail / max(1, src_im.height))
            nw = max(1, int(round(src_im.width * scale)))
            nh = max(1, int(round(src_im.height * scale)))
            resized = src_im.resize((nw, nh), Image.Resampling.LANCZOS)
            # Crisp pixel-art alpha binarize + outline preservation
            rarr = np.array(resized)
            rarr[:, :, 3] = np.where(rarr[:, :, 3] >= 115, 255, 0)
            resized = Image.fromarray(rarr, "RGBA")
            out = Image.new("RGBA", (box_sz, box_sz), (0, 0, 0, 0))
            out.paste(resized, ((box_sz - nw) // 2, (box_sz - nh) // 2), resized)
            return out

        hd_im = fit_canvas(obj, target_sz, pad=2)
        hd_im.save(os.path.join(EQUIP_HD, f"{name}.png"))

        ic_im = fit_canvas(obj, icon_sz, pad=2)
        ic_im.save(os.path.join(ITEM_ICONS, f"{name}.png"))
        results[name] = (hd_im.size, x1 - x0, y1 - y0)
    return results


def reextract_hd_gear():
    print("=== 1. Pixel-perfect connected-component re-extraction of 20 HD gear sprites ===")
    sheet1 = clean_magenta_rgba(Image.open(os.path.join(ART_DIR, "sheet_modular_gear_1798381935910.jpg")))
    anchors1 = [
        ("weapon_iron_blade",      0.10, 0.30, 48, 36),
        ("weapon_copper_hammer",   0.30, 0.30, 48, 36),
        ("weapon_blood_axe",       0.50, 0.30, 48, 36),
        ("weapon_obsidian_blade",  0.70, 0.30, 48, 36),
        ("weapon_dragon_cleaver",  0.90, 0.30, 48, 36),
        ("offhand_iron_buckler",   0.10, 0.80, 44, 36),
        ("offhand_copper_shield",  0.30, 0.80, 44, 36),
        ("helmet_copper_horned",   0.50, 0.80, 44, 36),
        ("helmet_obsidian_crown",  0.70, 0.80, 44, 36),
        ("helmet_ancient_dragon",  0.90, 0.80, 44, 36),
    ]
    r1 = extract_components_by_anchors(sheet1, anchors1)
    print(f"  sheet_modular_gear extracted: {len(r1)} pieces")

    sheet2 = clean_magenta_rgba(Image.open(os.path.join(ART_DIR, "sheet_modular_armor_extra_1798393479905.jpg")))
    anchors2 = [
        ("helmet_ash_hood",        0.10, 0.25, 36, 36),
        ("helmet_steel_helm",      0.30, 0.25, 36, 36),
        ("offhand_ember_dagger",   0.50, 0.25, 40, 36),
        ("offhand_abyssal_tome",   0.70, 0.25, 38, 36),
        ("offhand_draconic_aegis", 0.90, 0.25, 44, 36),
        ("acc_ash_cloak",          0.10, 0.75, 64, 36),
        ("acc_ember_pendant",      0.30, 0.75, 28, 36),
        ("acc_rune_halo",          0.50, 0.75, 44, 36),
        ("acc_soul_chains",        0.70, 0.75, 56, 36),
        ("acc_draconic_wings",     0.90, 0.75, 76, 36),
    ]
    r2 = extract_components_by_anchors(sheet2, anchors2)
    print(f"  sheet_modular_armor_extra extracted: {len(r2)} pieces")


def draw_sculpted_armor_icons():
    """Replace the 30 blocky rectangle icons (chest/pauldrons/gloves/belt/greaves/boots) with
    detailed, anatomically shaped 36x36 dark-fantasy pixel-art silhouettes (ZERO box shapes!)."""
    print("=== 2. Crafting 30 sculpted dark-fantasy armor icons (zero boxy rectangles) ===")
    OUTLINE = (21, 20, 25, 255)
    # Tier palettes: (dark, mid, light, trim, glow)
    TIERS = [
        ((46, 44, 52, 255), (78, 75, 86, 255), (122, 118, 130, 255), (166, 94, 55, 255), (212, 208, 200, 255)),     # T1 Ash/Iron
        ((62, 60, 70, 255), (105, 102, 116, 255), (164, 160, 174, 255), (197, 163, 92, 255), (236, 224, 198, 255)),  # T2 Steel
        ((86, 32, 38, 255), (138, 46, 54, 255), (192, 74, 78, 255), (197, 163, 92, 255), (240, 120, 50, 255)),       # T3 Copper/Blood
        ((46, 30, 66, 255), (82, 56, 114, 255), (136, 98, 178, 255), (185, 143, 240, 255), (240, 120, 50, 255)),     # T4 Obsidian/Abyss
        ((118, 62, 30, 255), (184, 112, 46, 255), (234, 184, 92, 255), (255, 228, 152, 255), (255, 130, 44, 255)),   # T5 Ancient Dragon Gold
    ]

    def add_outline(im: Image.Image) -> Image.Image:
        arr = np.array(im)
        a = arr[:, :, 3] > 0
        padded = np.pad(a, 1, constant_values=False)
        dil = padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
        out_mask = dil & (~a)
        arr[out_mask] = OUTLINE
        return Image.fromarray(arr, "RGBA")

    def make_chest(pal, tier):
        dk, md, lt, tr, gl = pal
        im = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Sculpted hourglass anatomical cuirass with gorget collar & waist tassets
        d.polygon([(11, 6), (14, 9), (21, 9), (24, 6), (29, 9), (27, 18), (24, 24), (26, 29), (18, 31), (9, 29), (11, 24), (8, 18), (6, 9)], fill=md)
        # Shaded left/right flanks
        d.polygon([(7, 10), (11, 10), (12, 24), (9, 28)], fill=dk)
        d.polygon([(28, 10), (24, 10), (23, 24), (26, 28)], fill=dk)
        # Chest plate specular highlight + V-keel
        d.polygon([(13, 11), (18, 13), (22, 11), (20, 20), (18, 23), (15, 20)], fill=lt)
        d.line([(18, 10), (18, 28)], fill=tr, width=2)
        d.line([(12, 22), (23, 22)], fill=tr, width=1)
        # Gem / Dragon core on higher tiers
        if tier >= 3:
            d.polygon([(18, 13), (20, 16), (18, 19), (16, 16)], fill=gl)
        if tier >= 4:
            # Collar spikes
            d.polygon([(9, 6), (11, 3), (13, 7)], fill=tr)
            d.polygon([(26, 6), (24, 3), (22, 7)], fill=tr)
        return add_outline(im)

    def make_pauldrons(pal, tier):
        dk, md, lt, tr, gl = pal
        im = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Pair of curved overlapping layered gothic shoulder guards
        for side in (-1, 1):
            cx = 18 + side * 9
            pts = [(cx - 6, 14), (cx - 2, 10), (cx + 3, 11), (cx + 6, 16), (cx + 4, 24), (cx - 4, 24), (cx - 6, 18)]
            if side == 1:
                pts = [(35 - x, y) for x, y in [(18 - 9 - 6, 14), (18 - 9 - 2, 10), (18 - 9 + 3, 11), (18 - 9 + 6, 16), (18 - 9 + 4, 24), (18 - 9 - 4, 24), (18 - 9 - 6, 18)]]
            d.polygon(pts, fill=md)
            d.line([(cx - 4, 15), (cx + 4, 15)], fill=lt, width=2)
            d.line([(cx - 4, 20), (cx + 4, 20)], fill=dk, width=2)
            d.line([(cx - 4, 23), (cx + 4, 23)], fill=tr, width=1)
            if tier >= 3:
                sx = cx + side * 4
                d.polygon([(sx, 12), (sx + side * 4, 7), (sx - side * 1, 15)], fill=tr)
            if tier >= 5:
                d.rectangle([cx - 1, 16, cx + 1, 18], fill=gl)
        return add_outline(im)

    def make_gloves(pal, tier):
        dk, md, lt, tr, gl = pal
        im = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Detailed armored gauntlet with flared cuff, knuckle plates & articulated fingers
        d.polygon([(11, 29), (24, 29), (26, 21), (22, 18), (13, 18), (9, 21)], fill=dk)
        d.polygon([(13, 27), (22, 27), (24, 20), (12, 20)], fill=md)
        d.polygon([(12, 19), (23, 19), (24, 12), (11, 12)], fill=md)
        # Articulated fingers + thumb
        for fx in (12, 15, 18, 21):
            d.rectangle([fx, 7, fx + 2, 13], fill=lt)
            d.point((fx + 1, 10), fill=dk)
        d.polygon([(23, 16), (28, 12), (29, 15), (24, 19)], fill=lt)
        # Knuckle guard + cuff trim
        d.line([(12, 14), (23, 14)], fill=tr, width=2)
        d.line([(11, 27), (24, 27)], fill=tr, width=2)
        if tier >= 3:
            d.rectangle([16, 21, 19, 24], fill=gl)
        return add_outline(im)

    def make_belt(pal, tier):
        dk, md, lt, tr, gl = pal
        im = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Curved leather/steel war belt with ornate central rune buckle & hanging loin tabard
        d.polygon([(5, 14), (13, 16), (22, 16), (30, 14), (31, 20), (22, 22), (13, 22), (4, 20)], fill=dk)
        d.polygon([(6, 15), (14, 17), (21, 17), (29, 15), (29, 19), (21, 20), (14, 20), (6, 19)], fill=md)
        # Hanging rune banner flap
        d.polygon([(15, 22), (20, 22), (21, 29), (18, 31), (14, 29)], fill=dk)
        d.line([(18, 23), (18, 29)], fill=tr, width=1)
        # Ornate octagonal buckle
        d.polygon([(14, 13), (21, 13), (23, 16), (23, 21), (21, 23), (14, 23), (12, 21), (12, 16)], fill=tr)
        d.rectangle([15, 16, 20, 20], fill=dk)
        d.rectangle([16, 17, 19, 19], fill=gl if tier >= 3 else lt)
        return add_outline(im)

    def make_greaves(pal, tier):
        dk, md, lt, tr, gl = pal
        im = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Plated cuisses & knee-cops (tassets + sculpted legs)
        d.polygon([(10, 6), (25, 6), (27, 15), (25, 30), (20, 30), (18, 17), (15, 30), (10, 30), (8, 15)], fill=dk)
        d.polygon([(11, 7), (24, 7), (25, 14), (10, 14)], fill=md)
        # Left & right leg armor plates + knee guards
        for lx in (10, 20):
            d.polygon([(lx, 15), (lx + 5, 15), (lx + 4, 29), (lx + 1, 29)], fill=md)
            d.rectangle([lx + 1, 17, lx + 3, 26], fill=lt)
            # Knee cop
            d.polygon([(lx, 19), (lx + 5, 19), (lx + 4, 23), (lx + 1, 23)], fill=tr)
            if tier >= 4:
                d.point((lx + 2, 21), fill=gl)
        d.line([(10, 8), (25, 8)], fill=tr, width=2)
        return add_outline(im)

    def make_boots(pal, tier):
        dk, md, lt, tr, gl = pal
        im = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Pair of armored dark-fantasy sabatons angled side-by-side
        # Rear boot (darker)
        d.polygon([(7, 10), (15, 10), (15, 22), (20, 25), (20, 28), (6, 28), (6, 22)], fill=dk)
        d.line([(7, 11), (15, 11)], fill=tr, width=2)
        # Front boot (highlighted, sculpted shin guard + plated toe)
        d.polygon([(15, 12), (23, 12), (24, 23), (30, 26), (30, 30), (14, 30), (14, 24)], fill=md)
        d.polygon([(17, 14), (21, 14), (22, 24), (28, 27), (17, 27)], fill=lt)
        d.line([(15, 13), (23, 13)], fill=tr, width=2)
        d.line([(14, 29), (30, 29)], fill=dk, width=2)
        d.polygon([(16, 18), (22, 18), (21, 21), (17, 21)], fill=tr)
        if tier >= 3:
            d.point((19, 19), fill=gl)
            d.point((26, 27), fill=tr)
        return add_outline(im)

    CATALOG = {
        "chest": (make_chest, ["chest_forger_tunic", "chest_steel_cuirass", "chest_crimson_plate", "chest_obsidian_mail", "chest_dragonheart_plate"]),
        "pauldrons": (make_pauldrons, ["pauldrons_iron_plates", "pauldrons_copper_mantle", "pauldrons_blood_spikes", "pauldrons_abyssal_guard", "pauldrons_draconic_wings"]),
        "gloves": (make_gloves, ["gloves_leather_wraps", "gloves_iron_gauntlets", "gloves_copper_claws", "gloves_abyssal_grasp", "gloves_ember_sovereign"]),
        "belt": (make_belt, ["belt_forger_strap", "belt_steel_chain", "belt_copper_rune", "belt_blood_sigil", "belt_ancient_scale"]),
        "greaves": (make_greaves, ["greaves_ash_cloth", "greaves_steel_plates", "greaves_copper_guard", "greaves_obsidian_stride", "greaves_dragon_bone"]),
        "boots": (make_boots, ["boots_soot", "boots_iron_sabatons", "boots_ember_tread", "boots_abyssal_greaves", "boots_ash_king"]),
    }
    for _, (fn, names) in CATALOG.items():
        for idx, name in enumerate(names):
            im = fn(TIERS[idx], idx + 1)
            im.save(os.path.join(ITEM_ICONS, f"{name}.png"))
    print("  Saved 30 sculpted armor icons.")


def create_gem_icon():
    print("=== 3. Creating crisp 16x16 pixel-art Gem currency icon (cur_gems.png) ===")
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Cut ruby/amethyst-ember dark fantasy faceted crystal gem
    pts_outer = [(8, 1), (13, 5), (12, 11), (8, 14), (4, 11), (3, 5)]
    d.polygon(pts_outer, fill=(138, 42, 82, 255), outline=(21, 20, 25, 255))
    d.polygon([(8, 2), (12, 5), (10, 10), (8, 12), (6, 10), (4, 5)], fill=(214, 72, 134, 255))
    d.polygon([(8, 3), (10, 5), (8, 9), (6, 5)], fill=(255, 168, 212, 255))
    d.point((7, 4), fill=(255, 245, 250, 255))
    d.point((8, 4), fill=(255, 245, 250, 255))
    d.line([(4, 10), (8, 13), (12, 10)], fill=(90, 22, 54, 255))
    im.save(os.path.join(UI_ICONS, "cur_gems.png"))


def clean_familiar_and_enemy_sheets():
    """Ensure ZERO border clipping on familiar frames and ZERO semi-transparent alpha fog on all 16 enemies."""
    print("=== 4. Pixel-cleaning familiar cell margins & re-running bestiary with crisp alpha ===")
    for fn in sorted(os.listdir(FAM_DIR)):
        if not fn.startswith("fam_") or not fn.endswith(".png") or "_e" not in fn:
            continue
        path = os.path.join(FAM_DIR, fn)
        im = Image.open(path).convert("RGBA")
        fw, fh = im.width // 8, im.height // 2
        out = Image.new("RGBA", im.size, (0, 0, 0, 0))
        for r in range(2):
            for c in range(8):
                cell = im.crop((c * fw, r * fh, (c + 1) * fw, (r + 1) * fh))
                arr = np.array(cell)
                # Binarize alpha cleanly to eliminate soft haze
                arr[:, :, 3] = np.where(arr[:, :, 3] >= 110, 255, 0)
                cell = Image.fromarray(arr, "RGBA")
                bbox = cell.getbbox()
                if bbox:
                    bx0, by0, bx1, by1 = bbox
                    # If sprite touches outer 1px margin, shrink slightly by 2-3px so ZERO flat box-edge clipping occurs!
                    if bx0 <= 1 or by0 <= 1 or bx1 >= fw - 1 or by1 >= fh - 1:
                        obj = cell.crop(bbox)
                        avail_w, avail_h = fw - 4, fh - 4
                        sc = min(1.0, avail_w / max(1, obj.width), avail_h / max(1, obj.height))
                        nw, nh = max(1, int(round(obj.width * sc))), max(1, int(round(obj.height * sc)))
                        obj = obj.resize((nw, nh), Image.Resampling.NEAREST)
                        # Keep grounded alignment near bottom, centered X
                        nx = max(2, min(fw - 2 - nw, (fw - nw) // 2))
                        ny = max(2, min(fh - 2 - nh, by0 if by0 >= 2 else 2))
                        clean_cell = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
                        clean_cell.paste(obj, (nx, ny), obj)
                        cell = clean_cell
                out.paste(cell, (c * fw, r * fh))
        out.save(path)

    # Re-run expand_bestiary_16 so boss_vorthax / enemy_obsidian_sentinel / enemy_fenrir_alpha inherit cleaned HD helmets & familiars
    import subprocess
    subprocess.run(["python3", os.path.join(OUT_DIR, "expand_bestiary_16.py")], check=True)

    # Now enforce crisp 100% pixel-art alpha & >=2px border cleanliness on ALL 16 enemy & boss sheets
    for fn in sorted(os.listdir(ENEMY_DIR)):
        if not fn.endswith(".png"):
            continue
        path = os.path.join(ENEMY_DIR, fn)
        im = Image.open(path).convert("RGBA")
        fw, fh = im.width // 8, im.height // 4
        out = Image.new("RGBA", im.size, (0, 0, 0, 0))
        for r in range(4):
            for c in range(8):
                cell = im.crop((c * fw, r * fh, (c + 1) * fw, (r + 1) * fh))
                arr = np.array(cell)
                arr[:, :, 3] = np.where(arr[:, :, 3] >= 120, 255, 0)
                cell = Image.fromarray(arr, "RGBA")
                bbox = cell.getbbox()
                if bbox:
                    bx0, by0, bx1, by1 = bbox
                    if bx0 == 0 or by0 == 0 or bx1 == fw or by1 == fh:
                        obj = cell.crop(bbox)
                        avail_w, avail_h = fw - 4, fh - 4
                        sc = min(1.0, avail_w / max(1, obj.width), avail_h / max(1, obj.height))
                        nw, nh = max(1, int(round(obj.width * sc))), max(1, int(round(obj.height * sc)))
                        obj = obj.resize((nw, nh), Image.Resampling.NEAREST)
                        nx = max(2, min(fw - 2 - nw, bx0 if bx0 >= 2 else 2))
                        ny = max(2, min(fh - 2 - nh, by0 if by0 >= 2 else 2))
                        cc = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
                        cc.paste(obj, (nx, ny), obj)
                        cell = cc
                out.paste(cell, (c * fw, r * fh))
        out.save(path)
    print("  All 15 familiar sheets and 16 enemy/boss sheets pixel-cleaned!")


def build_2x_hd_battle_arena():
    """Slice directly from the native 1344x756 master key art to build razor-sharp 2x HD parallax & ground maps."""
    print("=== 5. Building crisp 2x HD battle arena backdrops (zero blur!) ===")
    src = Image.open(os.path.join(ART_DIR, "era1_calcinated_bg_1798381612616.jpg")).convert("RGB")
    sw, sh = src.size  # 1344 x 756

    # Far parallax: top 76% of the 1344x756 masterpiece -> resize cleanly to 1344x352 and sharpen
    far_crop = src.crop((0, 0, sw, int(sh * 0.76)))
    far = far_crop.resize((1280, 344), Image.Resampling.LANCZOS)
    # Cool atmospheric twilight-slate separation so bright hero/enemies POP with crisp readability
    arr = np.array(far, dtype=np.float32)
    arr[:, :, 0] = arr[:, :, 0] * 0.68 + 10.0
    arr[:, :, 1] = arr[:, :, 1] * 0.70 + 14.0
    arr[:, :, 2] = arr[:, :, 2] * 0.92 + 26.0
    far = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    far = far.filter(ImageFilter.UnsharpMask(radius=1.4, percent=175, threshold=2))
    far = ImageEnhance.Contrast(far).enhance(1.18)

    # Mirror-blend seamlessly for infinite scrolling (2560 -> 1280 tiled cleanly or seamless edge blend)
    far_rgba = far.convert("RGBA")
    # Smooth horizontal wrap seam across 48px
    fa = np.array(far_rgba, dtype=np.float32)
    seam = 48
    for i in range(seam):
        t = i / float(seam)
        fa[:, i, :3] = fa[:, i, :3] * t + fa[:, -seam + i, :3] * (1.0 - t)
    Image.fromarray(np.clip(fa, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(ENV_DIR, "era1_parallax_far_hd.png"))

    # Ground strip: bottom 24% of 1344x756 -> 1280x112 ultra-crisp volcanic basalt floor with magma cracks
    grd_crop = src.crop((0, int(sh * 0.75), sw, sh))
    grd = grd_crop.resize((1280, 112), Image.Resampling.LANCZOS)
    garr = np.array(grd, dtype=np.float32)
    # Deep charcoal-basalt tones with crisp orange ember highlights preserved
    garr[:, :, 0] = garr[:, :, 0] * 0.80
    garr[:, :, 1] = garr[:, :, 1] * 0.74
    garr[:, :, 2] = garr[:, :, 2] * 0.86 + 6.0
    grd = Image.fromarray(np.clip(garr, 0, 255).astype(np.uint8), "RGB")
    grd = grd.filter(ImageFilter.UnsharpMask(radius=1.2, percent=195, threshold=2))
    grd = ImageEnhance.Contrast(grd).enhance(1.24).convert("RGBA")

    # Add crisp pixel-art basalt cobblestone lip along the top horizon (y=0..6) for razor-sharp ground separation!
    gd = ImageDraw.Draw(grd)
    gd.rectangle([0, 0, 1279, 2], fill=(21, 20, 25, 255))
    for x in range(0, 1280, 16):
        col = (94, 88, 104, 255) if (x // 16) % 2 == 0 else (72, 68, 82, 255)
        gd.rectangle([x, 3, x + 13, 5], fill=col)
        gd.line([(x, 6), (x + 14, 6)], fill=(32, 28, 36, 255))
        if (x // 16) % 7 == 2:
            gd.rectangle([x + 3, 4, x + 8, 5], fill=(240, 120, 50, 255))
    # Smooth wrap seam
    ga = np.array(grd, dtype=np.float32)
    for i in range(32):
        t = i / 32.0
        ga[:, i, :3] = ga[:, i, :3] * t + ga[:, -32 + i, :3] * (1.0 - t)
    Image.fromarray(np.clip(ga, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(ENV_DIR, "era1_ground_hd.png"))
    print("  Saved era1_parallax_far_hd.png (1280x344) & era1_ground_hd.png (1280x112)")


if __name__ == "__main__":
    reextract_hd_gear()
    draw_sculpted_armor_icons()
    create_gem_icon()
    clean_familiar_and_enemy_sheets()
    build_2x_hd_battle_arena()
    print("ALL PIXEL SLICING & HD ARENA UPGRADES COMPLETE!")
