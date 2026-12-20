# SPDX-License-Identifier: MIT
import math
import os
import struct
import zlib

S = 2
W = 1024 * S
H = 1024 * S
px = bytearray(W * H * 3)
INK = (58, 38, 28)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = [int(v * S) for v in (x0, y0, x1, y1)]
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, outline=0):
    if outline:
        ellipse(cx, cy, rx + outline, ry + outline, INK)
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = int(cx - dx), int(cx + dx)
        row = bytes(c) * max(0, x1 - x0)
        if 0 <= y < H:
            i = (y * W + max(0, x0)) * 3
            px[i:i + len(row)] = row


def poly(points, c, outline=0):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            row = bytes(c) * max(0, int(b) - int(a))
            if 0 <= y < H:
                i = (y * W + max(0, int(a))) * 3
                px[i:i + len(row)] = row
    if outline:
        for a, b in zip(points, points[1:] + points[:1]):
            line(a[0], a[1], b[0], b[1], outline, INK)


def line(x0, y0, x1, y1, w, c):
    x0, y0, x1, y1, w = x0 * S, y0 * S, x1 * S, y1 * S, w * S
    lo_x, hi_x = int(min(x0, x1) - w), int(max(x0, x1) + w)
    lo_y, hi_y = int(min(y0, y1) - w), int(max(y0, y1) + w)
    dx, dy = x1 - x0, y1 - y0
    den = dx * dx + dy * dy or 1
    for y in range(max(0, lo_y), min(H, hi_y)):
        for x in range(max(0, lo_x), min(W, hi_x)):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / den))
            if (x - x0 - t * dx) ** 2 + (y - y0 - t * dy) ** 2 <= w * w:
                put(x, y, c)


def arc(cx, cy, r, a0, a1, w, c):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def cookie(cx, cy, r):
    ellipse(cx, cy, r, r * 0.92, (196, 128, 62), 5)
    for dx, dy in [(-0.4, -0.3), (0.3, -0.45), (0.05, 0.1), (-0.35, 0.4), (0.45, 0.35)]:
        ellipse(cx + dx * r, cy + dy * r, r * 0.16, r * 0.14, (92, 52, 30))


