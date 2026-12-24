#!/usr/bin/env python3
"""Draw the shopfront picture (600x800) for THE SECONDHAND MOON, No. 13.

A shop that sells spare moons and moonlight refills, so the building
itself is a giant golden crescent moon cradling a round teal shopfront
disk.  Drawn programmatically with PIL at 3x and downsampled; the
result is committed as shopfront.png and main.py copies it out.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFont

SS = 3
W, H = 600, 800

INK = (24, 20, 52)
SKY_TOP = (18, 20, 66)
SKY_BOT = (38, 92, 110)
GOLD = (250, 196, 74)
GOLD_L = (255, 224, 130)
GOLD_D = (214, 148, 44)
CREAM = (255, 243, 214)
TEAL = (20, 110, 116)
TEAL_D = (13, 74, 88)
TEAL_L = (44, 150, 148)
CORAL = (238, 96, 78)
CORAL_D = (196, 66, 58)
PLUM = (74, 56, 96)
PAVE = (96, 82, 116)
PAVE_D = (74, 62, 94)
GLOW = (255, 214, 120)

SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size * SS))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * SS, H * SS), SKY_TOP)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def box(self, x0, y0, x1, y1):
        return [x0 * SS, y0 * SS, x1 * SS, y1 * SS]

    def ellipse(self, cx, cy, rx, ry=None, **kw):
        ry = rx if ry is None else ry
        self.d.ellipse(self.box(cx - rx, cy - ry, cx + rx, cy + ry), **kw)

    def circle(self, cx, cy, r, **kw):
        self.ellipse(cx, cy, r, r, **kw)

    def line(self, pts, fill, width=3):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=fill,
                    width=int(width * SS), joint="curve")

    def poly(self, pts, **kw):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], **kw)

    def rrect(self, x0, y0, x1, y1, r, **kw):
        self.d.rounded_rectangle(self.box(x0, y0, x1, y1), radius=r * SS, **kw)

    def text(self, cx, cy, s, fnt, fill, tracking=0):
        if tracking:
            widths = [self.d.textlength(ch, font=fnt) for ch in s]
            total = sum(widths) + tracking * SS * (len(s) - 1)
            x = cx * SS - total / 2
            for ch, w in zip(s, widths):
                self.d.text((x, cy * SS), ch, font=fnt, fill=fill, anchor="lm")
                x += w + tracking * SS
        else:
            self.d.text((cx * SS, cy * SS), s, font=fnt, fill=fill, anchor="mm")

    def crescent(self, cx, cy, r, cut_dx, cut_dy, cut_r, fill, outline=None, ow=4):
        """A crescent: disk minus an offset disk, via a mask."""
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse(self.box(cx - r, cy - r, cx + r, cy + r), fill=fill + (255,))
        ld.ellipse(self.box(cx + cut_dx - cut_r, cy + cut_dy - cut_r,
                            cx + cut_dx + cut_r, cy + cut_dy + cut_r),
                   fill=(0, 0, 0, 0))
        # erase with destination-out style: rebuild mask
        mask = Image.new("L", self.img.size, 0)
        md = ImageDraw.Draw(mask)
        md.ellipse(self.box(cx - r, cy - r, cx + r, cy + r), fill=255)
        md.ellipse(self.box(cx + cut_dx - cut_r, cy + cut_dy - cut_r,
                            cx + cut_dx + cut_r, cy + cut_dy + cut_r), fill=0)
        solid = Image.new("RGBA", self.img.size, fill + (255,))
        self.img.paste(solid, (0, 0), mask)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        if outline:
            self.d.arc(self.box(cx - r, cy - r, cx + r, cy + r),
                       start=55, end=305, fill=outline, width=int(ow * SS))


def star(c, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 2 + i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rad * math.cos(ang), cy - rad * math.sin(ang)))
    c.poly(pts, fill=fill)


def jar(c, cx, base_y, w, h, moon_r):
    """Glass jar on the pavement holding a glowing spare moon."""
    c.rrect(cx - w / 2, base_y - h, cx + w / 2, base_y, 10,
            fill=(190, 230, 235, 90), outline=(220, 245, 248), width=int(3 * SS))
    c.rrect(cx - w / 2 - 3, base_y - h - 12, cx + w / 2 + 3, base_y - h + 2, 5,
            fill=CORAL_D, outline=INK, width=int(2.5 * SS))
    c.crescent(cx + 2, base_y - h / 2 + 4, moon_r, moon_r * 0.55, -moon_r * 0.25,
               moon_r * 0.82, GLOW)
    star(c, cx - w / 4, base_y - h + 22, 7, CREAM)


def draw():
    c = Canvas()
    d = c.d
    # --- sky gradient ---
    for y in range(H * SS):
        t = y / (H * SS)
        d.line([(0, y), (W * SS, y)], fill=lerp(SKY_TOP, SKY_BOT, min(t * 1.25, 1)))
    # --- stars ---
    rng = random.Random(13)
    for _ in range(110):
        x, y = rng.uniform(8, 592), rng.uniform(8, 640)
        r = rng.uniform(1.2, 2.6)
        c.circle(x, y, r, fill=(255, 246, 210, rng.randint(120, 255)))
    for x, y, r in [(52, 96, 13), (548, 70, 11), (70, 300, 10), (556, 250, 13),
                    (520, 430, 9), (44, 470, 9)]:
        star(c, x, y, r, (255, 230, 150))

    # --- pavement ---
    c.d.rectangle(c.box(0, 656, W, H), fill=PAVE)
    c.d.rectangle(c.box(0, 656, W, 672), fill=PLUM)
    for i, y in enumerate([700, 736, 772]):
        c.line([(0, y), (W, y)], PAVE_D, 3)
    for x in range(-2, 9):
        c.line([(300 + (x - 3) * 46, 672), (300 + (x - 3) * 118, 800)], PAVE_D, 3)
    # pool of moonlight on the pavement
    c.ellipse(300, 712, 235, 42, fill=(255, 220, 140, 60))

    # --- the crescent-moon building ---
    c.ellipse(292, 676, 210, 26, fill=(20, 16, 44, 110))  # shadow
    c.crescent(288, 392, 252, 108, -52, 208, GOLD)
    # shading + craters clipped roughly to the thick left limb
    c.crescent(288, 392, 252, 122, -52, 208, GOLD_L)
    c.crescent(288, 392, 238, 104, -50, 200, GOLD)
    for x, y, r in [(108, 300, 20), (88, 420, 15), (140, 512, 17), (196, 206, 12)]:
        c.circle(x, y, r, fill=(232, 168, 66))
        c.circle(x - r * 0.25, y - r * 0.25, r * 0.72, fill=(240, 182, 82))
    c.d.arc(c.box(288 - 252, 392 - 252, 288 + 252, 392 + 252),
            start=58, end=302, fill=INK, width=int(5 * SS))

    # --- round shopfront disk cradled in the crescent ---
    c.circle(368, 448, 158, fill=TEAL, outline=INK, width=int(5 * SS))
    c.circle(368, 448, 158, outline=GOLD, width=int(3 * SS))
    c.d.arc(c.box(368 - 140, 448 - 140, 368 + 140, 448 + 140),
            start=0, end=360, fill=(255, 255, 255, 40), width=int(10 * SS))
    # moon-phase frieze along the top of the disk
    for i in range(7):
        ang = math.radians(172 - i * 24)
        x, y = 368 + 120 * math.cos(ang), 448 - 120 * math.sin(ang) - 4
        c.circle(x, y, 15, fill=TEAL_D, outline=GOLD_L, width=int(2 * SS))
        if i == 3:
            c.circle(x, y, 10, fill=GLOW)
        elif i in (2, 4):
            c.crescent(x, y, 10, 5 if i == 2 else -5, 0, 8, GLOW)
        elif i in (1, 5):
            c.crescent(x, y, 10, 8 if i == 1 else -8, 0, 9, GLOW)

    # attic porthole: tonight's full moon, in stock
    c.circle(368, 378, 31, fill=GLOW, outline=INK, width=int(5 * SS))
    c.circle(368, 378, 31, outline=CORAL, width=int(3 * SS))
    c.circle(360, 370, 6, fill=(240, 196, 104))
    c.circle(378, 388, 4.5, fill=(240, 196, 104))
    star(c, 386, 362, 7, CORAL)

    # --- glowing windows with moons in jars inside ---
    for wx in (282, 454):
        c.circle(wx, 452, 44, fill=GLOW, outline=INK, width=int(5 * SS))
        c.circle(wx, 452, 44, outline=CORAL, width=int(3 * SS))
        c.line([(wx - 34, 478), (wx + 34, 478)], CORAL_D, 4)  # shelf
        c.crescent(wx - 12, 448, 19, 10, -5, 15, (255, 176, 66))
        c.circle(wx + 20, 458, 11, fill=(255, 240, 200), outline=GOLD_D,
                 width=int(2 * SS))
        star(c, wx + 24, 428, 8, CORAL)
        c.line([(wx, 408), (wx, 496)], (214, 148, 44, 160), 3)

    # --- arched door, centre ---
    c.rrect(330, 478, 406, 644, 38, fill=CORAL, outline=INK, width=int(5 * SS))
    c.rrect(342, 490, 394, 644, 28, fill=CORAL_D)
    c.circle(368, 532, 27, fill=GLOW, outline=INK, width=int(4 * SS))
    c.crescent(368, 532, 17, 9, -4, 13, (255, 176, 66))
    c.d.rectangle(c.box(330, 604, 406, 644), fill=CORAL)
    c.d.rectangle(c.box(342, 604, 394, 644), fill=CORAL_D)
    c.line([(330, 604), (330, 644)], INK, 5)
    c.line([(406, 604), (406, 644)], INK, 5)
    c.line([(330, 644), (406, 644)], INK, 5)
    c.circle(392, 588, 6, fill=GOLD_L, outline=INK, width=int(2 * SS))
    # step
    c.rrect(318, 640, 418, 658, 6, fill=PLUM, outline=INK, width=int(3 * SS))

    # --- number plaque at the door ---
    c.circle(452, 552, 43, fill=CREAM, outline=INK, width=int(5 * SS))
    c.circle(452, 552, 43, outline=GOLD_D, width=int(3 * SS))
    c.text(452, 532, "No", font(SANS, 19), CORAL_D)
    c.text(452, 568, "13", font(SERIF, 40), INK)

    # --- scalloped awning over the door ---
    for i in range(5):
        x = 326 + i * 18
        c.d.pieslice(c.box(x, 450, x + 22, 490), start=0, end=180,
                     fill=CORAL if i % 2 == 0 else CREAM, outline=INK,
                     width=int(2.5 * SS))
    c.rrect(322, 442, 414, 460, 8, fill=TEAL_D, outline=INK, width=int(3 * SS))

    # --- hanging sign between the crescent tips ---
    c.line([(470, 168), (428, 96)], INK, 4)
    c.line([(150, 210), (172, 96)], INK, 4)
    c.rrect(78, 58, 522, 196, 26, fill=(22, 24, 70), outline=GOLD,
            width=int(5 * SS))
    c.rrect(90, 70, 510, 184, 20, outline=(250, 196, 74, 130), width=int(2 * SS))
    c.crescent(116, 96, 16, 8, -4, 12, GOLD)
    c.crescent(484, 96, 16, -8, -4, 12, GOLD)
    c.text(300, 98, "THE SECONDHAND", font(SANS, 31), GOLD_L, tracking=2)
    c.text(300, 150, "MOON", font(SERIF, 66), CREAM, tracking=14)

    # --- string lights from sign to disk ---
    for (x0, y0, x1, y1, sag, bow) in [(92, 196, 250, 330, 46, -18),
                                        (508, 196, 500, 336, 30, 42)]:
        pts = []
        for i in range(21):
            t = i / 20
            pts.append((x0 + (x1 - x0) * t + bow * math.sin(math.pi * t),
                        y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)))
        c.line(pts, (255, 240, 200, 170), 2)
        for i in range(1, 8):
            t = i / 8
            x = x0 + (x1 - x0) * t + bow * math.sin(math.pi * t)
            y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            c.circle(x, y + 7, 6, fill=GLOW, outline=GOLD_D, width=int(1.5 * SS))

    # --- merchandise on the pavement ---
    jar(c, 108, 724, 58, 86, 19)
    jar(c, 176, 738, 46, 64, 14)
    # crate of spare crescents, right
    c.rrect(452, 668, 548, 736, 8, fill=(150, 96, 58), outline=INK,
            width=int(4 * SS))
    for y in (690, 712):
        c.line([(452, y), (548, y)], (116, 70, 40), 4)
    c.crescent(482, 656, 30, 15, -7, 24, GOLD_L)
    c.crescent(522, 650, 24, 12, -6, 19, GOLD)
    star(c, 500, 622, 11, GLOW)
    # ladder leaning on the crescent, bucket of starlight
    c.line([(196, 736), (150, 520)], (240, 226, 200), 7)
    c.line([(238, 736), (192, 520)], (240, 226, 200), 7)
    for i in range(6):
        t = i / 5
        c.line([(196 - 46 * t, 716 - 176 * t), (238 - 46 * t, 716 - 176 * t)],
               (240, 226, 200), 5)
    c.poly([(146, 500), (196, 500), (188, 536), (154, 536)], fill=TEAL_L,
           outline=INK, width=int(3 * SS))
    star(c, 171, 492, 12, GLOW)
    star(c, 158, 508, 8, CREAM)

    # --- tiny robot shopkeeper holding a spare moon ---
    rx, ry = 262, 640
    c.rrect(rx - 17, ry - 52, rx + 17, ry - 8, 10, fill=(210, 226, 232),
            outline=INK, width=int(3.5 * SS))          # body
    c.rrect(rx - 20, ry - 92, rx + 20, ry - 54, 12, fill=(232, 244, 246),
            outline=INK, width=int(3.5 * SS))          # head
    c.circle(rx - 8, ry - 74, 4.5, fill=INK)
    c.circle(rx + 8, ry - 74, 4.5, fill=INK)
    c.d.arc(c.box(rx - 8, ry - 72, rx + 8, ry - 58), start=15, end=165,
            fill=INK, width=int(2.5 * SS))
    c.line([(rx, ry - 92), (rx, ry - 106)], INK, 3)
    star(c, rx, ry - 112, 8, GOLD)
    c.circle(rx, ry - 32, 8, fill=CORAL, outline=INK, width=int(2 * SS))
    c.line([(rx + 17, ry - 44), (rx + 38, ry - 58)], INK, 6)   # arm up
    c.crescent(rx + 52, ry - 70, 17, 8, -4, 13, GOLD_L)
    c.line([(rx - 17, ry - 44), (rx - 30, ry - 22)], INK, 6)
    c.rrect(rx - 16, ry - 8, rx - 3, ry + 4, 4, fill=INK)
    c.rrect(rx + 3, ry - 8, rx + 16, ry + 4, 4, fill=INK)

    # tagline board on the pavement edge
    c.rrect(112, 748, 488, 786, 10, fill=(22, 24, 70), outline=GOLD,
            width=int(3 * SS))
    c.text(300, 768, "SPARE MOONS · MOONLIGHT REFILLS", font(SANS, 19),
           GOLD_L, tracking=1)

    img = c.img.resize((W, H), Image.LANCZOS)
    img.save("shopfront.png", optimize=True)
    print("wrote shopfront.png", img.size)


if __name__ == "__main__":
    draw()
