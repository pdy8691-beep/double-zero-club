#!/usr/bin/env python3
"""Generate Double Zero Club store graphics and Android launcher icons (PIL only).

Outputs
  store-kit/images/icon_512.png            512x512 store icon
  store-kit/images/feature_1024x500.png    1024x500 feature graphic
  app/src/main/res/mipmap-*/ic_launcher*.png   legacy, round, adaptive foreground/background/monochrome
  app/src/main/res/drawable-xxhdpi/splash_icon.png   Android 12+ splash icon (864x864, transparent)
"""
import math, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = ROOT / "work" / "double-zero-club"
FONTS = ROOT / "tmp" / "dzc" / "fonts"
LIMELIGHT = str(FONTS / "Limelight-Regular.ttf")
BC_BOLD = str(FONTS / "BarlowCondensed-Bold.ttf")
BC_SEMI = str(FONTS / "BarlowCondensed-SemiBold.ttf")
BC_MED = str(FONTS / "BarlowCondensed-Medium.ttf")
BARLOW = str(FONTS / "Barlow-Regular.ttf")
BARLOW_MED = str(FONTS / "Barlow-Medium.ttf")
BARLOW_SEMI = str(FONTS / "Barlow-SemiBold.ttf")

# palette (classic deep-green felt + brass gold)
GREEN_HI = (24, 102, 76)
GREEN_MID = (12, 66, 50)
GREEN_LO = (5, 26, 20)
GOLD_HI = (255, 231, 163)
GOLD = (226, 176, 74)
GOLD_DEEP = (150, 104, 30)
GOLD_DARK = (96, 64, 16)
RED = (196, 30, 52)
RED_DARK = (140, 18, 36)
BLACK = (22, 22, 27)
POCKET_GREEN = (15, 143, 85)
IVORY = (246, 238, 216)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))


def radial_gradient(size, inner, outer, cx=0.5, cy=0.5, radius=0.78, power=1.0):
    """Radial colour gradient (inner->outer) as RGB image."""
    w, h = size
    img = Image.new("RGB", (w, h))
    px = img.load()
    maxd = math.hypot(max(cx, 1 - cx) * w, max(cy, 1 - cy) * h) * radius
    for y in range(h):
        for x in range(w):
            d = math.hypot(x - cx * w, y - cy * h) / maxd
            t = min(1.0, max(0.0, d)) ** power
            px[x, y] = lerp(inner, outer, t)
    return img


def linear_gradient_v(size, top, bottom, stops=None):
    w, h = size
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        if stops:
            # stops: [(pos, color), ...]
            for i in range(len(stops) - 1):
                p0, c0 = stops[i]
                p1, c1 = stops[i + 1]
                if p0 <= t <= p1:
                    k = (t - p0) / (p1 - p0) if p1 > p0 else 0
                    c = lerp(c0, c1, k)
                    break
            else:
                c = stops[-1][1]
        else:
            c = lerp(top, bottom, t)
        for x in range(w):
            px[x, y] = c
    return img


def gold_v(size):
    return linear_gradient_v(size, GOLD_HI, GOLD_DARK, stops=[
        (0.00, (255, 244, 197)), (0.28, (240, 199, 108)), (0.50, (214, 160, 58)),
        (0.72, (167, 116, 36)), (0.90, (225, 179, 86)), (1.00, (255, 231, 163)),
    ])


def paste_masked(base, layer, mask, pos=(0, 0)):
    base.paste(layer, pos, mask)