def scene():
    # kitchen: warm wall, floor, window, counter on the right
    rect(0, 0, 1024, 1024, (250, 222, 178))
    rect(0, 760, 1024, 1024, (176, 116, 76))
    for x in range(0, 1024, 128):
        line(x, 1024, x + 90, 760, 3, (150, 94, 60))
    rect(56, 64, 300, 330, (94, 140, 160))
    rect(72, 80, 284, 314, (168, 216, 232))
    ellipse(226, 138, 34, 34, (255, 244, 190))
    line(178, 80, 178, 314, 7, (94, 140, 160))
    line(72, 197, 284, 197, 7, (94, 140, 160))
    rect(44, 52, 312, 66, (120, 76, 48))
    # counter and cabinets
    rect(566, 548, 1024, 1024, (64, 128, 128))
    rect(540, 512, 1024, 560, (146, 92, 54))
    rect(540, 512, 1024, 528, (184, 126, 74))
    for x in (640, 790, 920):
        rect(x, 610, x + 104, 800, (54, 112, 112))
        ellipse(x + 88, 705, 9, 9, (240, 205, 130))
    rect(566, 548, 1024, 566, INK)
    # shelf with jars, no labels
    rect(620, 150, 990, 168, (146, 92, 54))
    for cx, c in [(676, (232, 120, 96)), (770, (120, 176, 120)), (928, (240, 190, 90))]:
        rect(cx - 34, 82, cx + 34, 150, c)
        rect(cx - 38, 70, cx + 38, 84, (120, 76, 48))
    # dog tail wagging out to the left, motion arcs beside it
    line(190, 820, 84, 700, 30, INK)
    line(190, 820, 84, 700, 22, (214, 154, 84))
    ellipse(80, 694, 30, 26, (255, 236, 200), 5)
    arc(96, 760, 74, 150, 235, 6, (255, 248, 230))
    arc(96, 760, 104, 155, 228, 6, (255, 248, 230))
    # dog body, big and proud, centre-left
    ellipse(330, 735, 215, 250, (232, 172, 96), 7)
    ellipse(330, 790, 140, 180, (255, 236, 200))
    ellipse(205, 955, 95, 48, (232, 172, 96), 6)
    ellipse(455, 955, 95, 48, (232, 172, 96), 6)
    for x in (170, 205, 240, 420, 455, 490):
        line(x, 930, x, 972, 5, INK)
    # floppy ears then head
    poly([(205, 250), (120, 300), (130, 520), (225, 560), (275, 420)], (146, 92, 54), 6)
    poly([(455, 250), (545, 310), (530, 520), (440, 555), (390, 410)], (146, 92, 54), 6)
    ellipse(332, 385, 178, 168, (242, 190, 112), 7)
    ellipse(332, 300, 120, 78, (250, 208, 140))
    # muzzle, nose, huge grin, tongue
    ellipse(332, 468, 112, 78, (255, 240, 214), 5)
    ellipse(332, 425, 44, 30, (62, 42, 36))
    ellipse(318, 414, 13, 8, (255, 255, 255))
    arc(332, 452, 74, 18, 162, 8, INK)
    poly([(300, 512), (364, 512), (356, 586), (308, 586)], (244, 120, 140), 5)
    line(332, 520, 332, 574, 5, (205, 84, 106))
    # eyes looking up at the thief, brows raised
    for cx in (258, 406):
        ellipse(cx, 352, 34, 42, (255, 255, 255), 5)
        ellipse(cx + 12, 338, 17, 22, (48, 32, 26))
        ellipse(cx + 18, 330, 6, 7, (255, 255, 255))
        arc(cx, 292, 42, 205, 330, 8, INK)
    ellipse(196, 452, 34, 20, (248, 160, 140))
    ellipse(468, 452, 34, 20, (248, 160, 140))
    # collar with a plain round tag, no lettering
    arc(332, 545, 128, 25, 155, 17, (198, 64, 64))
    ellipse(332, 668, 25, 25, (246, 200, 84), 5)
    # loot sack held open in front of the counter
    poly([(470, 760), (700, 760), (745, 950), (660, 1005), (505, 1005), (430, 945)],
         (168, 116, 70), 7)
    ellipse(585, 762, 128, 42, (92, 60, 36), 6)
    cookie(520, 748, 42)
    cookie(600, 735, 46)
    cookie(662, 752, 38)
    poly([(452, 800), (720, 800), (700, 852), (472, 852)], (146, 98, 58))
    # front paws gripping the sack rim, outlined arms
    line(430, 650, 500, 748, 40, INK)
    line(500, 660, 672, 748, 40, INK)
    line(430, 650, 500, 748, 32, (232, 172, 96))
    line(500, 660, 672, 748, 32, (232, 172, 96))
    ellipse(492, 752, 42, 34, (242, 190, 112), 6)
    ellipse(680, 752, 42, 34, (242, 190, 112), 6)
    for x in (472, 492, 512, 660, 680, 700):
        line(x, 730, x, 762, 5, INK)
    # open cookie jar on the counter, lid off beside it, spill in front
    poly([(590, 420), (682, 420), (674, 526), (598, 526)], (170, 216, 228), 6)
    ellipse(636, 420, 48, 16, (220, 242, 248), 5)
    cookie(618, 448, 26)
    cookie(656, 478, 24)
    ellipse(560, 520, 34, 13, (198, 64, 64), 5)
    cookie(716, 516, 26)
    # raccoon on the counter, cheeks stuffed, wearing the guard cap
    poly([(902, 520), (982, 470), (1002, 540), (936, 586)], (128, 132, 140), 6)
    line(946, 492, 966, 552, 13, (70, 74, 84))
    line(972, 500, 986, 548, 13, (70, 74, 84))
    ellipse(822, 478, 104, 92, (150, 154, 162), 7)
    ellipse(822, 505, 66, 58, (205, 208, 214))
    ellipse(748, 548, 42, 24, (128, 132, 140), 5)
    ellipse(900, 548, 42, 24, (128, 132, 140), 5)
    # tossing arm toward the sack
    line(752, 452, 668, 520, 24, (150, 154, 162))
    ellipse(662, 526, 27, 24, (90, 94, 104), 5)
    line(884, 452, 946, 392, 24, (150, 154, 162))
    cookie(958, 378, 36)
    # ears and head
    poly([(748, 300), (724, 214), (800, 252)], (128, 132, 140), 6)
    poly([(896, 300), (924, 214), (848, 252)], (128, 132, 140), 6)
    poly([(756, 282), (744, 238), (786, 260)], (240, 190, 190))
    poly([(890, 282), (902, 238), (860, 260)], (240, 190, 190))
    ellipse(822, 356, 112, 102, (168, 172, 180), 7)
    ellipse(762, 402, 52, 44, (222, 224, 228))
    ellipse(882, 402, 52, 44, (222, 224, 228))
    # mask band, smug eyes, stuffed-cheek grin
    poly([(716, 330), (928, 330), (918, 392), (726, 392)], (62, 66, 76))
    for cx in (778, 866):
        ellipse(cx, 360, 21, 25, (255, 255, 255))
        ellipse(cx - 6, 366, 10, 13, (30, 30, 36))
        ellipse(cx - 3, 360, 4, 4, (255, 255, 255))
    ellipse(822, 402, 24, 16, (48, 40, 40))
    arc(822, 408, 52, 25, 155, 7, INK)
    cookie(742, 438, 25)
    # oversized guard cap, tilted, plain badge dot
    poly([(724, 292), (760, 196), (896, 182), (934, 278), (822, 318)], (44, 66, 110), 7)
    poly([(700, 292), (958, 268), (972, 302), (716, 330)], (34, 52, 88), 6)
    ellipse(828, 238, 24, 24, (246, 200, 84), 5)
    ellipse(828, 238, 10, 10, (255, 240, 180))
    # cookie mid-air on its way into the sack
    cookie(614, 664, 42)
    cookie(520, 736, 40)
    cookie(604, 724, 44)
    # paws back on top, gripping both sides of the rim
    ellipse(468, 772, 40, 32, (242, 190, 112), 6)
    ellipse(702, 772, 40, 32, (242, 190, 112), 6)
    for x in (450, 468, 486, 684, 702, 720):
        line(x, 752, x, 782, 5, INK)
    # crumbs on the floor
    for cx, cy in [(420, 1000), (760, 985), (815, 1008), (300, 1010)]:
        ellipse(cx, cy, 12, 8, (196, 128, 62))


def png_bytes():
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += px[i]
                    g += px[i + 1]
                    b += px[i + 2]
            n = S * S
            raw += bytes((r // n, g // n, b // n))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    scene()
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(png_bytes())


if __name__ == "__main__":
    main()
