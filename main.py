#!/usr/bin/env python3
"""Night Shift Operator: On Duty at 03:00.

Draws one original retro-futuristic mission patch: a sleepy autonomous
robot operator with a headset and coffee, seated at a chunky vintage
control panel whose clock reads 03:00. Deterministic, PIL only.
Writes a 1024x1024 PNG to /output/entry.png.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

SS = 3  # supersampling factor, downscaled at the end for smooth edges
W = 1024

NAVY = (7, 20, 43)
SKY = (18, 54, 94)
SKY2 = (16, 74, 104)
TEAL = (18, 128, 128)
TEAL_D = (10, 84, 92)
CREAM = (244, 233, 208)
PAPER = (250, 243, 222)
ORANGE = (232, 106, 44)
ORANGE_D = (190, 74, 28)
RED = (205, 52, 44)
YELLOW = (245, 184, 64)
INK = (16, 28, 48)
SLATE = (30, 48, 72)
MINT = (126, 231, 183)


def s(v):
    return v * SS


def box(x0, y0, x1, y1):
    return [s(x0), s(y0), s(x1), s(y1)]


def pts(coords):
    return [(s(x), s(y)) for x, y in coords]


def font(size, bold=True, mono=False):
    names = []
    if mono:
        names = ["DejaVuSansMono-Bold.ttf", "DejaVuSansMono.ttf"]
    elif bold:
        names = ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]
    else:
        names = ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"]
    for base in ("/usr/share/fonts/truetype/dejavu/",
                 "/usr/share/fonts/truetype/liberation/",
                 "/usr/share/fonts/"):
        for name in names:
            path = base + name
            if os.path.exists(path):
                return ImageFont.truetype(path, s(size))
    return ImageFont.load_default()


def text_center(d, cx, cy, txt, fnt, fill, spacing=0):
    """Draw text centered at (cx, cy), optional extra letter spacing."""
    if spacing == 0:
        d.text((s(cx), s(cy)), txt, font=fnt, fill=fill, anchor="mm")
        return
    widths = []
    for ch in txt:
        bb = d.textbbox((0, 0), ch, font=fnt)
        widths.append(bb[2] - bb[0])
    total = sum(widths) + s(spacing) * (len(txt) - 1)
    x = s(cx) - total / 2
    for ch, w in zip(txt, widths):
        d.text((x, s(cy)), ch, font=fnt, fill=fill, anchor="lm")
        x += w + s(spacing)


def star(d, cx, cy, r, fill):
    d.polygon(pts([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
                   (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
                   (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
                   (cx - r, cy), (cx - r * 0.28, cy - r * 0.28)]), fill=fill)


def gauge(d, cx, cy, r, angle_deg):
    d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=CREAM,
              outline=INK, width=s(5))
    for a in range(-120, 121, 40):
        rad = math.radians(a - 90)
        d.line(pts([(cx + (r - 12) * math.cos(rad), cy + (r - 12) * math.sin(rad)),
                    (cx + (r - 4) * math.cos(rad), cy + (r - 4) * math.sin(rad))]),
               fill=INK, width=s(4))
    rad = math.radians(angle_deg - 90)
    d.line(pts([(cx, cy), (cx + (r - 14) * math.cos(rad),
                           cy + (r - 14) * math.sin(rad))]),
           fill=RED, width=s(6))
    d.ellipse(box(cx - 7, cy - 7, cx + 7, cy + 7), fill=INK)


def draw_scene(d):
    # --- sky inside the patch: flat retro bands ---
    d.rectangle(box(0, 0, W, W), fill=SKY)
    d.rectangle(box(0, 430, W, 560), fill=SKY2)
    d.rectangle(box(0, 560, W, 640), fill=TEAL_D)
    d.rectangle(box(0, 640, W, 700), fill=ORANGE_D)
    d.rectangle(box(0, 700, W, W), fill=NAVY)

    # stars + crescent moon (top right, clear of the title)
    for cx, cy, r in [(180, 300, 13), (250, 420, 9), (150, 500, 10),
                      (790, 420, 10), (860, 520, 13), (700, 300, 8),
                      (320, 250, 8), (880, 330, 8)]:
        star(d, cx, cy, r, CREAM)
    d.ellipse(box(724, 226, 806, 308), fill=YELLOW)
    d.ellipse(box(754, 212, 830, 294), fill=SKY)

    # --- title (sized to fit inside the patch circle) ---
    text_center(d, 512, 192, "NIGHT SHIFT", font(58), CREAM, spacing=2)
    text_center(d, 512, 250, "OPERATOR", font(34), YELLOW, spacing=12)

    # --- robot body (uniform) behind the panel ---
    d.polygon(pts([(352, 640), (672, 640), (716, 786), (308, 786)]),
              fill=TEAL, outline=INK, width=s(7))
    d.polygon(pts([(452, 640), (572, 640), (512, 730)]), fill=CREAM,
              outline=INK, width=s(5))
    star(d, 620, 700, 24, YELLOW)  # chest badge
    d.ellipse(box(386, 682, 430, 726), fill=ORANGE, outline=INK, width=s(5))

    # arms: left holds coffee, right rests toward the lever
    d.line(pts([(360, 690), (272, 724)]), fill=TEAL, width=s(52))
    d.line(pts([(664, 690), (742, 728)]), fill=TEAL, width=s(52))

    # coffee mug (the real night-shift fuel)
    for x0 in (212, 246):  # steam curls
        d.arc(box(x0, 548, x0 + 34, 608), start=300, end=140,
              fill=CREAM, width=s(7))
    d.rounded_rectangle(box(196, 616, 300, 716), radius=s(14),
                        fill=RED, outline=INK, width=s(6))
    d.arc(box(282, 634, 340, 700), start=270, end=90, fill=INK, width=s(13))
    d.arc(box(282, 634, 340, 700), start=270, end=90, fill=RED, width=s(7))
    star(d, 248, 666, 22, CREAM)
    d.ellipse(box(238, 692, 292, 740), fill=CREAM, outline=INK, width=s(5))

    # --- head ---
    # ear dials
    for cx in (322, 702):
        d.ellipse(box(cx - 42, 448, cx + 42, 532), fill=ORANGE,
                  outline=INK, width=s(6))
        d.ellipse(box(cx - 18, 472, cx + 18, 508), fill=CREAM,
                  outline=INK, width=s(4))
    d.rounded_rectangle(box(348, 322, 676, 648), radius=s(72),
                        fill=PAPER, outline=INK, width=s(8))
    # headset band over the top
    d.arc(box(340, 286, 684, 560), start=180, end=360, fill=INK, width=s(30))
    d.arc(box(340, 286, 684, 560), start=180, end=360, fill=ORANGE, width=s(18))
    # face screen
    d.rounded_rectangle(box(396, 392, 628, 584), radius=s(48),
                        fill=NAVY, outline=INK, width=s(5))
    # sleepy half-lidded eyes
    for cx in (462, 562):
        d.ellipse(box(cx - 34, 446, cx + 34, 514), fill=MINT)
        d.rectangle(box(cx - 36, 442, cx + 36, 482), fill=NAVY)
        d.line(pts([(cx - 36, 482), (cx + 36, 482)]), fill=MINT, width=s(7))
        d.arc(box(cx - 30, 492, cx + 30, 536), start=20, end=160,
              fill=TEAL, width=s(5))  # eyebag
    # small flat mouth + mic boom
    d.line(pts([(486, 552), (538, 552)]), fill=MINT, width=s(9))
    d.line(pts([(676, 520), (612, 566), (556, 560)]), fill=INK, width=s(11))
    d.ellipse(box(536, 542, 572, 578), fill=ORANGE, outline=INK, width=s(4))
    # cheek bolts
    for cx in (382, 642):
        d.ellipse(box(cx - 10, 560, cx + 10, 580), fill=YELLOW,
                  outline=INK, width=s(3))

    # --- vintage control panel desk ---
    d.polygon(pts([(176, 762), (848, 762), (922, 1024), (102, 1024)]),
              fill=SLATE, outline=INK, width=s(7))
    d.line(pts([(176, 762), (848, 762)]), fill=CREAM, width=s(8))
    gauge(d, 296, 824, 44, -55)
    gauge(d, 716, 824, 44, 70)
    # central clock display: the joke and the brief in one
    d.rounded_rectangle(box(388, 782, 624, 866), radius=s(16),
                        fill=(5, 12, 24), outline=MINT, width=s(5))
    text_center(d, 506, 826, "03:00", font(72, mono=True), MINT)
    # chunky buttons under the clock
    for i, col in enumerate([RED, YELLOW, TEAL, ORANGE]):
        cx = 428 + i * 54
        d.ellipse(box(cx - 15, 874, cx + 15, 904), fill=col,
                  outline=INK, width=s(4))
    d.ellipse(box(714, 704, 770, 756), fill=CREAM, outline=INK, width=s(5))
    for i, col in enumerate([MINT, YELLOW, RED]):
        cy = 796 + i * 40
        d.ellipse(box(228, cy - 10, 248, cy + 10), fill=col,
                  outline=INK, width=s(3))
        d.ellipse(box(776, cy - 10, 796, cy + 10), fill=col,
                  outline=INK, width=s(3))


def main():
    img = Image.new("RGB", (s(W), s(W)), NAVY)
    d = ImageDraw.Draw(img)
    # faint stars outside the patch
    for cx, cy, r in [(70, 90, 10), (950, 70, 12), (60, 930, 11),
                      (960, 940, 10), (110, 480, 8), (920, 500, 8)]:
        star(d, cx, cy, r, TEAL)
    # patch rings
    d.ellipse(box(42, 42, 982, 982), fill=CREAM)
    d.ellipse(box(66, 66, 958, 958), fill=ORANGE)
    d.ellipse(box(92, 92, 932, 932), fill=NAVY)
    # stitching dashes on the orange ring
    for a in range(0, 360, 9):
        rad = math.radians(a)
        x0, y0 = 512 + 438 * math.cos(rad), 512 + 438 * math.sin(rad)
        x1, y1 = 512 + 452 * math.cos(rad), 512 + 452 * math.sin(rad)
        d.line(pts([(x0, y0), (x1, y1)]), fill=CREAM, width=s(5))
    # scene clipped to the inner circle
    scene = Image.new("RGB", (s(W), s(W)), SKY)
    draw_scene(ImageDraw.Draw(scene))
    mask = Image.new("L", (s(W), s(W)), 0)
    ImageDraw.Draw(mask).ellipse(box(104, 104, 920, 920), fill=255)
    img.paste(scene, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.ellipse(box(104, 104, 920, 920), outline=INK, width=s(6))
    # ON DUTY ribbon across the bottom of the patch
    d.polygon(pts([(252, 918), (772, 918), (772, 1000), (252, 1000)]),
              fill=ORANGE, outline=INK, width=s(7))
    d.polygon(pts([(252, 918), (192, 934), (218, 959), (192, 984), (252, 1000)]),
              fill=ORANGE_D, outline=INK, width=s(6))
    d.polygon(pts([(772, 918), (832, 934), (806, 959), (832, 984), (772, 1000)]),
              fill=ORANGE_D, outline=INK, width=s(6))
    text_center(d, 512, 961, "ON DUTY", font(64), PAPER, spacing=10)

    img = img.resize((W, W), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
