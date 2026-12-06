#!/usr/bin/env python3
"""Cutest Cat Photo Contest — procedural portrait of a fluffy orange tabby
kitten sitting in a woven basket, warm golden-hour light.

Stdlib + PIL only. No network, no input files, no secrets.
Reads MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR with /input / /output fallbacks
and writes entry.png (1024x1024, PNG, well under 1 MiB).
Drawn at 2048x2048 and downscaled with LANCZOS for a sharp, photographic feel.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2048                      # supersample canvas
OUT = 1024                    # final size
random.seed(20261206)

# ---------------------------------------------------------------- palette
CREAM = (255, 243, 214)
WARM_BG_EDGE = (214, 138, 66)
WARM_BG_MID = (244, 196, 128)
FUR = (242, 166, 90)          # main orange fur
FUR_DARK = (214, 126, 43)     # tabby stripes / shading
FUR_DEEP = (176, 96, 28)
FUR_LIGHT = (252, 205, 140)
FUR_CREAM = (253, 235, 208)   # muzzle / chest / belly
PINK = (244, 150, 160)
PINK_DARK = (226, 110, 128)
BASKET = (176, 122, 69)
BASKET_DARK = (143, 94, 46)
BASKET_LIGHT = (200, 154, 99)
IRIS = (232, 150, 60)
IRIS_DARK = (176, 96, 20)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rgba(rgb, a=255):
    return (rgb[0], rgb[1], rgb[2], a)


def new_layer():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def paste(base, layer):
    base.alpha_composite(layer)


def soft_ellipse(draw, box, fill, blur=0):
    """Draw a filled ellipse on its own layer, optionally blurred."""
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    d.ellipse(box, fill=fill)
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
    return lay


def rounded_poly(draw, pts, fill):
    draw.polygon(pts, fill=fill)


# ---------------------------------------------------------------- background
def make_background():
    """Warm golden-hour radial gradient + soft bokeh + gentle vignette."""
    bg = Image.new("RGB", (S, S), WARM_BG_EDGE)
    d = ImageDraw.Draw(bg)
    cx, cy = S // 2, int(S * 0.44)
    # concentric ellipses, warm cream centre -> amber edge
    steps = 90
    for i in range(steps, 0, -1):
        t = i / steps
        r = int(1500 * t)
        col = lerp(CREAM, WARM_BG_EDGE, t ** 1.6)
        d.ellipse([cx - r, cy - int(r * 0.92), cx + r, cy + int(r * 0.92)],
                  fill=col)
    bg = bg.filter(ImageFilter.GaussianBlur(6))

    # soft bokeh lights, upper area and sides
    bok = new_layer()
    bd = ImageDraw.Draw(bok)
    bokeh_cols = [(255, 220, 160), (255, 200, 120), (250, 180, 110),
                  (255, 235, 190), (240, 170, 100)]
    for _ in range(26):
        x = random.randint(60, S - 60)
        y = random.randint(60, int(S * 0.62))
        r = random.randint(28, 110)
        col = random.choice(bokeh_cols)
        a = random.randint(26, 70)
        bd.ellipse([x - r, y - r, x + r, y + r], fill=rgba(col, a))
    bok = bok.filter(ImageFilter.GaussianBlur(38))
    bg = bg.convert("RGBA")
    paste(bg, bok)

    # warm sun glow, top-left
    glow = soft_ellipse(ImageDraw.Draw(new_layer()),
                        [80, 40, 900, 860], rgba((255, 226, 160), 90), blur=90)
    paste(bg, glow)

    # gentle vignette: smooth radial darkening toward the corners
    small = 256
    px = []
    for yy in range(small):
        for xx in range(small):
            dx = (xx - small / 2) / (small / 2)
            dy = (yy - small / 2) / (small / 2)
            d = min(1.0, math.hypot(dx, dy))
            t = max(0.0, d - 0.55) / 0.45
            px.append(int(96 * t ** 1.8))
    mask = Image.new("L", (small, small))
    mask.putdata(px)
    mask = mask.filter(ImageFilter.GaussianBlur(6)).resize((S, S))
    dark = Image.new("RGBA", (S, S), (110, 55, 10, 255))
    bg.paste(dark, (0, 0), mask)
    return bg


# ---------------------------------------------------------------- fur helpers
def fur_edge(draw, cx, cy, rx, ry, n, col_dark, col_light, length=46,
             a0=0.0, a1=2 * math.pi):
    """Short soft strokes sticking out around an ellipse edge (fluffy rim)."""
    for i in range(n):
        t = a0 + (a1 - a0) * i / max(1, n - 1)
        t += random.uniform(-0.03, 0.03)
        x0 = cx + rx * math.cos(t)
        y0 = cy + ry * math.sin(t)
        L = length * random.uniform(0.5, 1.1)
        ang = t + random.uniform(-0.25, 0.25)
        x1 = cx + (rx + L) * math.cos(ang)
        y1 = cy + (ry + L) * math.sin(ang)
        col = random.choice([col_dark, col_light, FUR])
        draw.line([x0, y0, x1, y1], fill=rgba(col, random.randint(80, 160)),
                  width=random.randint(4, 7))


def speckle(draw, box, n, cols, a_lo=40, a_hi=120, r_lo=2, r_hi=7):
    for _ in range(n):
        x = random.randint(box[0], box[2])
        y = random.randint(box[1], box[3])
        r = random.randint(r_lo, r_hi)
        col = random.choice(cols)
        draw.ellipse([x - r, y - r, x + r, y + r],
                     fill=rgba(col, random.randint(a_lo, a_hi)))


# ---------------------------------------------------------------- basket
def draw_basket(img):
    """Woven basket, bottom centre, with a thick braided rim."""
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    # soft ground shadow
    sh = soft_ellipse(d, [330, 1830, 1718, 1990], rgba((90, 45, 10), 110),
                      blur=34)
    paste(img, sh)

    # basket body: rounded trapezoid
    top_y, bot_y = 1290, 1900
    top_w, bot_w = 640, 520
    cx = S // 2
    d.polygon([(cx - top_w, top_y), (cx + top_w, top_y),
               (cx + bot_w, bot_y), (cx - bot_w, bot_y)],
              fill=rgba(BASKET, 255))
    # weave: horizontal bands, alternating offset rounded blocks
    rows = 9
    for r in range(rows):
        y0 = top_y + 14 + r * (bot_y - top_y - 28) // rows
        y1 = y0 + (bot_y - top_y - 28) // rows - 6
        t0 = (y0 - top_y) / (bot_y - top_y)
        t1 = (y1 - top_y) / (bot_y - top_y)
        x0 = cx - (top_w + (bot_w - top_w) * t0)
        x1 = cx + (top_w + (bot_w - top_w) * t1)
        n = 9 if r % 2 == 0 else 8
        off = 0 if r % 2 == 0 else (x1 - x0) / n / 2
        for k in range(n):
            bx0 = x0 + off + k * (x1 - x0) / n + 4
            bx1 = x0 + off + (k + 1) * (x1 - x0) / n - 4
            col = BASKET_LIGHT if (k + r) % 2 == 0 else BASKET_DARK
            d.rounded_rectangle([bx0, y0, bx1, y1], radius=14,
                                fill=rgba(col, 255))
        d.line([x0, y1 + 2, x1, y1 + 2], fill=rgba((90, 55, 20), 90), width=4)
    # vertical weave shading
    for k in range(-5, 6):
        x = cx + k * 118
        d.line([x, top_y + 10, x + k * 8, bot_y - 8],
               fill=rgba((120, 75, 30), 70), width=10)
    paste(img, lay)

    # thick braided rim (ellipse band)
    rim = new_layer()
    rd = ImageDraw.Draw(rim)
    rd.ellipse([cx - 700, 1180, cx + 700, 1400], fill=rgba(BASKET_DARK, 255))
    rd.ellipse([cx - 640, 1210, cx + 640, 1370], fill=rgba(BASKET, 255))
    for k in range(26):
        t = k / 26 * 2 * math.pi
        x = cx + 668 * math.cos(t)
        y = 1290 + 92 * math.sin(t)
        col = BASKET_LIGHT if k % 2 == 0 else BASKET_DARK
        rd.ellipse([x - 34, y - 26, x + 34, y + 26], fill=rgba(col, 255))
    rd.ellipse([cx - 612, 1224, cx + 612, 1356], fill=rgba((96, 58, 28), 255))
    paste(img, rim)
    # inner shadow of the rim opening
    inner = soft_ellipse(ImageDraw.Draw(new_layer()),
                         [cx - 560, 1230, cx + 560, 1345],
                         rgba((70, 40, 12), 130), blur=18)
    paste(img, inner)


# ---------------------------------------------------------------- kitten
def draw_ears(img):
    """Two rounded ears (rotated ellipses, no sharp tips) with pink inners."""
    cx = S // 2
    for side in (-1, 1):
        ex = cx + side * 330
        ey = 430
        lay = new_layer()
        d = ImageDraw.Draw(lay)
        # outer ear: tall rounded ellipse
        d.ellipse([ex - 185, ey - 170, ex + 185, ey + 370],
                  fill=rgba(FUR, 255))
        # soft darker edge on the outer side
        d.arc([ex - 185, ey - 170, ex + 185, ey + 370], start=200, end=340,
              fill=rgba(FUR_DARK, 140), width=16)
        # pink inner ear
        d.ellipse([ex - 105, ey - 60, ex + 105, ey + 300],
                  fill=rgba(PINK, 255))
        d.ellipse([ex - 70, ey - 10, ex + 70, ey + 250],
                  fill=rgba(PINK_DARK, 220))
        # tilt the ear outward and paste
        lay = lay.rotate(side * -14, center=(ex, ey + 200),
                         resample=Image.BICUBIC)
        paste(img, lay)
        # ear tufts at the base
        d2 = ImageDraw.Draw(img)
        fur_edge(d2, ex + side * 20, ey + 60, 150, 150, 18,
                 FUR_DARK, FUR_LIGHT, length=26,
                 a0=-0.4 if side < 0 else math.pi - 0.9,
                 a1=0.9 if side < 0 else math.pi + 0.4)


def draw_head_base(img):
    """Head + cheeks + forehead tabby stripes + fur rim."""
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    cx, cy = S // 2, 880
    # soft fluffy halo behind the head (blurred, slightly larger ellipse)
    halo = soft_ellipse(d, [cx - 585, cy - 515, cx + 585, cy + 505],
                        rgba(FUR_LIGHT, 210), blur=26)
    paste(img, halo)
    # head
    d.ellipse([cx - 540, cy - 480, cx + 540, cy + 470], fill=rgba(FUR, 255))
    # forehead shading: soft darker top, lighter centre
    top = soft_ellipse(d, [cx - 420, cy - 470, cx + 420, cy - 60],
                       rgba(FUR_DARK, 70), blur=60)
    paste(img, top)
    # soft fur speckle over the forehead/cheeks only (kept off the muzzle)
    speckle(d, [cx - 480, cy - 420, cx + 480, cy + 40], 550,
            [FUR_DARK, FUR_LIGHT], 20, 60, 2, 5)
    # tabby stripes on forehead: short, curved, following the head
    for dx, tilt in [(-150, -0.45), (-55, -0.18), (55, 0.18), (150, 0.45)]:
        x0 = cx + dx
        d.line([x0, cy - 420, x0 + tilt * 110, cy - 290],
               fill=rgba(FUR_DARK, 160), width=26)
        d.line([x0, cy - 420, x0 + tilt * 110, cy - 290],
               fill=rgba(FUR_DEEP, 210), width=15)
    # cheek stripes: short, angled, only on the outer cheeks
    for side in (-1, 1):
        for j, yy in enumerate((980, 1040, 1100)):
            d.line([cx + side * 330, yy, cx + side * 470, yy + 20 - j * 12],
                   fill=rgba(FUR_DEEP, 130), width=14)
    # cream muzzle area (smaller, warmer, blends into the fur)
    d.ellipse([cx - 235, cy + 110, cx + 235, cy + 370], fill=rgba((247, 219, 178), 255))
    d.ellipse([cx - 170, cy + 160, cx + 170, cy + 355], fill=rgba((247, 219, 178), 255))
    paste(img, lay)


def draw_eye(img, ex, ey, r=108):
    """One big round kitten eye: amber iris, dark pupil, catchlights."""
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    # eye white / lid shadow
    d.ellipse([ex - r - 14, ey - r - 10, ex + r + 14, ey + r + 10],
              fill=rgba((255, 250, 240), 255))
    d.ellipse([ex - r - 14, ey - r - 10, ex + r + 14, ey + r + 10],
              outline=rgba(FUR_DEEP, 160), width=8)
    # iris: radial-ish shading via stacked ellipses
    for i, (rr, col) in enumerate([(r, IRIS_DARK), (int(r * 0.86), IRIS),
                                  (int(r * 0.62), (244, 178, 92))]):
        d.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], fill=rgba(col, 255))
    # iris radial fibres
    for k in range(36):
        t = k / 36 * 2 * math.pi
        x0 = ex + int(r * 0.30) * math.cos(t)
        y0 = ey + int(r * 0.30) * math.sin(t)
        x1 = ex + int(r * 0.82) * math.cos(t)
        y1 = ey + int(r * 0.82) * math.sin(t)
        d.line([x0, y0, x1, y1], fill=rgba(IRIS_DARK, 110), width=5)
    # vertical slit pupil
    pw, ph = int(r * 0.30), int(r * 0.70)
    d.ellipse([ex - pw, ey - ph, ex + pw, ey + ph], fill=rgba((20, 12, 8), 255))
    # catchlights: big upper-left + small lower-right
    d.ellipse([ex - int(r * 0.62), ey - int(r * 0.72),
               ex - int(r * 0.12), ey - int(r * 0.22)],
              fill=rgba((255, 255, 255), 255))
    d.ellipse([ex + int(r * 0.30), ey + int(r * 0.34),
               ex + int(r * 0.58), ey + int(r * 0.62)],
              fill=rgba((255, 255, 255), 220))
    # upper lid line
    d.arc([ex - r - 8, ey - r - 26, ex + r + 8, ey + r + 6],
          start=195, end=345, fill=rgba(FUR_DEEP, 200), width=12)
    paste(img, lay)


def draw_face(img):
    """Eyes, nose, mouth, whiskers, blush."""
    cx, cy = S // 2, 880
    draw_eye(img, cx - 250, cy - 60)
    draw_eye(img, cx + 250, cy - 60)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    # tiny pink nose (rounded triangle)
    nx, ny = cx, cy + 150
    d.polygon([(nx - 62, ny - 34), (nx + 62, ny - 34), (nx, ny + 58)],
              fill=rgba(PINK_DARK, 255))
    d.ellipse([nx - 62, ny - 48, nx + 62, ny + 10], fill=rgba(PINK, 255))
    d.ellipse([nx - 62, ny - 48, nx + 62, ny - 6], fill=rgba(PINK, 255))
    # shine on the nose
    d.ellipse([nx - 34, ny - 40, nx - 2, ny - 12],
              fill=rgba((255, 255, 255), 200))
    # mouth: little "w" under the nose
    d.arc([nx - 78, ny + 44, nx - 2, ny + 128], start=15, end=165,
          fill=rgba((120, 60, 40), 230), width=10)
    d.arc([nx + 2, ny + 44, nx + 78, ny + 128], start=15, end=165,
          fill=rgba((120, 60, 40), 230), width=10)
    # blush
    for side in (-1, 1):
        bl = soft_ellipse(d, [cx + side * 330 - 90, cy + 130,
                              cx + side * 330 + 90, cy + 260],
                          rgba((250, 150, 140), 90), blur=26)
        paste(img, bl)
    # whiskers: 3 per side, thin white curves
    for side in (-1, 1):
        for j, (dy, droop) in enumerate(((150, 26), (190, 52), (230, 84))):
            x0 = cx + side * 180
            y0 = cy + dy
            x1 = cx + side * 540
            y1 = cy + dy - 40 + droop
            mx = cx + side * 360
            my = cy + dy - 30 + droop // 2
            pts = []
            for k in range(25):
                t = k / 24
                px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1
                py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1
                pts.append((px, py))
            d.line(pts, fill=rgba((255, 255, 255), 235), width=7)
    paste(img, lay)


def draw_paws_and_props(img):
    """Two front paws on the basket rim, a flower on the ear, a yarn ball."""
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    cx = S // 2
    # paws resting on the rim
    for side in (-1, 1):
        px = cx + side * 300
        py = 1300
        d.ellipse([px - 150, py - 95, px + 150, py + 105],
                  fill=rgba(FUR, 255))
        d.ellipse([px - 150, py - 95, px + 150, py + 105],
                  outline=rgba(FUR_DARK, 120), width=8)
        # toe lines
        for k in (-1, 0, 1):
            d.line([px + k * 52, py + 18, px + k * 52, py + 88],
                   fill=rgba(FUR_DEEP, 190), width=9)
        # small pink toe beans
        for k in (-1, 0, 1):
            bx = px + k * 52
            d.ellipse([bx - 20, py + 62, bx + 20, py + 96],
                      fill=rgba((244, 170, 175), 255))
    # little pink flower tucked by the right ear
    fx, fy = cx + 430, 470
    for k in range(5):
        t = k / 5 * 2 * math.pi - math.pi / 2
        px = fx + 52 * math.cos(t)
        py = fy + 52 * math.sin(t)
        d.ellipse([px - 42, py - 42, px + 42, py + 42],
                  fill=rgba((252, 170, 190), 255))
        d.ellipse([px - 42, py - 42, px + 42, py + 42],
                  outline=rgba(PINK_DARK, 160), width=5)
    d.ellipse([fx - 30, fy - 30, fx + 30, fy + 30], fill=rgba((255, 214, 90), 255))
    d.ellipse([fx - 14, fy - 14, fx + 14, fy + 14], fill=rgba((230, 160, 40), 255))
    # yarn ball at the basket's lower right
    yx, yy, yr = 1580, 1800, 88
    d.ellipse([yx - yr, yy - yr, yx + yr, yy + yr], fill=rgba((232, 120, 130), 255))
    for k in range(9):
        t = -1.1 + k * 0.28
        d.arc([yx - yr, yy - yr, yx + yr, yy + yr], start=math.degrees(t),
              end=math.degrees(t + 1.9), fill=rgba((150, 45, 65), 250), width=14)
    for k in range(5):
        t = 0.4 + k * 0.5
        d.arc([yx - yr + 18, yy - yr + 18, yx + yr - 18, yy + yr - 18],
              start=math.degrees(t), end=math.degrees(t + 1.4),
              fill=rgba((250, 175, 185), 230), width=9)
    # short loose thread curling off the ball's top-left edge
    d.arc([yx - yr - 70, yy - yr - 70, yx - 10, yy - 10],
          start=250, end=20, fill=rgba((232, 120, 130), 255), width=9)
    paste(img, lay)


# ---------------------------------------------------------------- main
def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    _ = in_dir  # no input files are needed; the picture is generated in code
    os.makedirs(out_dir, exist_ok=True)

    img = make_background()
    draw_basket(img)
    draw_ears(img)
    draw_head_base(img)
    draw_face(img)
    draw_paws_and_props(img)

    # final warm light wash + soft top glow, then downscale
    wash = soft_ellipse(ImageDraw.Draw(new_layer()),
                        [300, 100, 1750, 1000], rgba((255, 220, 150), 46),
                        blur=110)
    paste(img, wash)
    img = img.convert("RGB").resize((OUT, OUT), Image.LANCZOS)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, "PNG", optimize=True)
    print("wrote", path, img.size)


if __name__ == "__main__":
    main()
