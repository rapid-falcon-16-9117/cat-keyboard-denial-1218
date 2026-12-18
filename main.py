import os, struct, zlib, math
from pathlib import Path

S = 2048  # supersample, downscaled 2x to 1024
buf = bytearray(S * S * 3)

def px(x, y, c):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        buf[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(S, int(x1))
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, int(y0)), min(S, int(y1))):
        i = (y * S + x0) * 3
        buf[i:i+len(row)] = row

def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy-ry), int(cy+ry)+1):
        if not (0 <= y < S):
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t*t)
        rect(cx-dx, y, cx+dx, y+1, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            rect(a, y, b, y+1, c)

def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2-x1, y2-y1)))
    for i in range(n+1):
        t = i / n
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, w/2, c)

def rrect(x0, y0, x1, y1, r, c):
    rect(x0+r, y0, x1-r, y1, c); rect(x0, y0+r, x1, y1-r, c)
    for cx, cy in [(x0+r, y0+r), (x1-r, y0+r), (x0+r, y1-r), (x1-r, y1-r)]:
        ellipse(cx, cy, r, r, c)

FONT = {
 'A':[14,17,17,31,17,17,17],'S':[15,16,16,14,1,1,30],'D':[30,17,17,17,17,17,30],
 'F':[31,16,16,30,16,16,16],'Q':[14,17,17,17,21,18,13],'W':[17,17,17,21,21,21,10],
 'E':[31,16,16,30,16,16,31],'R':[30,17,17,30,20,18,17],'Z':[31,1,2,4,8,16,31],
 'X':[17,17,10,4,10,17,17],'C':[14,17,16,16,16,17,14],'V':[17,17,17,17,17,10,4],
 'G':[14,17,16,23,17,17,15],'H':[17,17,17,31,17,17,17],'J':[7,2,2,2,2,18,12],
 'K':[17,18,20,24,20,18,17],'L':[16,16,16,16,16,16,31],'!':[4,4,4,4,4,0,4],
 'T':[31,4,4,4,4,4,4],'Y':[17,17,10,4,4,4,4],'U':[17,17,17,17,17,17,14],
 'I':[14,4,4,4,4,4,14],'O':[14,17,17,17,17,17,14],'P':[30,17,17,30,16,16,16],
 'B':[30,17,17,30,17,17,30],'N':[17,25,21,19,17,17,17],'M':[17,27,21,21,17,17,17],
 ';':[0,12,12,0,12,4,8],'9':[14,17,17,15,1,1,14],'0':[14,17,19,21,25,17,14],
}
def text(x, y, s, scale, c):
    for ch in s.upper():
        g = FONT.get(ch)
        if g:
            for r, bits in enumerate(g):
                for col in range(5):
                    if bits >> (4-col) & 1:
                        rect(x+col*scale, y+r*scale, x+(col+1)*scale-2, y+(r+1)*scale-2, c)
        x += 6*scale

