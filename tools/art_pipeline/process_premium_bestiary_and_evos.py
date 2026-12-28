"""Pixel-perfect chroma-key slicing & articulated 8-frame animations for:
- 10 TRUE Evo II & Evo III Familiars (including 4-winged gothic Ravens, Armored Fenrir, Draconic Colossus, Ash Phoenix)
- 8 TRUE Original Dark Fantasy Monsters
- 3 TRUE Epic Dark Fantasy Bosses (Pyroclast, Lord Malakor, Vorthax)
Zero recolors, zero weird slime/halos, zero box edges!
"""
import math
import os
from collections import deque
import numpy as np
from PIL import Image, ImageDraw

ART_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a26590b3-20a8-48be-8976-304f09f4d288"
SPRITES = "/home/antigravity/forgebound/godot_project/assets/sprites"
FAM_DIR = os.path.join(SPRITES, "familiars")
ENEMY_DIR = os.path.join(SPRITES, "enemies")
OUT_DIR = "/home/antigravity/forgebound/tools/art_pipeline"

FRAMES = 8


def clean_magenta_chroma(im: Image.Image) -> Image.Image:
    """Surgical pure #FF00FF chroma key removal + aggressive pink edge de-fringe without eating violet armor."""
    arr = np.array(im.convert("RGBA"), dtype=np.int32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    h, w = r.shape

    # Strong pure magenta background detector (high R, high B, very low G, R≈B)
    mg_diff = np.minimum(r, b) - g
    rb_close = np.abs(r - b)
    seed_bg = (mg_diff > 75) & (r > 155) & (b > 155) & (rb_close < 75)

    # Flood-fill from image edges + seed_bg so enclosed dark-violet armor/eyes are NEVER eaten!
    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if seed_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if seed_bg[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((x, y))

    # Also seed interior magenta holes (e.g., between legs, inside bow, under wings) where pure bright magenta appears
    pure_hole = (r > 205) & (b > 205) & (g < 85) & (rb_close < 55)
    ys_h, xs_h = np.where(pure_hole)
    for x, y in zip(xs_h, ys_h):
        if not visited[y, x]:
            visited[y, x] = True
            q.append((int(x), int(y)))

    # Soft magenta threshold allowed ONLY during connected flood-fill from background
    flood_ok = (mg_diff > 40) & (r > 115) & (b > 115) & (rb_close < 95)
    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny, nx] and flood_ok[ny, nx]:
                visited[ny, nx] = True
                q.append((nx, ny))

    alpha = np.where(visited, 0, 255).astype(np.uint8)

    # 2 passes of 1px magenta-fringe erosion on silhouette boundary pixels
    for _ in range(2):
        pad = np.pad(alpha == 0, 1, constant_values=True)
        adj = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
        fringe = (alpha > 0) & adj & (mg_diff > 22) & (r > 88) & (b > 88) & (rb_close < 90)
        alpha[fringe] = 0

    # Subtle de-spill on surviving 1px outline pixels so dark outlines stay pure charcoal, not pinkish
    pad = np.pad(alpha == 0, 1, constant_values=True)
    adj = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    spill = (alpha > 0) & adj & (mg_diff > 14) & (r > 60) & (b > 60)
    arr[spill, 0] = np.minimum(arr[spill, 0], arr[spill, 1] + 24)
    arr[spill, 2] = np.minimum(arr[spill, 2], arr[spill, 1] + 24)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = np.clip(arr[:, :, 0], 0, 255)
    out[:, :, 1] = np.clip(arr[:, :, 1], 0, 255)
    out[:, :, 2] = np.clip(arr[:, :, 2], 0, 255)
    out[:, :, 3] = alpha
    return Image.fromarray(out, "RGBA")


def extract_grid_sprites(sheet_path: str, cols: int, rows: int, names: list):
    """Extract sprites from a cleanly spaced cols x rows magenta sheet using connected components assigned to cells."""
    rgba = clean_magenta_chroma(Image.open(sheet_path))
    arr = np.array(rgba)
    h, w = arr.shape[:2]
    mask = arr[:, :, 3] > 0
    labels = np.zeros((h, w), dtype=np.int32)
    cid = 0
    comps = {}

    for y in range(h):
        for x in range(w):
            if mask[y, x] and labels[y, x] == 0:
                cid += 1
                q = deque([(x, y)])
                labels[y, x] = cid
                xs, ys = [], []
                while q:
                    cx, cy = q.popleft()
                    xs.append(cx)
                    ys.append(cy)
                    for ny in range(max(0, cy - 1), min(h, cy + 2)):
                        for nx in range(max(0, cx - 1), min(w, cx + 2)):
                            if mask[ny, nx] and labels[ny, nx] == 0:
                                labels[ny, nx] = cid
                                q.append((nx, ny))
                if len(xs) >= 12:
                    comps[cid] = (np.array(xs, dtype=np.int32), np.array(ys, dtype=np.int32))

    # Build grid cell centers
    anchors = []
    for idx, name in enumerate(names):
        r, c = divmod(idx, cols)
        ax = (c + 0.5) * (w / cols)
        ay = (r + 0.5) * (h / rows)
        anchors.append((name, ax, ay))

    assigned = {n: [] for n in names}
    cell_w = w / cols
    cell_h = h / rows
    for c_id, (xs, ys) in comps.items():
        mx, my = float(xs.mean()), float(ys.mean())
        best_n, best_d = None, 1e18
        for n, ax, ay in anchors:
            # Normalized grid distance
            d = math.hypot((mx - ax) / cell_w, (my - ay) / cell_h)
            if d < best_d:
                best_d = d
                best_n = n
        if best_d < 0.72:
            assigned[best_n].append(c_id)

    extracted = {}
    for n in names:
        cids = assigned[n]
        if not cids:
            raise RuntimeError(f"Failed to extract sprite '{n}' from {sheet_path}")
        all_x = np.concatenate([comps[c][0] for c in cids])
        all_y = np.concatenate([comps[c][1] for c in cids])
        x0, x1 = int(all_x.min()), int(all_x.max()) + 1
        y0, y1 = int(all_y.min()), int(all_y.max()) + 1
        crop = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
        for c in cids:
            xs, ys = comps[c]
            crop[ys - y0, xs - x0] = arr[ys, xs]
        extracted[n] = Image.fromarray(crop, "RGBA")
    return extracted


def fit_sprite(obj: Image.Image, fw: int, fh: int, ground_align: bool = True, margin: int = 3) -> Image.Image:
    """Scale high-res sprite cleanly into fw x fh with crisp pixel-art alpha & zero edge touch."""
    avail_w = fw - margin * 2
    avail_h = fh - margin * 2
    sc = min(avail_w / max(1, obj.width), avail_h / max(1, obj.height))
    nw = max(1, int(round(obj.width * sc)))
    nh = max(1, int(round(obj.height * sc)))
    resized = obj.resize((nw, nh), Image.Resampling.LANCZOS)
    rarr = np.array(resized)
    # Crisp pixel-art silhouette (no muddy semi-transparent haze!)
    rarr[:, :, 3] = np.where(rarr[:, :, 3] >= 115, 255, 0)
    resized = Image.fromarray(rarr, "RGBA")
    out = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    px = (fw - nw) // 2
    py = (fh - margin - nh) if ground_align else ((fh - nh) // 2)
    out.paste(resized, (px, max(margin, py)), resized)
    return out


def paste_region_xform(canvas: Image.Image, src: Image.Image, box, pivot_src, dst_pivot, angle_deg=0.0, sx=1.0, sy=1.0):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0 = max(0, min(src.width, x0))
    y0 = max(0, min(src.height, y0))
    x1 = max(x0, min(src.width, x1))
    y1 = max(y0, min(src.height, y1))
    crop = src.crop((x0, y0, x1, y1))
    cw, ch = crop.size
    if cw <= 0 or ch <= 0:
        return
    px_l = pivot_src[0] - x0
    py_l = pivot_src[1] - y0
    pad = max(cw, ch) + 8
    big = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
    big.paste(crop, (int(round(pad - px_l)), int(round(pad - py_l))), crop)
    if abs(sx - 1.0) > 0.01 or abs(sy - 1.0) > 0.01:
        nw = max(1, int(round(big.width * sx)))
        nh = max(1, int(round(big.height * sy)))
        scaled = big.resize((nw, nh), Image.Resampling.NEAREST)
        big2 = Image.new("RGBA", big.size, (0, 0, 0, 0))
        big2.paste(scaled, ((big.width - nw) // 2, (big.height - nh) // 2), scaled)
        big = big2
    if abs(angle_deg) > 0.25:
        big = big.rotate(angle_deg, resample=Image.Resampling.NEAREST, expand=False, center=(pad, pad))
    canvas.alpha_composite(big, (int(round(dst_pivot[0] - pad)), int(round(dst_pivot[1] - pad))))


def flash_hit(im: Image.Image, rgb=(255, 224, 175), mix=0.58) -> Image.Image:
    arr = np.array(im, dtype=np.float32)
    m = arr[:, :, 3] > 100
    arr[m, 0] = np.clip(arr[m, 0] * (1 - mix) + rgb[0] * mix, 0, 255)
    arr[m, 1] = np.clip(arr[m, 1] * (1 - mix) + rgb[1] * mix, 0, 255)
    arr[m, 2] = np.clip(arr[m, 2] * (1 - mix) + rgb[2] * mix, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def ensure_clean_cell(cell: Image.Image) -> Image.Image:
    """Guarantee crisp binary pixel alpha & >=1px clean border so ZERO flat edge-clipping occurs."""
    arr = np.array(cell)
    arr[:, :, 3] = np.where(arr[:, :, 3] >= 115, 255, 0)
    cell = Image.fromarray(arr, "RGBA")
    fw, fh = cell.size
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
            clean = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            clean.paste(obj, (nx, ny), obj)
            return clean
    return cell


def build_familiar_anim_sheet(base_56: Image.Image, species: str) -> Image.Image:
    """Build 8-frame x 2-row (448x112) living pixel-art sheet with authentic wingbeats / wolf gallop / golem stomp."""
    fw, fh = 56, 56
    sheet = Image.new("RGBA", (fw * FRAMES, fh * 2), (0, 0, 0, 0))

    for row in range(2):
        is_atk = (row == 1)
        for f in range(FRAMES):
            t = f / float(FRAMES)
            s = math.sin(t * math.tau)
            c = math.cos(t * math.tau)
            tile = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))

            if species == "ember_dragon":
                # Articulated dragon wings (left/top half) + breathing/rearing body
                flap = (s * 24.0) if not is_atk else (22.0 if f in (1, 2) else (-24.0 if f in (3, 4) else s * 12.0))
                lift = -c * 2.6 + (-2.5 if is_atk and f in (2, 3) else 0)
                paste_region_xform(tile, base_56, (0, 0, 29, 34), (26, 25), (26, 25 + lift), angle_deg=flap, sy=1.0 - abs(s) * 0.14)
                paste_region_xform(tile, base_56, (0, 32, fw, fh), (28, 36), (28, 36 + lift), angle_deg=s * 3.0)
                paste_region_xform(tile, base_56, (24, 0, fw, fh), (30, 26), (30 + (3.5 if is_atk and f in (3, 4) else 0), 26 + lift), angle_deg=(-8.0 if is_atk and f in (3, 4) else -s * 3.5))

            elif species == "spectral_raven":
                # 4-WINGED GOTHIC RAVEN! Dramatic feathered wing sweeps on upper & lower wings!
                flap_up = s * 26.0 if not is_atk else (-24.0 if f in (2, 3, 4) else 20.0)
                flap_lo = -s * 18.0 if not is_atk else (-18.0 if f in (2, 3, 4) else 14.0)
                lift = -c * 3.2
                # Upper wing pair (top-left)
                paste_region_xform(tile, base_56, (0, 0, 31, 27), (28, 25), (28, 25 + lift), angle_deg=flap_up, sy=1.0 - max(0, s) * 0.16)
                # Lower wing pair (mid-left)
                paste_region_xform(tile, base_56, (0, 25, 30, 44), (28, 30), (28, 30 + lift), angle_deg=flap_lo)
                # Armored raven torso, skull/horned head & talons
                paste_region_xform(tile, base_56, (25, 8, fw, fh), (32, 30), (32 + (4 if is_atk and f in (3, 4) else 0), 30 + lift), angle_deg=(-10.0 if is_atk and f in (3, 4) else s * 4.0))

            elif species == "ash_wolf":
                # GROUNDED 4-LEGGED ARMORED WOLF GALLOP!
                gallop = s * 22.0
                bob = -abs(s) * 2.4
                lunge_x = 5 if (is_atk and f in (2, 3, 4)) else 0
                paste_region_xform(tile, base_56, (0, 32, 27, fh), (19, 34), (19 + lunge_x, 34 + bob), angle_deg=gallop)
                paste_region_xform(tile, base_56, (27, 32, fw, fh), (37, 34), (37 + lunge_x, 34 + bob), angle_deg=-gallop)
                paste_region_xform(tile, base_56, (0, 0, fw, 35), (28, 30), (28 + lunge_x, 30 + bob), angle_deg=-s * 4.5 + (-7 if lunge_x else 0))

            elif species == "obsidian_golem":
                # GROUNDED RUNED OBSIDIAN TITAN STOMP & FIST SLAM!
                bob = -abs(s) * 2.0
                punch = 6 if (is_atk and f in (3, 4)) else 0
                # Legs
                paste_region_xform(tile, base_56, (12, 35, 29, fh), (21, 36), (21, 36 + bob), angle_deg=s * 10.0)
                paste_region_xform(tile, base_56, (29, 35, 46, fh), (35, 36), (35, 36 + bob), angle_deg=-s * 10.0)
                # Left & right heavy fists
                paste_region_xform(tile, base_56, (0, 14, 17, 46), (14, 24), (14 + punch * 0.5, 24 + c * 2.8), angle_deg=s * 12.0)
                paste_region_xform(tile, base_56, (39, 14, fw, 46), (42, 24), (42 + punch, 24 - c * 2.8 + (4 if punch else 0)), angle_deg=-s * 14.0 - (18 if punch else 0))
                # Armored core & horned head
                paste_region_xform(tile, base_56, (14, 0, 42, 38), (28, 26), (28 + punch * 0.3, 26 + bob), angle_deg=-s * 2.5)

            else:  # ember_spirit (Ash Phoenix / Celestial Dragon-Soul)
                flap = s * 22.0 if not is_atk else (-22.0 if f in (2, 3, 4) else 16.0)
                hover = -c * 3.2
                paste_region_xform(tile, base_56, (0, 0, 26, 36), (25, 24), (25, 24 + hover), angle_deg=flap)
                paste_region_xform(tile, base_56, (32, 0, fw, 36), (33, 24), (33, 24 + hover), angle_deg=-flap * 0.85)
                paste_region_xform(tile, base_56, (21, 0, 38, fh), (29, 28), (29 + (3 if is_atk and f in (3, 4) else 0), 28 + hover), angle_deg=-s * 3.5)

            if is_atk and f in (3, 4):
                tile = flash_hit(tile, (255, 215, 130), 0.16)
            sheet.paste(ensure_clean_cell(tile), (f * fw, row * fh))
    return sheet


def build_enemy_anim_sheet(base: Image.Image, fw: int, fh: int, loco: str, style: str) -> Image.Image:
    """Build 8-frame x 4-row animated monster/boss sheet (0=march/fly, 1=idle, 2=attack, 3=hurt)."""
    sheet = Image.new("RGBA", (fw * FRAMES, fh * 4), (0, 0, 0, 0))
    cx = fw // 2
    waist = int(fh * 0.62)

    for row in range(4):
        for f in range(FRAMES):
            t = f / float(FRAMES)
            s = math.sin(t * math.tau)
            c = math.cos(t * math.tau)
            tile = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))

            if loco == "air":
                # Flying wyvern / plague raven / wraith / lich-archmage (facing LEFT -> wings primarily top/right)
                if style == "wraith" or style == "lich":
                    bob = -c * (3.5 if row in (0, 1) else 2.2)
                    lunge = (-6.0 if (row == 2 and f in (3, 4)) else (4.0 if (row == 2 and f in (1, 2)) else 0))
                    tilt = (8.0 if (row == 2 and f in (3, 4)) else s * 4.5)
                    # Upper body/staff + flowing lower robes
                    paste_region_xform(tile, base, (0, waist - 4, fw, fh), (cx, waist), (cx + lunge * 0.5, waist + bob), angle_deg=-s * 7.0)
                    paste_region_xform(tile, base, (0, 0, fw, waist + 2), (cx, waist), (cx + lunge, waist + bob), angle_deg=tilt)
                else:
                    # Winged Wyvern / Plague Raven (real sweeping wingbeats!)
                    flap = s * 22.0 if row != 2 else (-24.0 if f in (2, 3, 4) else 18.0)
                    lift = -c * 3.6
                    lunge = -6.0 if (row == 2 and f in (3, 4)) else 0
                    # Rear/upper right wing
                    paste_region_xform(tile, base, (int(fw * 0.44), 0, fw, int(fh * 0.62)), (int(fw * 0.48), int(fh * 0.42)), (int(fw * 0.48) + lunge, int(fh * 0.42) + lift), angle_deg=-flap, sy=1.0 - max(0, s) * 0.14)
                    # Front/upper left wing tip
                    paste_region_xform(tile, base, (0, 0, int(fw * 0.48), int(fh * 0.44)), (int(fw * 0.44), int(fh * 0.40)), (int(fw * 0.44) + lunge, int(fh * 0.40) + lift), angle_deg=flap * 0.75)
                    # Body, head, talons, tail
                    paste_region_xform(tile, base, (0, int(fh * 0.30), fw, fh), (cx, int(fh * 0.52)), (cx + lunge, int(fh * 0.52) + lift), angle_deg=(9.0 if lunge else -s * 4.0))
            elif style == "quadruped":
                # Alpha Hellhound gallop/prowl (facing LEFT)
                stride = s * (20.0 if row == 0 else (6.0 if row == 1 else 0))
                bob = -abs(s) * (2.6 if row == 0 else 1.0)
                lunge = (-7.0 if (row == 2 and f in (3, 4)) else (4.0 if (row == 2 and f in (1, 2)) else 0))
                paste_region_xform(tile, base, (0, waist - 2, cx, fh), (int(fw * 0.32), waist), (int(fw * 0.32) + lunge, waist + bob), angle_deg=-stride)
                paste_region_xform(tile, base, (cx, waist - 2, fw, fh), (int(fw * 0.68), waist), (int(fw * 0.68) + lunge, waist + bob), angle_deg=stride)
                paste_region_xform(tile, base, (0, 0, fw, waist + 3), (cx, waist), (cx + lunge, waist + bob), angle_deg=(10.0 if lunge < 0 else s * 4.0))
            else:
                # Bipedal dark-fantasy monster / archer / cultist / knight / colossal boss (facing LEFT)
                if row == 0:
                    bob = -abs(s) * 2.6
                    la, ra = s * 16.0, -s * 16.0
                    ta = 4.0 + s * 3.0
                    dx = 0
                elif row == 1:
                    bob = s * 1.3
                    la, ra, ta, dx = 0, 0, s * 1.8, 0
                elif row == 2:
                    # Windup right -> Cleave/Draw/Slam left!
                    seq = [(3, 1, -6, 6, -6), (5, 2, -10, 10, -10), (-4, -1, 14, -16, 12), (-9, 1, 18, -18, 16), (-8, 1, 14, -14, 12), (-4, 0, 8, -8, 6), (-1, 0, 3, -3, 2), (0, 0, 0, 0, 0)]
                    dx, bob, la, ra, ta = seq[f]
                    if style in ("archer", "cultist"):
                        dx *= 0.45
                        ta *= 0.55
                else:
                    dx, bob, la, ra, ta = 4.0 * (1 - t), 0, -4, 4, -8.0 * (1 - t)

                # Legs
                paste_region_xform(tile, base, (0, waist - 3, cx + 2, fh), (int(fw * 0.38), waist), (int(fw * 0.38) + dx * 0.7, waist + bob), angle_deg=la)
                paste_region_xform(tile, base, (cx - 2, waist - 3, fw, fh), (int(fw * 0.62), waist), (int(fw * 0.62) + dx * 0.5, waist + bob), angle_deg=ra)
                # Upper body & weapon
                paste_region_xform(tile, base, (0, 0, fw, waist + 3), (cx, waist), (cx + dx, waist + bob), angle_deg=ta)

            if row == 2 and f in (3, 4):
                tile = flash_hit(tile, (255, 195, 110), 0.14)
            elif row == 3 and f in (0, 1, 2):
                tile = flash_hit(tile, (255, 240, 225), 0.62)

            sheet.paste(ensure_clean_cell(tile), (f * fw, row * fh))
    return sheet


def main():
    fam_order = ["ember_dragon", "spectral_raven", "ash_wolf", "obsidian_golem", "ember_spirit"]
    preview_items = []

    print("=== 1. Extracting & animating 5 TRUE Evo II Familiars ===")
    e2_raw = extract_grid_sprites(os.path.join(ART_DIR, "sheet_fam_evos_stage2_1798400170521.jpg"), 5, 1, fam_order)
    for sp in fam_order:
        ground = sp in ("ash_wolf", "obsidian_golem")
        base_56 = fit_sprite(e2_raw[sp], 56, 56, ground_align=ground, margin=2)
        sheet = build_familiar_anim_sheet(base_56, sp)
        sheet.save(os.path.join(FAM_DIR, f"fam_{sp}_e2.png"))
        preview_items.append((f"{sp[:8]}_e2", sheet.crop((0, 0, 56, 56))))

    print("=== 2. Extracting & animating 5 TRUE Evo III Familiars ===")
    e3_raw = extract_grid_sprites(os.path.join(ART_DIR, "sheet_fam_evos_stage3_1798400181599.jpg"), 5, 1, fam_order)
    for sp in fam_order:
        ground = sp in ("ash_wolf", "obsidian_golem")
        base_56 = fit_sprite(e3_raw[sp], 56, 56, ground_align=ground, margin=2)
        sheet = build_familiar_anim_sheet(base_56, sp)
        sheet.save(os.path.join(FAM_DIR, f"fam_{sp}_e3.png"))
        preview_items.append((f"{sp[:8]}_e3", sheet.crop((0, 0, 56, 56))))

    print("=== 3. Extracting & animating 8 TRUE Original Monsters ===")
    mon_specs = [
        ("enemy_ash_archer",        72, 72, "ground", "archer"),
        ("enemy_blood_cultist",     76, 76, "ground", "cultist"),
        ("enemy_cinder_wyvern",     84, 84, "air",    "winged"),
        ("enemy_abyssal_raven",     76, 76, "air",    "winged"),
        ("enemy_ember_wraith",      76, 76, "air",    "wraith"),
        ("enemy_fenrir_alpha",      80, 80, "ground", "quadruped"),
        ("enemy_blood_berserker",   84, 84, "ground", "melee"),
        ("enemy_obsidian_sentinel", 84, 84, "ground", "melee"),
    ]
    mon_raw = extract_grid_sprites(
        os.path.join(ART_DIR, "sheet_bestiary_new_monsters_1798400228783.jpg"),
        4, 2, [m[0] for m in mon_specs],
    )
    for name, fw, fh, loco, style in mon_specs:
        base = fit_sprite(mon_raw[name], fw, fh, ground_align=(loco == "ground"), margin=3)
        sheet = build_enemy_anim_sheet(base, fw, fh, loco, style)
        sheet.save(os.path.join(ENEMY_DIR, f"{name}.png"))
        preview_items.append((name.replace("enemy_", ""), sheet.crop((0, 0, fw, fh))))

    print("=== 4. Extracting & animating 3 TRUE Epic Bosses ===")
    boss_specs = [
        ("boss_pyroclast", 124, 124, "ground", "boss"),
        ("boss_malakor",   124, 124, "ground", "boss"),
        ("boss_vorthax",   124, 124, "air",    "lich"),
    ]
    boss_raw = extract_grid_sprites(
        os.path.join(ART_DIR, "sheet_bestiary_new_bosses_1798400236759.jpg"),
        3, 1, [b[0] for b in boss_specs],
    )
    for name, fw, fh, loco, style in boss_specs:
        base = fit_sprite(boss_raw[name], fw, fh, ground_align=(loco == "ground"), margin=3)
        sheet = build_enemy_anim_sheet(base, fw, fh, loco, style)
        sheet.save(os.path.join(ENEMY_DIR, f"{name}.png"))
        preview_items.append((name, sheet.crop((0, 0, fw, fh))))

    # Build bright teal checkerboard preview of ALL 21 brand-new creatures!
    cols = 7
    cell = 112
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
        if show.width <= 56:
            show = show.resize((84, 84), Image.Resampling.NEAREST)
        else:
            show.thumbnail((cell - 8, cell - 18), Image.Resampling.NEAREST)
        canvas.alpha_composite(show, (x0 + (cell - show.width) // 2, y0 + 2))
        dr.text((x0 + 4, y0 + cell - 14), lbl[:15], fill=(255, 255, 255, 255))
    out_prev = os.path.join(OUT_DIR, "preview_premium_redesign.png")
    canvas.save(out_prev)
    print(f"ALL 21 MUSEUM-GRADE SPRITESHEETS SAVED! Preview: {out_prev}")


if __name__ == "__main__":
    main()