def paint_alpha(base, color, pos, mask):
    """Alpha-composite a solid colour (r,g,b,a) through an L mask — keeps base alpha intact."""
    layer = Image.new("RGBA", mask.size, color[:3] + (255,))
    a = color[3] if len(color) > 3 else 255
    layer.putalpha(mask.point(lambda v: v * a // 255))
    base.alpha_composite(layer, (int(pos[0]), int(pos[1])))


def text_mask(text, font, padding=8):
    """Render text as an L mask, with its bounding box trimmed."""
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    box = d.textbbox((0, 0), text, font=font)
    w = box[2] - box[0] + padding * 2
    h = box[3] - box[1] + padding * 2
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((padding - box[0], padding - box[1]), text, font=font, fill=255)
    return m


def tracked_text_mask(text, font, tracking=0, padding=8):
    """Text mask with extra letter spacing (tracking px between glyphs)."""
    glyphs = []
    d0 = ImageDraw.Draw(Image.new("L", (10, 10)))
    total_w = 0
    max_h = 0
    min_top = 10 ** 6
    for ch in text:
        box = d0.textbbox((0, 0), ch, font=font)
        gw = d0.textlength(ch, font=font)
        glyphs.append((ch, gw, box))
        total_w += gw + tracking
        max_h = max(max_h, box[3] - box[1])
        min_top = min(min_top, box[1])
    total_w -= tracking
    w = int(math.ceil(total_w)) + padding * 2
    h = int(max_h + abs(min_top) + 4) + padding * 2
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    x = padding
    for ch, gw, box in glyphs:
        d.text((x, padding - min_top + 2), ch, font=font, fill=255)
        x += gw + tracking
    return m


def paint_gradient_text(base, text, font, center_xy, grad=gold_v, shadow=True, tracking=0, shadow_off=(0, 5), shadow_alpha=170, anchor="mm"):
    m = tracked_text_mask(text, font, tracking) if tracking else text_mask(text, font)
    w, h = m.size
    if anchor == "mm":
        x = int(center_xy[0] - w / 2); y = int(center_xy[1] - h / 2)
    elif anchor == "lm":
        x = int(center_xy[0]); y = int(center_xy[1] - h / 2)
    elif anchor == "la":
        x = int(center_xy[0]); y = int(center_xy[1])
    else:
        x, y = map(int, center_xy)
    if shadow:
        sh = m.filter(ImageFilter.GaussianBlur(max(2, h * 0.02)))
        paint_alpha(base, (0, 0, 0, shadow_alpha), (x + shadow_off[0], y + shadow_off[1]), sh)
    g = grad(m.size)
    base.paste(g, (x, y), m)
    return (x, y, x + w, y + h)


WHEEL_ORDER_N = 38


def draw_wheel(canvas, cx, cy, R, emboss=True):
    """Classic American double-zero wheel, top view. canvas RGBA, R outer radius (px)."""
    S = 2  # internal supersample for smooth wedges
    W = int(math.ceil(R * 2 + 8)) * S
    c = W // 2
    r = R * S
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # soft drop shadow under the wheel
    shadow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((c - r, c - r + int(0.018 * r), c + r, c + r + int(0.018 * r)), fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(int(0.02 * r)))
    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    base.alpha_composite(shadow)

    # --- outer brass rim
    rim_mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(rim_mask).ellipse((c - r, c - r, c + r, c + r), fill=255)
    rim_layer = gold_v((W, W)).convert("RGBA")
    # radial shade over the rim (darker at outer edge, light top-left)
    shade = Image.new("L", (W, W), 0)
    sd = ImageDraw.Draw(shade)
    sd.ellipse((c - r, c - r, c + r, c + r), fill=120)
    sd.ellipse((c - int(r * 0.94), c - int(r * 0.94), c + int(r * 0.94), c + int(r * 0.94)), fill=0)
    rim_layer = Image.composite(Image.new("RGBA", (W, W), (90, 60, 14, 255)), rim_layer, shade.point(lambda v: int(v * 0.85)))
    base.paste(rim_layer, (0, 0), rim_mask)

    # rim bevel lines
    d = ImageDraw.Draw(base)
    for k, col, wd in [(0.995, (255, 244, 205, 220), 0.008), (0.905, (70, 45, 10, 230), 0.010),
                       (0.893, (255, 236, 170, 190), 0.006), (0.655, (70, 45, 10, 230), 0.010)]:
        rr = r * k
        d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=col, width=max(2, int(r * wd)))

    # --- pocket ring: 38 pockets, 00 at top, 0 at bottom (both green), alternate red/black around
    r_in, r_out = r * 0.655, r * 0.893
    n = WHEEL_ORDER_N
    step = 360.0 / n
    gap = step * 0.10
    for i in range(n):
        a_mid = -90 + i * step  # 0 -> top
        if i == 0 or i == 19:
            col = POCKET_GREEN
            col_edge = (8, 106, 62)
        elif (i % 2 == 0) ^ (i > 19):
            col = RED
            col_edge = RED_DARK
        else:
            col = BLACK
            col_edge = (8, 8, 12)
        a0, a1 = a_mid - step / 2 + gap / 2, a_mid + step / 2 - gap / 2
        pts = [(c, c)]
        for k in range(9):
            a = math.radians(a0 + (a1 - a0) * k / 8)
            pts.append((c + r_out * math.cos(a), c + r_out * math.sin(a)))
        d.polygon(pts, fill=col + (255,))
        # inner darker facet (pocket wall) for depth
        pts2 = [(c, c)]
        for k in range(9):
            a = math.radians(a0 + (a1 - a0) * k / 8)
            pts2.append((c + r_in * math.cos(a), c + r_in * math.sin(a)))
        d.polygon(pts2, fill=col_edge + (255,))
        # thin gold frets between pockets
        a = math.radians(a_mid + step / 2)
        d.line([(c + r_in * math.cos(a), c + r_in * math.sin(a)), (c + r_out * math.cos(a), c + r_out * math.sin(a))],
               fill=(226, 176, 74, 235), width=max(2, int(r * 0.010)))

    # ring shading: darker near outer edge for depth
    ring_shade = Image.new("L", (W, W), 0)
    rsd = ImageDraw.Draw(ring_shade)
    rsd.ellipse((c - r_out, c - r_out, c + r_out, c + r_out), fill=255)
    rsd.ellipse((c - r_out * 0.78, c - r_out * 0.78, c + r_out * 0.78, c + r_out * 0.78), fill=0)
    base.paste(Image.new("RGBA", (W, W), (0, 0, 0, 70)), (0, 0), ring_shade.point(lambda v: int(v * 0.36)))

    # --- inner green disc
    r_in2 = r * 0.648
    d.ellipse((c - r_in2, c - r_in2, c + r_in2, c + r_in2), fill=(9, 52, 40, 255))
    # subtle inner radial gradient: draw few concentric ellipses
    for k in range(14):
        t = k / 13
        rr = r_in2 * (1 - t * 0.95)
        col = lerp((16, 84, 64), (7, 40, 31), t)
        d.ellipse((c - rr, c - rr, c + rr, c + rr), fill=col + (255,))
    # gold inner ring
    d.ellipse((c - r_in2, c - r_in2, c + r_in2, c + r_in2), outline=(226, 176, 74, 255), width=max(2, int(r * 0.014)))
    rr = r_in2 * 0.955
    d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=(140, 98, 34, 200), width=max(1, int(r * 0.006)))

    # --- ball resting in a pocket (upper right, ~ -28 deg)
    ang = math.radians(-34)
    bx, by = c + r * 0.775 * math.cos(ang), c + r * 0.775 * math.sin(ang)
    br = r * 0.050
    d.ellipse((bx - br * 1.1, by - br * 0.9, bx + br * 1.25, by + br * 1.35), fill=(0, 0, 0, 110))  # shadow
    d.ellipse((bx - br, by - br, bx + br, by + br), fill=(248, 242, 224, 255))
    d.ellipse((bx - br * 0.62, by - br * 0.62, bx + br * 0.28, by + br * 0.28), fill=(255, 255, 250, 255))
    d.arc((bx - br, by - br, bx + br, by + br), 20, 150, fill=(190, 180, 155, 255), width=max(1, int(br * 0.16)))

    layer.alpha_composite(base)
    # downsample
    out = layer.resize((W // S, W // S), Image.LANCZOS)
    canvas.alpha_composite(out, (int(cx - out.width / 2), int(cy - out.height / 2)))
    return out


def draw_center_monogram(canvas, cx, cy, R, big="00", small="CLUB"):
    """Gold '00' + 'CLUB' inside the wheel's inner disc (R = inner disc radius, px)."""
    fsize = int(R * 1.05)
    f_big = ImageFont.truetype(LIMELIGHT, fsize)
    m = text_mask(big, f_big, padding=10)
    target_w = R * 1.42
    scale = target_w / (m.width - 20)
    f_big = ImageFont.truetype(LIMELIGHT, int(fsize * scale))
    y_big = cy - R * 0.13 if small else cy
    paint_gradient_text(canvas, big, f_big, (cx, y_big), shadow=True, shadow_off=(0, int(R * 0.035)), shadow_alpha=200)
    if small:
        f_small = ImageFont.truetype(BC_SEMI, int(R * 0.25))
        m2 = tracked_text_mask(small, f_small, tracking=int(R * 0.12))
        x = int(cx - m2.width / 2); y = int(cy + R * 0.43 - m2.height / 2)
        paint_alpha(canvas, (240, 222, 178, 240), (x, y), m2)


def rounded_rect_mask(size, box, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, radius=radius, fill=255)
    return m


def make_icon_master(S=2):
    """1024x1024 master RGBA icon: gold-framed green felt + wheel + 00 CLUB."""
    W = 1024 * S
    bg = radial_gradient((W, W), (22, 98, 74), (4, 22, 17), cx=0.5, cy=0.42, radius=0.80, power=1.15).convert("RGBA")
    img = bg
    ov = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # felt weave hint: faint diagonal lines
    for i in range(-W, W, 8 * S):
        d.line([(i, 0), (i + W, W)], fill=(255, 255, 255, 9), width=1 * S)
    img.alpha_composite(ov)
    ov = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # gold double frame (table rail)
    b1 = 26 * S
    d.rounded_rectangle((b1, b1, W - b1, W - b1), radius=120 * S, outline=(226, 176, 74, 255), width=10 * S)
    b2 = 48 * S
    d.rounded_rectangle((b2, b2, W - b2, W - b2), radius=100 * S, outline=(140, 98, 34, 220), width=3 * S)
    img.alpha_composite(ov)
    # wheel
    draw_wheel(img, W / 2, W / 2, 420 * S)
    draw_center_monogram(img, W / 2, W / 2, 420 * S * 0.648)
    return img.resize((1024, 1024), Image.LANCZOS)


def make_icon_no_frame(S=1, size=1024):
    """Wheel-only emblem on transparent (splash / foreground)."""
    W = size * S
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    draw_wheel(img, W / 2, W / 2, W * 0.40)
    draw_center_monogram(img, W / 2, W / 2, W * 0.40 * 0.648)
    return img.resize((size, size), Image.LANCZOS)


def circle_mask(size, inset=0):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((inset, inset, size - inset, size - inset), fill=255)
    return m


def make_feature():
    W, H, S = 1024, 500, 2
    w, h = W * S, H * S
    img = radial_gradient((w, h), (20, 94, 70), (4, 20, 15), cx=0.76, cy=0.46, radius=0.95, power=1.05).convert("RGBA")
    cx, cy = int(w * 0.775), int(h * 0.50)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # light rays behind wheel
    for i in range(24):
        a0 = math.radians(i * 15 - 3.2)
        a1 = math.radians(i * 15 + 3.2)
        L = w * 1.2
        col = (255, 231, 163, 20 if i % 2 == 0 else 11)
        d.polygon([(cx, cy), (cx + L * math.cos(a0), cy + L * math.sin(a0)), (cx + L * math.cos(a1), cy + L * math.sin(a1))], fill=col)
    img.alpha_composite(ov)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # subtle diagonal felt weave
    for i in range(-w, w, 9 * S):
        d.line([(i, 0), (i + h, h)], fill=(255, 255, 255, 7), width=S)
    # soft dark panel behind the text for legibility
    for k in range(0, int(w * 0.62), S * 4):
        t = k / (w * 0.62)
        a = int(120 * (1 - t) ** 1.6)
        d.rectangle((k, 0, k + S * 4, h), fill=(3, 16, 12, a))
    img.alpha_composite(ov)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # gold frame
    b = 16 * S
    d.rounded_rectangle((b, b, w - b, h - b), radius=26 * S, outline=(226, 176, 74, 255), width=4 * S)
    b2 = 26 * S
    d.rounded_rectangle((b2, b2, w - b2, h - b2), radius=20 * S, outline=(140, 98, 34, 210), width=int(1.5 * S))
    img.alpha_composite(ov)

    # wheel on the right
    Rw = 190 * S
    draw_wheel(img, cx, cy, Rw)
    draw_center_monogram(img, cx, cy, Rw * 0.648)

    # text block on the left
    f_top = ImageFont.truetype(LIMELIGHT, 58 * S)
    f_club = ImageFont.truetype(LIMELIGHT, 104 * S)
    f_sub = ImageFont.truetype(BC_SEMI, 31 * S)
    f_tag = ImageFont.truetype(BC_MED, 25 * S)
    f_fine = ImageFont.truetype(BARLOW, 17 * S)

    x0 = 60 * S
    paint_gradient_text(img, "DOUBLE ZERO", f_top, (x0, 92 * S), anchor="la", shadow=True, shadow_off=(0, 4 * S), shadow_alpha=190)
    paint_gradient_text(img, "CLUB", f_club, (x0 - 4 * S, 146 * S), anchor="la", shadow=True, shadow_off=(0, 6 * S), shadow_alpha=190)

    # divider with diamond
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    dy = 286 * S
    d.line([(x0, dy), (x0 + 480 * S, dy)], fill=(226, 176, 74, 220), width=2 * S)
    d.polygon([(x0 + 6 * S, dy), (x0 + 14 * S, dy - 7 * S), (x0 + 22 * S, dy), (x0 + 14 * S, dy + 7 * S)], fill=(255, 231, 163, 255))
    img.alpha_composite(ov)

    sub = "AMERICAN ROULETTE  ·  SLOTS"
    m = tracked_text_mask(sub, f_sub, tracking=3 * S)
    paint_alpha(img, IVORY + (245,), (x0, 304 * S), m)
    tag = "FREE VIRTUAL CHIPS  ·  NO ADS  ·  OFFLINE"
    m2 = tracked_text_mask(tag, f_tag, tracking=2 * S)
    paint_alpha(img, GOLD_HI + (255,), (x0, 356 * S), m2)
    fine = "Virtual chips only. No real money gambling or prizes. 18+"
    m3 = text_mask(fine, f_fine)
    paint_alpha(img, (240, 228, 200, 230), (x0 - 8 * S + 2, 420 * S), m3)

    return img.resize((W, H), Image.LANCZOS)


def main():
    store = OUT / "store-kit" / "images"
    store.mkdir(parents=True, exist_ok=True)
    res = OUT / "app" / "src" / "main" / "res"

    master = make_icon_master(S=2)       # 1024 RGBA
    master_rgb = master.convert("RGBA")
    icon512 = master.resize((512, 512), Image.LANCZOS)
    icon512.save(store / "icon_512.png", optimize=True)
    print("store icon", icon512.size)

    feature = make_feature()
    feature.save(store / "feature_1024x500.png", optimize=True)
    print("feature", feature.size)

    # ---------- Android launcher icons
    densities = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}
    # adaptive background: green felt gradient
    bg_master = radial_gradient((1024, 1024), (22, 98, 74), (4, 22, 17), cx=0.5, cy=0.42, radius=0.80, power=1.15).convert("RGB")
    # adaptive foreground: wheel emblem within safe zone (66/108 of canvas) -> emblem diameter ~ 66% of canvas
    fg_master = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    draw_wheel(fg_master, 512, 512, 1024 * 0.315)
    draw_center_monogram(fg_master, 512, 512, 1024 * 0.315 * 0.648)

    # monochrome: white ring + 00 cutout silhouette
    mono_master = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    md = ImageDraw.Draw(mono_master)
    R = 1024 * 0.315
    md.ellipse((512 - R, 512 - R, 512 + R, 512 + R), outline=(255, 255, 255, 255), width=int(R * 0.16))
    f_big = ImageFont.truetype(LIMELIGHT, int(R * 1.22))
    m = text_mask("00", f_big)
    mono_master.paste(Image.new("RGBA", m.size, (255, 255, 255, 255)), (int(512 - m.width / 2), int(512 - m.height / 2)), m)

    for name, scale in densities.items():
        d = res / f"mipmap-{name}"
        d.mkdir(parents=True, exist_ok=True)
        legacy = int(round(48 * scale))
        ic = master.resize((legacy, legacy), Image.LANCZOS)
        ic.save(d / "ic_launcher.png", optimize=True)
        rnd = Image.new("RGBA", (legacy, legacy), (0, 0, 0, 0))
        rnd.paste(ic, (0, 0), circle_mask(legacy))
        rnd.save(d / "ic_launcher_round.png", optimize=True)

        adp = int(round(108 * scale))
        bg_master.resize((adp, adp), Image.LANCZOS).save(d / "ic_launcher_background.png", optimize=True)
        fg_master.resize((adp, adp), Image.LANCZOS).save(d / "ic_launcher_foreground.png", optimize=True)
        mono_master.resize((adp, adp), Image.LANCZOS).save(d / "ic_launcher_monochrome.png", optimize=True)
        print("mipmap", name, legacy, adp)

    # ---------- splash icon (Android 12+): 864x864 transparent, emblem centered
    splash = Image.new("RGBA", (864 * 2, 864 * 2), (0, 0, 0, 0))
    draw_wheel(splash, 864, 864, 864 * 0.34)
    draw_center_monogram(splash, 864, 864, 864 * 0.34 * 0.648)
    splash = splash.resize((864, 864), Image.LANCZOS)
    sd = res / "drawable-xxhdpi"
    sd.mkdir(parents=True, exist_ok=True)
    splash.save(sd / "splash_icon.png", optimize=True)
    print("splash", splash.size)


if __name__ == "__main__":
    main()
