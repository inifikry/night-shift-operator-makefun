#!/usr/bin/env python3
"""Night Shift Operator - retro-futuristic mission patch.

Draws one 1024x1024 high-contrast mission patch for an autonomous
night-shift AI operator: a helmeted robot bust silhouetted against a
striped retro moon, ringed by an orbit line, inside a stitched circular
patch with curved NIGHT SHIFT / OPERATOR lettering. Mid-century screen
print palette: deep ink navy, cream, burnt orange, amber and teal.
Deterministic, no network, no external files; Pillow only.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

# Canvas geometry: everything is drawn at twice the final size and
# downscaled once at the end, which keeps the patch edges and the
# curved lettering crisp without any anti-aliasing bookkeeping here.
S = 2                 # supersample factor, downscaled at the end
W = 1024              # final image is W x W pixels
CX = CY = 512         # patch centre, in final-size coordinates

INK = (13, 16, 38)        # near-black navy, card ground
NAVY = (22, 32, 74)       # patch ring band
SKY = (27, 42, 94)        # inner sky
SKY2 = (35, 58, 120)      # lighter sky band
CREAM = (244, 233, 208)
ORANGE = (242, 100, 48)
AMBER = (255, 194, 75)
TEAL = (30, 138, 138)
TEAL_D = (18, 96, 104)
RED = (214, 59, 47)


# --- Drawing helpers ---------------------------------------------------
# Every helper below takes coordinates in final-size (1024) space and
# scales them by S internally, so the scene code reads in patch units.

def sc(box):
    """Scale a bounding box into supersampled coordinates."""
    return tuple(v * S for v in box)


def circle(d, cx, cy, r, **kw):
    d.ellipse(sc((cx - r, cy - r, cx + r, cy + r)), **kw)


def ring(d, cx, cy, r, width, **kw):
    d.ellipse(sc((cx - r, cy - r, cx + r, cy + r)), width=int(width * S), **kw)


def poly(d, pts, **kw):
    d.polygon([(x * S, y * S) for x, y in pts], **kw)


def line(d, pts, width, **kw):
    d.line([(x * S, y * S) for x, y in pts], width=int(width * S),
           joint="curve", **kw)


def rrect(d, box, radius, **kw):
    d.rounded_rectangle(sc(box), radius=radius * S, **kw)


def sparkle(d, cx, cy, r, fill):
    """Four-point star, the classic screen-print sparkle."""
    k = r * 0.22
    poly(d, [(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k),
             (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)],
         fill=fill)


def font(size):
    return ImageFont.load_default(size=int(size * S))


def curved_text(img, text, radius, center_deg, size, fill, flip=False,
                tracking=1.12):
    """Place letters one by one along a circular arc.

    center_deg is measured clockwise from straight up. With flip=True the
    letters hang below the arc (tops toward the centre), for bottom text.
    """
    f = font(size)
    probe = ImageDraw.Draw(img)
    widths = []
    for ch in text:
        bb = probe.textbbox((0, 0), ch, font=f)
        widths.append((bb[2] - bb[0]) / S)
    total = sum(widths) * tracking
    span = math.degrees(total / radius)
    if flip:
        ang = center_deg + span / 2
        step_sign = -1
    else:
        ang = center_deg - span / 2
        step_sign = 1
    for ch, w in zip(text, widths):
        half = math.degrees((w * tracking / 2) / radius)
        ang += step_sign * half
        if ch != " ":
            tile = Image.new("RGBA", (int(size * 2.2 * S), int(size * 2.2 * S)),
                             (0, 0, 0, 0))
            td = ImageDraw.Draw(tile)
            td.text((tile.width / 2, tile.height / 2), ch, font=f,
                    fill=fill + (255,), anchor="mm")
            rot = -ang + 180 if flip else -ang
            tile = tile.rotate(rot, resample=Image.BICUBIC, expand=False)
            a = math.radians(ang)
            x = CX + radius * math.sin(a)
            y = CY - radius * math.cos(a)
            img.alpha_composite(tile, (int(x * S - tile.width / 2),
                                       int(y * S - tile.height / 2)))
        ang += step_sign * half


def draw_scene():
    """Inner disc of the patch: sky, moon, robot operator, console."""
    scene = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(scene)

    # Flat sky with two broad screen-print bands.
    d.rectangle(sc((0, 0, W, W)), fill=SKY + (255,))
    d.rectangle(sc((0, 0, W, 330)), fill=SKY2 + (255,))
    d.rectangle(sc((0, 700, W, W)), fill=NAVY + (255,))

    # Stars and sparkles, fixed positions.
    stars = [(300, 250, 16, CREAM), (712, 232, 20, AMBER), (790, 360, 13, CREAM),
             (238, 420, 13, AMBER), (660, 168, 11, CREAM), (372, 176, 11, CREAM),
             (812, 540, 12, AMBER), (214, 590, 12, CREAM)]
    for x, y, r, c in stars:
        sparkle(d, x, y, r, c + (255,))
    for x, y, r in [(262, 322, 5), (752, 300, 5), (700, 470, 4), (300, 520, 4),
                    (590, 150, 4), (440, 140, 5), (820, 452, 4), (196, 486, 4)]:
        circle(d, x, y, r, fill=CREAM + (255,))

    # Retro moon halo behind the helmet: concentric rings, striped base.
    circle(d, CX, 452, 248, fill=TEAL + (255,))
    circle(d, CX, 452, 228, fill=ORANGE + (255,))
    circle(d, CX, 452, 206, fill=AMBER + (255,))
    circle(d, CX, 452, 182, fill=CREAM + (255,))

    # Orbit ring behind the bust (front arc redrawn later). Points are
    # computed parametrically and tilted 16 degrees, right side up.
    def orbit_pts(t0, t1):
        pts = []
        a = math.radians(16)
        for i in range(121):
            t = math.radians(t0 + (t1 - t0) * i / 120)
            dx, dy = 330 * math.cos(t), 118 * math.sin(t)
            pts.append((CX + dx * math.cos(a) + dy * math.sin(a),
                        CY - dx * math.sin(a) + dy * math.cos(a)))
        return pts

    line(d, orbit_pts(0, 360), 9, fill=AMBER + (255,))

    # --- Robot operator bust -------------------------------------------
    # Shoulders / suit.
    poly(d, [(330, 880), (352, 716), (430, 660), (594, 660), (672, 716),
             (694, 880)], fill=TEAL_D + (255,))
    poly(d, [(352, 716), (430, 660), (512, 700), (594, 660), (672, 716),
             (660, 880), (364, 880)], fill=TEAL + (255,))
    # Collar V and chest panel.
    poly(d, [(448, 664), (512, 736), (576, 664), (548, 652), (512, 694),
             (476, 652)], fill=CREAM + (255,))
    rrect(d, (452, 730, 572, 806), 18, fill=NAVY + (255,),
          outline=CREAM + (255,), width=int(5 * S))
    # Chest mission badge: crescent in an orange disc.
    circle(d, 488, 768, 26, fill=ORANGE + (255,))
    circle(d, 499, 761, 21, fill=NAVY + (255,))
    sparkle(d, 472, 757, 9, AMBER + (255,))
    for i, c in enumerate((AMBER, ORANGE, CREAM)):
        circle(d, 524 + i * 17, 768, 6, fill=c + (255,))
    # Name tag.
    rrect(d, (430, 818, 594, 852), 8, fill=CREAM + (255,))
    d.text((CX * S, 836 * S), "AI-03:00", font=font(28), fill=INK + (255,),
           anchor="mm")

    # Neck.
    rrect(d, (478, 600, 546, 672), 10, fill=INK + (255,))
    for y in (620, 640):
        line(d, [(484, y), (540, y)], 5, fill=TEAL + (255,))

    # Antenna with a star tip, behind the helmet dome.
    line(d, [(512, 300), (512, 216)], 10, fill=CREAM + (255,))
    sparkle(d, 512, 196, 30, AMBER + (255,))
    circle(d, 512, 196, 8, fill=ORANGE + (255,))

    # Helmet dome and face plate.
    circle(d, CX, 462, 168, fill=CREAM + (255,))
    ring(d, CX, 462, 168, 10, outline=INK + (255,))
    # Helmet stripe, retro racing band over the crown.
    d.pieslice(sc((CX - 168, 462 - 168, CX + 168, 462 + 168)),
               start=238, end=302, fill=ORANGE + (255,))
    ring(d, CX, 462, 168, 10, outline=INK + (255,))

    # Ear cups / headset.
    for ex in (CX - 168, CX + 168):
        circle(d, ex, 486, 44, fill=ORANGE + (255,))
        ring(d, ex, 486, 44, 8, outline=INK + (255,))
        circle(d, ex, 486, 20, fill=NAVY + (255,))
        circle(d, ex, 486, 8, fill=AMBER + (255,))

    # Visor: big dark rounded shape, two glowing eyes, crescent glint.
    rrect(d, (398, 392, 626, 560), 84, fill=INK + (255,))
    rrect(d, (398, 392, 626, 560), 84, outline=TEAL + (255,),
          width=int(6 * S))
    for ex in (466, 558):
        rrect(d, (ex - 26, 448, ex + 26, 492), 24, fill=AMBER + (255,))
        circle(d, ex, 470, 10, fill=INK + (255,))
    # Sleepy-but-awake smile: small arc under the eyes.
    d.arc(sc((478, 486, 546, 540)), start=25, end=155,
          fill=CREAM + (255,), width=int(8 * S))
    # Crescent moon glint on the visor, upper right.
    circle(d, 584, 426, 14, fill=CREAM + (255,))
    circle(d, 592, 420, 12, fill=INK + (255,))
    sparkle(d, 428, 424, 11, CREAM + (255,))

    # Headset microphone: short boom from the right ear cup to a red mic.
    line(d, [(CX + 150, 522), (622, 578)], 9, fill=INK + (255,))
    circle(d, 612, 586, 14, fill=RED + (255,))
    ring(d, 612, 586, 14, 5, outline=INK + (255,))

    # Front arc of the orbit, sweeping across the suit.
    line(d, orbit_pts(4, 176), 9, fill=AMBER + (255,))
    # Satellite diamond riding the orbit at its raised right tip.
    sx, sy = 818, 424
    poly(d, [(sx + 18, sy - 6), (sx + 54, sy - 24), (sx + 60, sy - 4),
             (sx + 22, sy + 8)], fill=TEAL + (255,))
    poly(d, [(sx, sy - 28), (sx + 21, sy), (sx, sy + 28), (sx - 21, sy)],
         fill=CREAM + (255,), outline=INK + (255,), width=int(5 * S))
    circle(d, sx, sy, 8, fill=RED + (255,))

    # Clip everything to the inner disc.
    mask = Image.new("L", (W * S, W * S), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse(sc((CX - 372, CY - 372, CX + 372, CY + 372)), fill=255)
    out = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    out.paste(scene, (0, 0), mask)
    return out


def main():
    img = Image.new("RGBA", (W * S, W * S), INK + (255,))
    d = ImageDraw.Draw(img)

    # Card ground: faint corner stars so the patch pops off the ink.
    for x, y, r in [(70, 80, 14), (954, 70, 12), (60, 950, 12), (962, 944, 15),
                    (120, 180, 7), (906, 168, 7), (150, 856, 7), (884, 848, 7)]:
        sparkle(d, x, y, r, TEAL + (255,))
    for x, y in [(180, 90), (850, 110), (96, 300), (934, 320), (110, 720),
                 (920, 700), (220, 950), (800, 956)]:
        circle(d, x, y, 4, fill=CREAM + (255,))

    # Patch body: cream rim, navy lettering band, orange pinstripe.
    circle(d, CX, CY, 486, fill=CREAM + (255,))
    circle(d, CX, CY, 462, fill=NAVY + (255,))
    # Stitch dashes just inside the cream rim.
    for i in range(72):
        a = math.radians(i * 5)
        x1 = CX + 474 * math.sin(a)
        y1 = CY - 474 * math.cos(a)
        x2 = CX + 474 * math.sin(a + math.radians(2.2))
        y2 = CY - 474 * math.cos(a + math.radians(2.2))
        line(d, [(x1, y1), (x2, y2)], 5, fill=ORANGE + (255,))

    # Inner scene.
    img.alpha_composite(draw_scene())
    d = ImageDraw.Draw(img)
    ring(d, CX, CY, 372, 8, outline=ORANGE + (255,))
    ring(d, CX, CY, 384, 4, outline=CREAM + (255,))

    # Curved lettering on the navy band.
    curved_text(img, "NIGHT SHIFT", 420, 0, 74, CREAM)
    curved_text(img, "OPERATOR", 420, 180, 74, AMBER, flip=True)
    d = ImageDraw.Draw(img)
    # Side separator stars at 9 and 3 o'clock on the band.
    for sx in (CX - 420, CX + 420):
        sparkle(d, sx, CY, 26, ORANGE + (255,))
        circle(d, sx, CY, 7, fill=CREAM + (255,))

    # Flatten and downscale to the final 1024x1024 patch card.
    img = img.convert("RGB").resize((W, W), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", "PNG")


if __name__ == "__main__":
    main()
