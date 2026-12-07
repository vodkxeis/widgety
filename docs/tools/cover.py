"""Draws the cover of the documentation, docs/images/cover.png, in the style of the site.

The scene is drawn in "art pixels" on a small canvas and then enlarged without smoothing,
like the pixel art of the site. Run it from the root of the project:

    python docs/tools/cover.py
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'apps/web/public/art'
OUT = ROOT / 'docs/images/cover.png'

AUTHOR = 'Francesco Giovanni Pasqual'
STUDENT_ID = 'Student ID 901476'
DATE = 'December 2026'

# palette of the site (apps/web/src/styles.scss)
BLACK = (5, 1, 3)
RED = (255, 31, 61)
REDHOT = (255, 77, 100)
REDDIM = (138, 15, 34)
REDDEEP = (61, 6, 16)
PINK = (255, 217, 222)
MUTED = (194, 122, 133)
SUNTOP = (255, 107, 125)
SUNBOT = (122, 10, 31)
GROUND = (26, 3, 9)

W, H = 420, 594          # A4 proportions, in art pixels
SCALE = 6                # final size 2520 x 3564
HORIZON = 318
random.seed(7)


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def font(size, bold=False):
    # MS Gothic contains real bitmap glyphs at small sizes, so it looks like a pixel font,
    # and it also has the Japanese characters
    f = ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc', size)
    return f


img = Image.new('RGB', (W, H), BLACK)
d = ImageDraw.Draw(img)
d.fontmode = '1'          # no anti-aliasing: hard pixels

# ---------- sky: black, warming towards the horizon ----------
for y in range(HORIZON):
    t = max(0.0, (y - 120) / (HORIZON - 120))
    d.line([(0, y), (W, y)], fill=mix(BLACK, (60, 4, 18), t ** 1.6))

# stars
for _ in range(170):
    x, y = random.randrange(W), random.randrange(HORIZON - 40)
    c = random.choice([PINK, MUTED, REDHOT, (90, 30, 40), (90, 30, 40)])
    d.point((x, y), fill=c)
for _ in range(10):
    x, y = random.randrange(10, W - 10), random.randrange(10, HORIZON - 80)
    d.point([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=PINK)

# ---------- sun: gradient, scanlines and black bands in the lower half ----------
CX, CY, R = 210, 276, 100
for y in range(CY - R, HORIZON):
    dy = y - CY
    if abs(dy) > R:
        continue
    half = int((R * R - dy * dy) ** 0.5)
    t = (y - (CY - R)) / (2 * R)
    c = mix(SUNTOP, RED, min(1, t * 1.6)) if t < 0.6 else mix(RED, SUNBOT, (t - 0.6) / 0.4)
    if y % 3 == 2:                       # fine scanlines, as on the site
        c = mix(c, BLACK, 0.18)
    d.line([(CX - half, y), (CX + half, y)], fill=c)
# bands that grow towards the horizon
y, h = CY + 8, 2
while y < HORIZON:
    d.rectangle([CX - R - 2, y, CX + R + 2, y + h - 1], fill=mix(BLACK, (60, 4, 18), 0.8))
    y += h + 9 - min(6, h)
    h += 2

# ---------- city skyline on the horizon ----------
x = 0
while x < W:
    bw = random.randint(8, 22)
    bh = random.randint(8, 34) if abs(x - CX) > 70 else random.randint(6, 46)
    top = HORIZON - bh
    shade = random.choice([(22, 3, 8), (30, 4, 11), (40, 5, 14)])
    d.rectangle([x, top, x + bw - 1, HORIZON - 1], fill=shade)
    for wy in range(top + 3, HORIZON - 2, 4):
        for wx in range(x + 2, x + bw - 2, 3):
            if random.random() < 0.22:
                d.point((wx, wy), fill=random.choice([REDDIM, RED, REDHOT]))
    x += bw + random.randint(0, 3)

# red mist over the city (the same image as the site)
mist = Image.open(ART / 'mist-back.png').convert('RGBA')
mist = mist.resize((W, int(mist.height * W / mist.width)), Image.NEAREST)
img.paste(mist, (0, HORIZON - mist.height + 34), mist)
d = ImageDraw.Draw(img)
d.fontmode = '1'

# ---------- ground and perspective grid ----------
for y in range(HORIZON, H):
    t = (y - HORIZON) / (H - HORIZON)
    d.line([(0, y), (W, y)], fill=mix((48, 5, 16), GROUND, min(1, t * 2.5)))
# vertical lines: evenly spaced along the whole horizon and evenly spaced (wider) at the bottom,
# like a floor that goes on beyond both sides of the page
TOP_GAP, BOTTOM_GAP = 14, 56
n = W // 2 // TOP_GAP + 1
for k in range(-n, n + 1):
    d.line([(CX + k * TOP_GAP, HORIZON), (CX + k * BOTTOM_GAP, H)], fill=mix(REDDIM, RED, 0.35))
gap, yy = 2.0, HORIZON + 2.0
while yy < H:
    t = (yy - HORIZON) / (H - HORIZON)
    d.line([(0, int(yy)), (W, int(yy))], fill=mix(REDDIM, RED, 0.2 + 0.5 * t))
    yy += gap
    gap *= 1.32
d.line([(0, HORIZON), (W, HORIZON)], fill=REDHOT)
d.line([(0, HORIZON + 1), (W, HORIZON + 1)], fill=RED)

# ---------- the girl of the site, sitting on the grid ----------
girl = Image.open(ART / 'sfondo.png').convert('RGBA')
img.paste(girl, ((W - girl.width) // 2, H - girl.height), girl)   # centred
d = ImageDraw.Draw(img)
d.fontmode = '1'

# ---------- vertical Japanese text on the right, as on the site ----------
jp = font(16)
for i, ch in enumerate('ウィジェッティ'):
    d.text((W - 22, 24 + i * 18), ch, font=jp, fill=(80, 8, 24))

# ---------- title ----------
def big_text(text, size, scale, cx, y, fill, shadow):
    """Pixel text enlarged by an integer factor, with an offset red shadow."""
    f = font(size)
    l, t, r, b = f.getbbox(text)
    small = Image.new('L', (r - l + 2, b - t + 2), 0)
    sd = ImageDraw.Draw(small)
    sd.fontmode = '1'
    sd.text((1 - l, 1 - t), text, font=f, fill=255)
    # thicken the strokes by one pixel, for a bold pixel font
    bold = small.copy()
    bold.paste(255, (1, 0), small)
    big = bold.resize((bold.width * scale, bold.height * scale), Image.NEAREST)
    x = cx - big.width // 2
    img.paste(Image.new('RGB', big.size, shadow), (x + scale, y + scale), big)
    img.paste(Image.new('RGB', big.size, fill), (x, y), big)
    return big.height


big_text('WIDGETY', 16, 4, W // 2, 34, PINK, RED)
jpf = font(12)
s = 'ウ ィ ジ ェ ッ テ ィ'
d.text((W // 2 - d.textlength(s, font=jpf) // 2, 104), s, font=jpf, fill=RED)

f12 = font(12)
for i, line in enumerate(['A personal dashboard of small,', 'independent plugins']):
    d.text((W // 2 - d.textlength(line, font=f12) // 2, 122 + i * 15), line, font=f12, fill=PINK)


def window(x, y, w, h, title, lines):
    """A window in the style of the site, with a red title bar and three squares."""
    d.rectangle([x, y, x + w, y + h], fill=(20, 2, 7), outline=RED)
    d.rectangle([x, y, x + w, y + 12], fill=RED)
    f = font(10)
    d.text((x + 4, y + 1), title, font=f, fill=BLACK)
    for i in range(3):
        d.rectangle([x + w - 22 + i * 6, y + 4, x + w - 19 + i * 6, y + 7], fill=BLACK)
    for i, (text, colour, size) in enumerate(lines):
        ff = font(size)
        d.text((x + 8, y + 18 + sum(l[2] + 5 for l in lines[:i])), text, font=ff, fill=colour)


# 'PROJECT DOCUMENTATION' on a red bar, centred under the subtitle
label = 'PROJECT DOCUMENTATION'
lw = d.textlength(label, font=f12)
d.rectangle([W // 2 - lw // 2 - 8, 158, W // 2 + lw // 2 + 8, 174], fill=RED)
d.text((W // 2 - lw // 2, 160), label, font=f12, fill=BLACK)
window(26, 420, 200, 70, 'AUTHOR.EXE',
       [(AUTHOR, PINK, 12), (STUDENT_ID, MUTED, 12), (DATE, REDDIM, 10)])

# ---------- enlarge, then add CRT scanlines ----------
out = img.resize((W * SCALE, H * SCALE), Image.NEAREST)
px = out.load()
dark = Image.new('RGB', (out.width, 1), (0, 0, 0))
for y in range(SCALE - 1, out.height, SCALE):
    row = out.crop((0, y, out.width, y + 1))
    out.paste(Image.blend(row, dark, 0.35), (0, y))
OUT.parent.mkdir(parents=True, exist_ok=True)
out.save(OUT, optimize=True)
print('saved', OUT, out.size)
