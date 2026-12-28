"""FORGEBOUND master dark-fantasy pixel art palette and pixel drawing utilities."""
from PIL import Image

# Core 8 colors mandated by FORGEBOUND Art Direction + calibrated dark/light tonal ramps
HEX_PALETTE = {
    # Noir charbon ramp (#151419)
    "void": "#0B0A0D",
    "charcoal": "#151419",
    "charcoal_hi": "#23212A",
    # Gris acier ramp (#45434B)
    "steel_dk": "#2F2D35",
    "steel": "#45434B",
    "steel_mid": "#62606B",
    "steel_hi": "#878491",
    "steel_spec": "#B5B2BE",
    # Blanc cendre ramp (#D4D0C8)
    "ash_dk": "#9B968D",
    "ash": "#D4D0C8",
    "ash_hi": "#EFECE6",
    # Cuivre ancien ramp (#A65E37)
    "copper_dk": "#5E311B",
    "copper_mid": "#824627",
    "copper": "#A65E37",
    "copper_hi": "#CC7D4F",
    # Orange incandescent ramp (#F07832)
    "ember_dk": "#B04218",
    "ember": "#F07832",
    "ember_hi": "#FFA84C",
    "ember_core": "#FFE08A",
    # Rouge sang ramp (#782E35)
    "blood_dk": "#42161B",
    "blood": "#782E35",
    "blood_hi": "#A8414A",
    "blood_glow": "#D95763",
    # Violet abyssal ramp (#48335F)
    "abyss_dk": "#271A36",
    "abyss": "#48335F",
    "abyss_hi": "#6E4F91",
    "abyss_glow": "#A478D4",
    # Or ancien ramp (#C5A35C)
    "gold_dk": "#755C2B",
    "gold_mid": "#9E7E3F",
    "gold": "#C5A35C",
    "gold_hi": "#E5C982",
    "gold_spec": "#FFF0BC",
    # Leather / stone accents derived from palette harmony
    "leather_dk": "#2E201B",
    "leather": "#4D352B",
    "leather_hi": "#6B4B3C",
}


def hex_to_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


C = {k: hex_to_rgba(v) for k, v in HEX_PALETTE.items()}
TRANSPARENT = (0, 0, 0, 0)

PALETTE_RGB_LIST = [hex_to_rgba(v)[:3] for v in HEX_PALETTE.values()]


def build_pil_palette_image():
    pal_img = Image.new("P", (1, 1))
    flat = []
    for rgb in PALETTE_RGB_LIST:
        flat.extend(rgb)
    # Pad to 256 colors repeating charcoal
    while len(flat) < 768:
        flat.extend(C["charcoal"][:3])
    pal_img.putpalette(flat)
    return pal_img


def px(img, x, y, color):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < img.width and 0 <= y < img.height:
        if color[3] == 0:
            return
        if color[3] == 255:
            img.putpixel((x, y), color)
        else:
            dst = img.getpixel((x, y))
            a = color[3] / 255.0
            ia = 1.0 - a
            if dst[3] == 0:
                img.putpixel((x, y), color)
            else:
                out = (
                    int(color[0] * a + dst[0] * ia),
                    int(color[1] * a + dst[1] * ia),
                    int(color[2] * a + dst[2] * ia),
                    min(255, int(color[3] + dst[3] * ia)),
                )
                img.putpixel((x, y), out)


def rect(img, x0, y0, x1, y1, color):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            px(img, x, y, color)


def line(img, x0, y0, x1, y1, color, thickness=1):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        if thickness <= 1:
            px(img, x0, y0, color)
        else:
            r = thickness // 2
            for oy in range(-r, r + 1):
                for ox in range(-r, r + 1):
                    px(img, x0 + ox, y0 + oy, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def ellipse(img, cx, cy, rx, ry, fill, hi=None, dk=None):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx <= 0 or ry <= 0:
                continue
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = nx * nx + ny * ny
            if d <= 1.0:
                col = fill
                if hi and (nx * 0.6 + ny * 0.8) < -0.35:
                    col = hi
                elif dk and (nx * 0.6 + ny * 0.8) > 0.42:
                    col = dk
                px(img, x, y, col)


def add_pixel_outline(img, outline_color=None):
    if outline_color is None:
        outline_color = C["void"]
    w, h = img.size
    src = img.load()
    out = img.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                # 4-connected pixel art outline
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 180:
                        dst[x, y] = outline_color
                        break
    return out


def shaded_box(img, x0, y0, x1, y1, dk, mid, hi, spec=None, rim=None):
    """Draw a pixel-shaded metallic/armored plate with directional top-left specular & optional ember rim."""
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            col = mid
            if y == y0 or x == x0:
                col = hi
            if y == y1 or x == x1:
                col = dk
            if spec and y == y0 and x == x0:
                col = spec
            if rim and x == x1 and y < y1:
                col = rim
            px(img, x, y, col)