def draw():
    # dark stage gradient + vignette glow
    for y in range(S):
        t = y / S
        rect(0, y, S, y+1, (int(18+30*(1-t)), int(20+26*(1-t)), int(48+40*(1-t))))
    ellipse(1024, 900, 980, 820, (38, 44, 86))
    ellipse(1024, 880, 760, 640, (48, 56, 104))
    # monitor behind, top-left, glowing gibberish
    rrect(90, 90, 1180, 760, 46, (16, 20, 34))
    rrect(140, 140, 1130, 710, 30, (24, 92, 104))
    rrect(140, 140, 1130, 710, 30, (30, 110, 118))
    rect(140, 140, 1130, 215, (18, 70, 84))
    for i, c in enumerate([(255,95,86),(255,189,46),(39,201,63)]):
        ellipse(205+i*78, 178, 24, 24, c)
    lines = ["ASDFGHJKL;", "QWERTYUIOP", "ZXCVBNM!!!", "ASDF 9999", "QWER ASDF!"]
    cols = [(220,255,240),(255,240,170),(180,240,255),(255,210,220),(220,255,240)]
    for i, ln in enumerate(lines):
        text(205, 255+i*88, ln, 11, cols[i])
    rect(760, 255+4*88, 820, 255+4*88+62, (240,255,250))  # cursor block after gibberish
    # cat body + rim light
    ellipse(1160, 1420, 620, 560, (255, 190, 110))       # rim
    ellipse(1120, 1440, 620, 560, (245, 145, 55))        # body
    ellipse(1120, 1560, 380, 380, (255, 214, 160))       # belly
    # ears
    poly([(620,620),(700,210),(1010,470)], (245,145,55))
    poly([(1620,620),(1540,210),(1230,470)], (245,145,55))
    poly([(690,540),(735,320),(920,470)], (255,170,180))
    poly([(1550,540),(1505,320),(1320,470)], (255,170,180))
    # head with rim offset
    ellipse(1150, 790, 560, 500, (255, 200, 125))
    ellipse(1120, 810, 560, 500, (250, 155, 62))
    # forehead stripes
    for dx in (-190, 0, 190):
        line(1120+dx, 350, 1120+dx*1.15, 520, 42, (205, 105, 35))
    for sgn in (-1, 1):
        line(1120+sgn*470, 760, 1120+sgn*560, 820, 36, (205,105,35))
        line(1120+sgn*450, 920, 1120+sgn*545, 950, 36, (205,105,35))
    # muzzle
    ellipse(1120, 1060, 300, 190, (255, 226, 185))
    # huge innocent eyes looking at viewer, raised brows
    for cx in (880, 1360):
        ellipse(cx, 800, 150, 175, (255,255,255))
        ellipse(cx, 825, 82, 105, (35, 30, 40))
        ellipse(cx-32, 775, 30, 30, (255,255,255))
        ellipse(cx+34, 860, 14, 14, (255,255,255))
        line(cx-120, 565, cx, 520, 30, (150, 75, 30))  # arched innocent brow
        line(cx, 520, cx+120, 565, 30, (150, 75, 30))
    # nose + small shocked o mouth
    poly([(1065,985),(1175,985),(1120,1045)], (240,110,130))
    ellipse(1120, 1145, 52, 66, (120, 45, 55))
    ellipse(1120, 1170, 34, 34, (235, 120, 140))
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in [(-40,-70),(10,0),(60,70)]:
            line(1120+sgn*210, 1030+dy, 1120+sgn*620, 1030+dy+tilt, 13, (255,245,230))
    # denial burst top-right, over everything but the paw
    poly([(1560,240),(1660,80),(1750,220),(1930,130),(1880,320),(2030,370),(1880,470),
          (1950,630),(1750,560),(1660,700),(1580,540),(1400,580),(1490,430),(1350,350),(1520,320)], (255,244,200))
    text(1560, 320, "NO!", 20, (200,60,60))
    # raised denying paw (viewer right), palm out
    line(1560, 1450, 1780, 1120, 190, (245,145,55))
    ellipse(1805, 1060, 155, 175, (250,160,70))
    ellipse(1805, 1085, 92, 105, (255,180,190))  # palm pad
    for dx, dy in [(-95,-120),(-32,-155),(38,-155),(100,-115)]:
        ellipse(1805+dx, 1060+dy, 42, 52, (255,180,190))
    # keyboard foreground trapezoid
    poly([(60,2048),(180,1560),(1860,1560),(2020,2048)], (28,32,52))
    poly([(110,2010),(215,1605),(1825,1605),(1965,2010)], (44,50,78))
    rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
    for r, row in enumerate(rows):
        y = 1650 + r*128
        kw = 150 if r < 2 else 165
        x0 = 1024 - len(row)*kw//2 + r*36
        for i, ch in enumerate(row):
            x = x0 + i*kw
            pressed = (r == 1 and ch in "FGH") or (r == 2 and ch == "V")
            rrect(x+8, y, x+kw-8, y+104, 18, (255,205,90) if pressed else (225,232,245))
            text(x+kw//2-27, y+18, ch, 11, (40,45,70))
    rrect(620, 1650+3*128-26, 1430, 1650+3*128+62, 20, (225,232,245))  # spacebar
    # planted paw ON keys (viewer left-center), toes spread
    line(760, 1400, 720, 1700, 230, (245,145,55))
    ellipse(720, 1760, 245, 165, (250,160,70))
    for dx in (-165, -55, 55, 165):
        ellipse(720+dx, 1655, 72, 88, (252,170,82))
        line(720+dx, 1605, 720+dx, 1665, 12, (190,100,40))
    ellipse(720, 1810, 110, 72, (255,180,190))

def png_bytes():
    draw()
    # downscale 2x
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        r0 = (2*y)*S*3; r1 = (2*y+1)*S*3
        for x in range(1024):
            i0 = r0 + 6*x; i1 = r1 + 6*x
            for ch in range(3):
                raw.append((buf[i0+ch]+buf[i0+3+ch]+buf[i1+ch]+buf[i1+3+ch])//4)
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))

def main():
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    data = png_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) <= 1048576, len(data)
    assert struct.unpack(">II", data[16:24]) == (1024, 1024)
    (out / "entry.png").write_bytes(data)

if __name__ == "__main__":
    main()
