import math
import os
import struct
import zlib


W = H = 1024
pixels = bytearray(W * H * 3)


def box(x0, y0, x1, y1, color):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    y0, y1 = max(0, int(y0)), min(H, int(y1))
    if x1 > x0 and y1 > y0:
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * W + x0) * 3
            pixels[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color):
    rx, ry = max(1, rx), max(1, ry)
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        q = 1 - ((y - cy) / ry) ** 2
        if q >= 0:
            dx = int(rx * math.sqrt(q))
            box(cx - dx, y, cx + dx + 1, y + 1, color)


def line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = max(1, width // 2)
    for k in range(steps + 1):
        x = round(x0 + (x1 - x0) * k / steps)
        y = round(y0 + (y1 - y0) * k / steps)
        ellipse(x, y, r, r, color)


def polygon(points, color):
    ymin = max(0, min(p[1] for p in points))
    ymax = min(H - 1, max(p[1] for p in points))
    for y in range(ymin, ymax + 1):
        xs = []
        for i, (x1, y1) in enumerate(points):
            x2, y2 = points[(i + 1) % len(points)]
            if y1 != y2 and min(y1, y2) <= y < max(y1, y2):
                xs.append(round(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            box(xs[i], y, xs[i + 1] + 1, y + 1, color)


def ring(cx, cy, rx, ry, thick, color):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        outerq = 1 - ((y - cy) / ry) ** 2
        if outerq >= 0:
            outer = rx * math.sqrt(outerq)
            innerq = 1 - ((y - cy) / max(1, ry - thick)) ** 2
            inner = (rx - thick) * math.sqrt(max(0, innerq)) if innerq > 0 else 0
            box(cx - int(outer), y, cx - int(inner), y + 1, color)
            box(cx + int(inner) + 1, y, cx + int(outer) + 1, y + 1, color)


def png_chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)


def save_png(path):
    raw = b"".join(b"\0" + pixels[y * W * 3:(y + 1) * W * 3] for y in range(H))
    data = (b"\x89PNG\r\n\x1a\n" +
            png_chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
            png_chunk(b"IDAT", zlib.compress(raw, 9)) + png_chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)
    print(len(data))


# Sunset wall and round window.
for y in range(H):
    t = y / H
    box(0, y, W, y + 1, (int(242 - 30 * t), int(151 - 33 * t), int(119 - 18 * t)))
ellipse(512, 322, 218, 218, (48, 68, 78))
ellipse(512, 322, 196, 196, (255, 190, 107))
ellipse(570, 357, 78, 78, (255, 218, 139))
box(500, 106, 524, 538, (48, 68, 78))
box(314, 310, 710, 334, (48, 68, 78))
box(0, 694, W, H, (116, 72, 48))
box(0, 694, W, 704, (72, 54, 48))
for y in (790, 898):
    line(0, y, W, y + 35, 4, (91, 56, 43))
for x in (224, 760):
    line(x, 704, x - 80, H, 3, (91, 56, 43))

# Oval rug with concentric woven rings and long foreground shadows.
ellipse(512, 858, 430, 132, (57, 57, 69))
ellipse(512, 850, 412, 118, (190, 133, 92))
ellipse(512, 850, 365, 94, (78, 90, 91))
ring(512, 850, 342, 82, 7, (226, 176, 119))
ring(512, 850, 288, 68, 6, (188, 124, 88))
ring(512, 850, 228, 53, 6, (226, 176, 119))
polygon([(356, 682), (400, 680), (488, 1023), (451, 1023)], (83, 65, 59))
polygon([(671, 678), (710, 681), (807, 1023), (775, 1023)], (83, 65, 59))

# Vacuum shadow, dark teal disc, dome, wheels, and eye looking toward the sock.
ellipse(275, 718, 174, 28, (54, 48, 50))
ellipse(274, 682, 150, 72, (24, 66, 76))
ellipse(274, 666, 150, 67, (39, 105, 111))
ellipse(274, 650, 137, 58, (88, 157, 151))
ellipse(274, 676, 124, 47, (42, 111, 116))
ellipse(193, 707, 39, 14, (20, 31, 38))
ellipse(356, 707, 39, 14, (20, 31, 38))
ellipse(351, 660, 35, 26, (18, 39, 47))
ellipse(351, 660, 25, 18, (106, 203, 211))
ellipse(357, 656, 8, 6, (233, 243, 222))
# Tiny cowboy hat.
ellipse(252, 590, 67, 15, (48, 40, 39))
polygon([(214, 588), (226, 549), (274, 535), (300, 554), (306, 588)], (91, 61, 43))
ellipse(261, 551, 42, 15, (108, 74, 47))
box(226, 575, 291, 583, (188, 129, 64))
# Side brush and bristles held low like a holster draw.
ellipse(415, 708, 23, 18, (24, 53, 58))
line(412, 709, 470, 741, 10, (35, 48, 48))
for a in range(8):
    ang = a * math.pi / 4
    line(468, 741, round(468 + 35 * math.cos(ang)), round(741 + 29 * math.sin(ang)), 5, (27, 38, 39))

# Defiantly upright striped sock with a bent heel and ribbed cuff.
ellipse(771, 789, 129, 35, (57, 48, 50))
polygon([(682, 575), (826, 575), (831, 705), (855, 747), (858, 778), (827, 800),
         (728, 800), (682, 778), (688, 737)], (237, 219, 185))
polygon([(688, 737), (732, 721), (752, 764), (809, 779), (854, 758), (858, 778),
         (827, 800), (728, 800), (682, 778)], (213, 197, 164))
polygon([(684, 612), (823, 590), (826, 614), (686, 638)], (70, 125, 134))
polygon([(685, 658), (827, 637), (830, 663), (686, 687)], (70, 125, 134))
polygon([(684, 706), (834, 684), (840, 711), (688, 735)], (70, 125, 134))
polygon([(681, 574), (827, 574), (826, 610), (682, 616)], (61, 100, 110))
line(693, 586, 815, 586, 5, (234, 217, 184))
line(696, 599, 815, 599, 5, (234, 217, 184))

# Tumbleweed: crossed woody strokes make a scribbled rolling ball.
ellipse(525, 716, 45, 39, (121, 92, 58))
for i in range(9):
    a = i * math.pi / 9
    dx, dy = math.cos(a), math.sin(a)
    line(round(525 - 38 * dx), round(716 - 31 * dy), round(525 + 38 * dx), round(716 + 31 * dy), 5,
         (171 - (i % 3) * 14, 128 - (i % 3) * 10, 75))
for i in range(5):
    a = i * math.pi / 5
    line(round(525 - 30 * math.sin(a)), round(716 - 35 * math.cos(a)),
         round(525 + 30 * math.sin(a)), round(716 + 35 * math.cos(a)), 4, (205, 158, 94))

# Dust puffs behind each challenger and tiny floating motes.
for cx, cy in ((115, 736), (136, 718), (156, 738), (895, 781), (918, 764), (937, 784)):
    ellipse(cx, cy, 20, 12, (211, 157, 112))
for x, y, r in ((459, 616, 5), (604, 644, 6), (580, 592, 4), (633, 737, 5), (444, 777, 4), (865, 674, 4)):
    ellipse(x, y, r, r, (242, 194, 139))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
save_png(os.path.join(out_dir, "entry.png"))
