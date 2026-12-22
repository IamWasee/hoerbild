"""Erzeugt Icon (icon.png, icon.ico) und Startbild (splash.png) für Hörbild.
Aufruf: python assets/make_assets.py  (nur nötig, wenn das Design geändert wird)"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HIER = Path(__file__).parent
BG = (14, 14, 16)
PANEL = (22, 22, 26)
ACCENT = (255, 107, 74)
MINT = (127, 209, 185)
FG = (232, 230, 225)
MUTED = (138, 136, 147)


def font(size, bold=True):
    for name in (("segoeuib.ttf" if bold else "segoeui.ttf"), "arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def farbverlauf(t):
    """Akzent (unten) → Mint (oben)."""
    return tuple(int(ACCENT[i] + (MINT[i] - ACCENT[i]) * t) for i in range(3))


# --------------------------------------------------------------------- Icon
def icon(size=1024):
    s = size
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.22), fill=BG + (255,))
    # Ohr-/Schall-Bögen links
    cx, cy = int(s * 0.20), int(s * 0.50)
    for i, r in enumerate((0.08, 0.15, 0.22)):
        rr = int(s * r)
        w = int(s * 0.045)
        a = 255 - i * 55
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], start=-55, end=55,
              fill=ACCENT + (a,), width=w)
    d.ellipse([cx - s * 0.035, cy - s * 0.035, cx + s * 0.035, cy + s * 0.035], fill=ACCENT + (255,))
    # Spektrum-Balken rechts
    n = 6
    x0, x1 = s * 0.50, s * 0.86
    bw = (x1 - x0) / n * 0.62
    hoehen = [0.30, 0.52, 0.40, 0.62, 0.36, 0.22]
    for i, h in enumerate(hoehen):
        x = x0 + i * (x1 - x0) / n
        top = cy - s * h / 2
        bot = cy + s * h / 2
        d.rounded_rectangle([x, top, x + bw, bot], radius=int(bw / 2),
                            fill=farbverlauf(i / (n - 1)) + (255,))
    return img


big = icon(1024)
big.resize((512, 512), Image.LANCZOS).save(HIER / "icon.png")
big.save(HIER / "icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

# ------------------------------------------------------------------- Splash
W, H = 760, 440
sc = 2  # Supersampling
sp = Image.new("RGB", (W * sc, H * sc), BG)
d = ImageDraw.Draw(sp)

# weiches Leuchten unten rechts
glow = Image.new("RGB", sp.size, BG)
gd = ImageDraw.Draw(glow)
gd.ellipse([W * sc * 0.55, H * sc * 0.55, W * sc * 1.15, H * sc * 1.3], fill=(70, 32, 24))
glow = glow.filter(ImageFilter.GaussianBlur(220))
sp = Image.blend(sp, glow, 0.9)
d = ImageDraw.Draw(sp)

# Spektrogramm-artige Balken am unteren Rand
balken = 64
for i in range(balken):
    x = (40 + i * (W - 80) / balken) * sc
    t = i / balken
    h = (0.25 + 0.75 * abs(math.sin(i * 0.37) * math.cos(i * 0.11 + 1))) * 78 * sc
    w = (W - 80) / balken * 0.55 * sc
    y1 = (H - 54) * sc
    d.rounded_rectangle([x, y1 - h, x + w, y1], radius=int(w / 2), fill=farbverlauf(t))

# Icon klein
ic = icon(1024).resize((92 * sc, 92 * sc), Image.LANCZOS)
sp.paste(ic, (52 * sc, 50 * sc), ic)

d.text((52 * sc, 150 * sc), "Hörbild", font=font(88 * sc), fill=FG)
d.text((56 * sc, 252 * sc), "Audio, Gesang und Text so analysieren, wie der Mensch hört",
       font=font(17 * sc, bold=False), fill=MUTED)
d.text((W * sc - 52 * sc, 62 * sc), "v2.0", font=font(14 * sc, bold=False), fill=MUTED, anchor="ra")
d.line([(40 * sc, (H - 40) * sc), ((W - 40) * sc, (H - 40) * sc)], fill=(42, 42, 48), width=sc)

sp = sp.resize((W, H), Image.LANCZOS)
sp.save(HIER / "splash.png")
print("ok")
