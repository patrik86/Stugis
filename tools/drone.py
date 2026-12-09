"""Genererar en drönarvy (snett ovanifrån) av tomten i Hänninge som SVG.
Geometri från hitta.se-kartan (px), utseende från fotona."""
import math, random, sys, json

NIGHT = len(sys.argv) > 2 and sys.argv[2] == 'night'
OUT = sys.argv[1]
PX = 23.8  # kartpixlar per meter

def m(p):  # kartpx -> världsmeter (X öst, Y norr)
    return (p[0] / PX, -p[1] / PX)

# ---- kamera ----
AZ, EL = math.radians(28), math.radians(36)
f = (math.sin(AZ), math.cos(AZ))
D = (f[0] * math.cos(EL), f[1] * math.cos(EL), -math.sin(EL))
R = (math.cos(AZ), -math.sin(AZ), 0)
U = (f[0] * math.sin(EL), f[1] * math.sin(EL), math.cos(EL))
dot = lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
S = 37.0  # px per meter i bilden
VW, VH = 1600, 1000
CX0, CY0 = m((470, 500))
ORG = (CX0, CY0, 0)
OFF = (VW * 0.52, VH * 0.56)

def P(p):
    q = (p[0] - ORG[0], p[1] - ORG[1], p[2])
    return (OFF[0] + dot(q, R) * S, OFF[1] - dot(q, U) * S)

def depth(p):
    q = (p[0] - ORG[0], p[1] - ORG[1], p[2])
    return dot(q, D)

def pts(poly):
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in map(P, poly))

def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def normal(poly): return cross(sub(poly[1], poly[0]), sub(poly[2], poly[0]))

# ---- färger ----
if NIGHT:
    C = dict(bg='#0b1014', forest='#0e1712', clear='#16211a', grass2='#1a271e', path='#2a2a26', wall='#4a1d17', wallD='#38150f', wallL='#5a241c',
             roof='#191b1d', roofL='#232628', trim='#8c8c84', deck='#3a3026', deckD='#2c241c', glass='#ffcf7a', shutter='#8c8c84',
             tree=['#0f1a13', '#122017', '#16261b'], treeH='#1a2c20', shadow='none', log='#40201a', logD='#30160f')
else:
    C = dict(bg='#2f4a2a', forest='#3d5e33', clear='#7fa05a', grass2='#8db064', path='#a39a80', wall='#a8362a', wallD='#8a2a20', wallL='#bf4434',
             roof='#3b3f44', roofL='#565b61', trim='#f1efe6', deck='#8a6c4c', deckD='#6e543a', glass='#2a3540', shutter='#f1efe6',
             tree=['#2f5a2a', '#3c6c32', '#4b7d3a'], treeH='#6c9a4c', shadow='rgba(10,20,8,.35)', log='#9a3a2c', logD='#7c2c22')

random.seed(4)
el = []  # (depth, svg)
def add(d, s): el.append((d, s))

# ---- mark ----
svg_bg = [f'<rect width="{VW}" height="{VH}" fill="{C["bg"]}"/>']
clear = [m(p) for p in [(120, 120), (390, 250), (800, 80), (930, 760), (520, 980), (130, 900), (40, 640), (60, 300)]]
# rundade gläntan
def smooth(poly, it=3):
    for _ in range(it):
        n = []
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            n += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        poly = n
    return poly
cl = smooth(clear)
svg_bg.append(f'<polygon points="{pts([(x, y, 0) for x, y in cl])}" fill="{C["clear"]}"/>')
# gräsfläckar
for i in range(40):
    x, y = m((random.uniform(150, 850), random.uniform(200, 900)))
    r = random.uniform(.8, 2.4)
    ring = [(x + r * math.cos(a), y + r * .8 * math.sin(a), 0) for a in [i * math.pi / 8 for i in range(16)]]
    svg_bg.append(f'<polygon points="{pts(ring)}" fill="{C["grass2"]}" opacity=".5"/>')

# ---- huvudstugan ----
A, B, Cc, Dd = map(m, [(444, 438), (571, 343), (718, 531), (592, 631)])
ctr = ((A[0] + Cc[0]) / 2, (A[1] + Cc[1]) / 2)
ux, uy = Cc[0] - B[0], Cc[1] - B[1]; L0 = math.hypot(ux, uy); u = (ux / L0, uy / L0)   # mot entrégaveln (SO)
vx, vy = A[0] - B[0], A[1] - B[1]; W0 = math.hypot(vx, vy); v = (vx / W0, vy / W0)    # mot SV-fasaden (fönstren)
LEN, WID = 10.05, 5.55
def H(a, b, z=0.0):  # husets lokala (a längs, b tvärs, från NV-hörn/NO-sidan) -> värld
    a -= LEN / 2; b -= WID / 2
    return (ctr[0] + u[0] * a + v[0] * b, ctr[1] + u[1] * a + v[1] * b, z)
WH, RH, OV = 2.45, 1.75, 0.45  # väggkant, nockhöjd över vägg, takutsprång
SC = LEN / 1005  # planritning px -> m
def PL(x, y, z=0.0): return H((x - 120) * SC, (y - 130) * SC, z)

# skugga
if not NIGHT:
    sh = (1.9, 1.3)
    poly = [H(-OV, -OV), H(LEN + OV, -OV), H(LEN + OV, WID + OV), H(-OV, WID + OV)]
    poly = [(p[0] + sh[0], p[1] + sh[1], 0) for p in poly] + list(reversed(poly))
    svg_bg.append(f'<polygon points="{pts([poly[i] for i in [0,1,2,3]])}" fill="{C["shadow"]}" filter="url(#bl)"/>')

# grusgång från höger nedre kant till altanen
gp = [(980, 1000), (900, 860), (820, 740), (760, 650)]
path = []
for i, p in enumerate(gp):
    x, y = m(p); w = 1.1
    path.append((x, y))
left = [(x - .8, y, 0) for x, y in path]; right = [(x + .8, y, 0) for x, y in reversed(path)]
svg_bg.append(f'<polygon points="{pts(left + right)}" fill="{C["path"]}" opacity=".85" filter="url(#bl1)"/>')

# altan vid entrégaveln
deck = [H(LEN - 1.7, WID * .38), H(LEN + 2.6, WID * .38), H(LEN + 2.6, WID + 1.0), H(LEN - 1.7, WID + 1.0)]
dz = .45
deckTop = [(p[0], p[1], dz) for p in deck]
add(depth(H(LEN + 1, WID + .5)) + 3, f'<polygon points="{pts(deckTop)}" fill="{C["deck"]}"/>' +
    ''.join(f'<line x1="{P(H(LEN - 1.7 + i * .3, WID * .38, dz))[0]:.1f}" y1="{P(H(LEN - 1.7 + i * .3, WID * .38, dz))[1]:.1f}" x2="{P(H(LEN - 1.7 + i * .3, WID + 1.0, dz))[0]:.1f}" y2="{P(H(LEN - 1.7 + i * .3, WID + 1.0, dz))[1]:.1f}" stroke="{C["deckD"]}" stroke-width=".8"/>' for i in range(15)) +
    f'<polygon points="{pts([deck[3], deck[2], deckTop[2], deckTop[3]])}" fill="{C["deckD"]}"/><polygon points="{pts([deck[1], deck[2], deckTop[2], deckTop[1]])}" fill="{C["deckD"]}"/>')
# räcke
rail = []
for a, b in [((LEN + 2.6, WID * .38), (LEN + 2.6, WID + 1.0)), ((LEN + 2.6, WID + 1.0), (LEN + .2, WID + 1.0))]:
    p0, p1 = H(*a, dz + .95), H(*b, dz + .95)
    rail.append(f'<line x1="{P(p0)[0]:.1f}" y1="{P(p0)[1]:.1f}" x2="{P(p1)[0]:.1f}" y2="{P(p1)[1]:.1f}" stroke="{C["deckD"]}" stroke-width="3"/>')
    for t in [i / 6 for i in range(7)]:
        q = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
        b0, b1 = P((q[0], q[1], dz)), P((q[0], q[1], dz + .95))
        rail.append(f'<line x1="{b0[0]:.1f}" y1="{b0[1]:.1f}" x2="{b1[0]:.1f}" y2="{b1[1]:.1f}" stroke="{C["deckD"]}" stroke-width="2.2"/>')

# väggar: huvudkropp x 120..960 (plan) + WC-del 960..1125 y130..300, veranda under taket
WALLS = [  # polygon i plan-px, motsols
    (120, 130), (1125, 130), (1125, 300), (960, 300), (960, 685), (120, 685)]
faces = []
for i in range(len(WALLS)):
    a, b = WALLS[i], WALLS[(i + 1) % len(WALLS)]
    poly = [PL(*a, 0), PL(*b, 0), PL(*b, WH), PL(*a, WH)]
    faces.append(('wall', poly, (a, b)))
# gavlar (trianglar) över x=120 och x=1125
ridgeZ = WH + RH
g1 = [PL(120, 685, WH), PL(120, 130, WH), PL(120, 407.5, ridgeZ)]
g2 = [PL(1125, 130, WH), PL(1125, 685, WH), PL(1125, 407.5, ridgeZ)]
faces.append(('gable', g1, None)); faces.append(('gable', g2, None))

def wallfill(n):
    sh_ = dot((n[0], n[1], 0), (math.cos(math.radians(225)), math.sin(math.radians(225)), 0)) / (math.hypot(n[0], n[1]) or 1)
    return C['wallL'] if sh_ > .3 else C['wall'] if sh_ > -.3 else C['wallD']

# fönster per vägg (plan-px längs väggen) – från planritningen
WIN = {((120, 685), (120, 130)) if False else None: []}
windows = [  # (x0,y0,x1,y1, z0, z1, shutters)
    (305, 685, 390, 685, .9, 2.0, True), (490, 685, 580, 685, .9, 2.0, True), (768, 685, 855, 685, .9, 2.0, True),  # SV-fasaden
    (685, 130, 755, 130, 1.0, 2.0, False), (870, 130, 940, 130, 1.4, 2.0, False),                                # NO-fasaden
    (120, 255, 120, 350, .9, 2.0, True),                                                                          # NV-gaveln
]
door = (960, 330, 960, 405, 0.0, 2.05)
glassOn = C['glass']

def quad(x0, y0, x1, y1, z0, z1, out=0.03):
    # liten utåtförskjutning så fönstret hamnar framför väggen
    return [PL(x0, y0, z0), PL(x1, y1, z0), PL(x1, y1, z1), PL(x0, y0, z1)]

def visible(poly): return dot(normal(poly), D) < 0
def area(poly2):
    return sum(poly2[i][0] * poly2[(i + 1) % len(poly2)][1] - poly2[(i + 1) % len(poly2)][0] * poly2[i][1] for i in range(len(poly2))) / 2
def outvis(a3, b3, ccw):
    dx, dy = b3[0] - a3[0], b3[1] - a3[1]
    n = (dy, -dx, 0) if ccw else (-dy, dx, 0)
    return dot(n, D) < 0, n
def facing(a, b):  # normal för väggsegment a->b (utåt)
    p0, p1 = PL(*a), PL(*b)
    return cross(sub(p1, p0), (0, 0, 1))

ccwH = area([PL(*p)[:2] for p in WALLS]) > 0
for kind, poly, seg in faces:
    if kind == 'wall':
        ok, n = outvis(poly[0], poly[1], ccwH)
    else:
        mid = ((poly[0][0] + poly[1][0]) / 2, (poly[0][1] + poly[1][1]) / 2)
        n = (mid[0] - ctr[0], mid[1] - ctr[1], 0); ok = dot(n, D) < 0
    if not ok:
        continue
    d = sum(depth(p) for p in poly) / len(poly)
    fill = wallfill(n)
    s = f'<polygon points="{pts(poly)}" fill="{fill}"/>'
    # panel-linjer (stående panel)
    if kind == 'wall':
        a, b = seg; nL = int(math.hypot(b[0] - a[0], b[1] - a[1]) * SC / .22)
        for k in range(1, nL):
            t = k / nL; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            p0, p1 = P(PL(x, y, .05)), P(PL(x, y, WH))
            s += f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="#000" stroke-opacity=".13" stroke-width=".7"/>'
        for x0, y0, x1, y1, z0, z1, shut in windows:
            on = (x0 == x1 == a[0] == b[0] and min(a[1], b[1]) <= y0 <= max(a[1], b[1])) or (y0 == y1 == a[1] == b[1] and min(a[0], b[0]) <= x0 <= max(a[0], b[0]))
            if not on: continue
            fr = quad(x0, y0, x1, y1, z0, z1)
            s += f'<polygon points="{pts(fr)}" fill="{C["trim"]}"/>'
            if x0 == x1: inner = quad(x0, y0 + 8, x1, y1 - 8, z0 + .08, z1 - .08)
            else: inner = quad(x0 + 8, y0, x1 - 8, y1, z0 + .08, z1 - .08)
            s += f'<polygon points="{pts(inner)}" fill="{glassOn}"{" filter=\"url(#glow)\"" if NIGHT else ""}/>'
            if x0 != x1:
                mx = (x0 + x1) / 2; p0, p1 = P(PL(mx, y0, z0 + .08)), P(PL(mx, y0, z1 - .08))
                s += f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{C["trim"]}" stroke-width="2"/>'
            if shut:
                w = 38
                if x0 == x1:
                    for ya, yb in [(y0 - w, y0 - 3), (y1 + 3, y1 + w)]:
                        s += f'<polygon points="{pts(quad(x0, ya, x0, yb, z0, z1))}" fill="{C["shutter"]}"/>'
                else:
                    for xa, xb in [(x0 - w, x0 - 3), (x1 + 3, x1 + w)]:
                        s += f'<polygon points="{pts(quad(xa, y0, xb, y0, z0, z1))}" fill="{C["shutter"]}"/>'
                        for k in range(1, 6):
                            zz = z0 + (z1 - z0) * k / 6; p0, p1 = P(PL(xa, y0, zz)), P(PL(xb, y0, zz))
                            s += f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="#000" stroke-opacity=".15"/>'
        if (a, b) == ((960, 300), (960, 685)) or (a, b) == ((960, 685), (960, 300)):
            x0, y0, x1, y1, z0, z1 = door
            s += f'<polygon points="{pts(quad(x0, y0 - 6, x1, y1 + 6, z0, z1 + .08))}" fill="{C["trim"]}"/>'
            s += f'<polygon points="{pts(quad(x0, y0, x1, y1, z0 + .02, z1 - .02))}" fill="{"#ffd99a" if NIGHT else "#e9e6da"}"{" filter=\"url(#glow)\"" if NIGHT else ""}/>'
        # vita hörnbrädor
        for pnt in (a, b):
            p0, p1 = P(PL(*pnt, 0)), P(PL(*pnt, WH))
            s += f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{C["trim"]}" stroke-width="3.5"/>'
    else:
        # gavelspets: liten ventil
        pass
    add(d, s)

# verandastolpe vid hörnet (1125,685)
p0, p1 = P(PL(1125, 685, 0)), P(PL(1125, 685, WH))
add(depth(PL(1125, 685, 1)) - .5, f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{C["trim"]}" stroke-width="5"/>' + ''.join(rail))

# tak: två plan med utsprång
ov = OV / SC
def RP(x, y, z): return PL(x, y, z)
yr = 407.5
slopeZ = lambda y: ridgeZ - (abs(y - yr) / (685 - yr)) * RH
roofNE = [RP(120 - ov, 130 - ov, slopeZ(130 - ov)), RP(1125 + ov, 130 - ov, slopeZ(130 - ov)), RP(1125 + ov, yr, ridgeZ), RP(120 - ov, yr, ridgeZ)]
roofSW = [RP(120 - ov, yr, ridgeZ), RP(1125 + ov, yr, ridgeZ), RP(1125 + ov, 685 + ov, slopeZ(685 + ov)), RP(120 - ov, 685 + ov, slopeZ(685 + ov))]
roofS = ''
for poly, base in [(roofNE, C['roofL']), (roofSW, C['roof'])]:
    s = f'<polygon points="{pts(poly)}" fill="{base}"/>'
    # takpannor: rader parallellt med nocken
    for k in range(1, 12):
        t = k / 12
        a0 = (poly[0][0] + (poly[3][0] - poly[0][0]) * t, poly[0][1] + (poly[3][1] - poly[0][1]) * t, poly[0][2] + (poly[3][2] - poly[0][2]) * t)
        a1 = (poly[1][0] + (poly[2][0] - poly[1][0]) * t, poly[1][1] + (poly[2][1] - poly[1][1]) * t, poly[1][2] + (poly[2][2] - poly[1][2]) * t)
        q0, q1 = P(a0), P(a1)
        s += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#000" stroke-opacity=".22" stroke-width="1.2"/>'
    roofS += s
# vindskivor (vita) längs gavlarna
for x in (120 - ov, 1125 + ov):
    for y0, y1 in [(130 - ov, yr), (yr, 685 + ov)]:
        q0, q1 = P(RP(x, y0, slopeZ(y0))), P(RP(x, y1, slopeZ(y1)))
        roofS += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="{C["trim"]}" stroke-width="4"/>'
q0, q1 = P(RP(120 - ov, yr, ridgeZ)), P(RP(1125 + ov, yr, ridgeZ))
roofS += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#1d1f22" stroke-width="3"/>'
# skorsten (kamin i vardagsrummet ~ plan 570,180)
ch = [PL(560, 260 - 30, 0), PL(600, 260 - 30, 0), PL(600, 300 - 30, 0), PL(560, 300 - 30, 0)]
cz0, cz1 = slopeZ(250) - .2, ridgeZ + .7
for i in range(4):
    a, b = ch[i], ch[(i + 1) % 4]
    poly = [(a[0], a[1], cz0), (b[0], b[1], cz0), (b[0], b[1], cz1), (a[0], a[1], cz1)]
    cc = (sum(p[0] for p in ch) / 4, sum(p[1] for p in ch) / 4); mid = ((a[0] + b[0]) / 2 - cc[0], (a[1] + b[1]) / 2 - cc[1], 0)
    if dot(mid, D) < 0: roofS += f'<polygon points="{pts(poly)}" fill="#2a2c2e"/>'
roofS += f'<polygon points="{pts([(p[0], p[1], cz1) for p in ch])}" fill="#151617"/>'
# antenn
a0, a1 = P(PL(700, yr, ridgeZ)), P(PL(700, yr, ridgeZ + 1.6))
roofS += f'<line x1="{a0[0]:.1f}" y1="{a0[1]:.1f}" x2="{a1[0]:.1f}" y2="{a1[1]:.1f}" stroke="#777" stroke-width="1.5"/>'
add(depth(PL(620, 407, 0)) - 6, roofS)
HOUSE_PIN = P(PL(620, 407, ridgeZ + .3))

# ---- barnens stuga (L) ----
Lp = [m(p) for p in [(150, 430), (260, 312), (322, 367), (272, 418), (328, 468), (268, 536)]]
BH, BR = 2.15, .7
bfaces = ''
bitems = []
n = len(Lp)
ccwL = area(Lp) > 0
for i in range(n):
    a, b = Lp[i], Lp[(i + 1) % n]
    poly = [(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], BH), (a[0], a[1], BH)]
    ok, nn = outvis(poly[0], poly[1], ccwL)
    if not ok:
        continue
    s = f'<polygon points="{pts(poly)}" fill="{wallfill(nn)}"/>'
    for k in range(1, 9):  # liggande timmer
        z = BH * k / 9; q0, q1 = P((a[0], a[1], z)), P((b[0], b[1], z))
        s += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#000" stroke-opacity=".16"/>'
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    if ln > 2.5:  # ett fönster mitt på
        t0, t1 = .5 - .9 / ln, .5 + .9 / ln
        fa = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0); fb = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
        fr = [(fa[0], fa[1], .8), (fb[0], fb[1], .8), (fb[0], fb[1], 1.85), (fa[0], fa[1], 1.85)]
        s += f'<polygon points="{pts(fr)}" fill="#c9c5b6"/>'
        t0, t1 = .5 - .75 / ln, .5 + .75 / ln
        fa = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0); fb = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
        gl = [(fa[0], fa[1], .9), (fb[0], fb[1], .9), (fb[0], fb[1], 1.75), (fa[0], fa[1], 1.75)]
        s += f'<polygon points="{pts(gl)}" fill="{glassOn if NIGHT else "#e8e4d8"}"{" filter=\"url(#glow)\"" if NIGHT else ""}/>'
    for pnt in (a, b):
        q0, q1 = P((pnt[0], pnt[1], 0)), P((pnt[0], pnt[1], BH))
        s += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#c9c5b6" stroke-width="2.5"/>'
    bitems.append((sum(depth(p) for p in poly) / 4, s))
# tak: plant lutande tak + utsprång
cen = (sum(p[0] for p in Lp) / n, sum(p[1] for p in Lp) / n)
roof = [(p[0] + (p[0] - cen[0]) * .12, p[1] + (p[1] - cen[1]) * .12, BH + .25) for p in Lp]
bs = ''.join(s for _, s in sorted(bitems, key=lambda x: -x[0]))
bs += f'<polygon points="{pts(roof)}" fill="{C["roof"]}" stroke="{C["trim"]}" stroke-width="1.5" stroke-opacity=".5"/>'
for k in range(1, 9):
    t = k / 9
    a0 = (roof[0][0] + (roof[1][0] - roof[0][0]) * t, roof[0][1] + (roof[1][1] - roof[0][1]) * t, BH + .25)
    a1 = (roof[5][0] + (roof[4][0] - roof[5][0]) * t, roof[5][1] + (roof[4][1] - roof[5][1]) * t, BH + .25)
    q0, q1 = P(a0), P(a1)
    bs += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#000" stroke-opacity=".2"/>'
if not NIGHT:
    shp = [(p[0] + 1.4, p[1] + 1.0, 0) for p in Lp]
    svg_bg.append(f'<polygon points="{pts(shp)}" fill="{C["shadow"]}" filter="url(#bl)"/>')
add(depth((cen[0], cen[1], 0)) - 4, bs)
KIDS_PIN = P((cen[0], cen[1], BH + .4))

# lyktstolpe mellan stugorna
lp = m((360, 560))
q0, q1 = P((lp[0], lp[1], 0)), P((lp[0], lp[1], 3.0))
lamp = f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#222" stroke-width="3"/><rect x="{q1[0]-5:.1f}" y="{q1[1]-11:.1f}" width="10" height="12" fill="{"#ffd99a" if NIGHT else "#3a3a36"}"/>'
if NIGHT: lamp = f'<circle cx="{q1[0]:.1f}" cy="{q1[1]-5:.1f}" r="70" fill="url(#lampg)"/>' + lamp
add(depth((lp[0], lp[1], 0)), lamp)

# ---- träd ----
def tree(x, y, h, r):
    base = (x, y, 0); top = (x, y, h)
    c = P(top); rr = r * S
    tr = P(base)
    s = f'<line x1="{tr[0]:.1f}" y1="{tr[1]:.1f}" x2="{c[0]:.1f}" y2="{c[1]:.1f}" stroke="#3b2f24" stroke-width="{max(2, rr * .09):.1f}"/>'
    rnd = random.Random(int(x * 100 + y * 7))
    for k in range(9):
        ang = rnd.uniform(0, 6.28); dd = rnd.uniform(0, rr * .6)
        cx, cy = c[0] + math.cos(ang) * dd, c[1] + math.sin(ang) * dd * .8
        s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr * rnd.uniform(.45, .7):.1f}" fill="{rnd.choice(C["tree"])}"/>'
    for k in range(4):
        ang = rnd.uniform(3.4, 5.6); dd = rnd.uniform(rr * .2, rr * .55)
        s += f'<circle cx="{c[0] + math.cos(ang) * dd:.1f}" cy="{c[1] + math.sin(ang) * dd * .8:.1f}" r="{rr * .22:.1f}" fill="{C["treeH"]}" opacity=".7"/>'
    if not NIGHT:
        sp = P((x + h * .45, y + h * .3, 0))
        svg_bg.append(f'<ellipse cx="{sp[0]:.1f}" cy="{sp[1]:.1f}" rx="{rr * .9:.1f}" ry="{rr * .55:.1f}" fill="{C["shadow"]}" filter="url(#bl)"/>')
    add(depth(base) - h * .1, s)

# fyll skogen utanför gläntan + några träd inne
def inside(pt, poly):
    x, y = pt; c = False
    for i in range(len(poly)):
        a, b = poly[i], poly[i - 1]
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
houses = [m((581, 486)), m((240, 430))]
def bb(ps):
    q = [P(p) for p in ps]; xs = [a for a, _ in q]; ys = [b for _, b in q]
    return (min(xs) - 15, min(ys) - 15, max(xs) + 15, max(ys) + 15)
BBS = [bb([PL(x, y, z) for x in (0, 1300) for y in (80, 800) for z in (0, ridgeZ + 1)]), bb([(p[0], p[1], z) for p in Lp for z in (0, BH + .5)])]
HDEP = max(depth(PL(1300, 800, 0)), max(depth((p[0], p[1], 0)) for p in Lp)) + 2
for i in range(1600):
    px_, py_ = random.uniform(-700, 1800), random.uniform(-900, 1500)
    w = m((px_, py_))
    sp = P((w[0], w[1], 0))
    if not (-150 < sp[0] < VW + 150 and -80 < sp[1] < VH + 400): continue
    ins = inside(w, cl)
    if ins and random.random() > .22: continue
    if any(math.hypot(w[0] - hx, w[1] - hy) < 7.5 for hx, hy in houses): continue
    h = random.uniform(7, 13) if sp[1] > 330 else random.uniform(3, 6); r = random.uniform(2.2, 3.6)
    c = P((w[0], w[1], h)); rr = r * S * 1.05
    if depth((w[0], w[1], 0)) < HDEP and any(c[0] + rr > bx0 and c[0] - rr < bx1 and c[1] + rr > by0 and c[1] - rr < by1 for bx0, by0, bx1, by1 in BBS): continue
    # håll framkanten mot betraktaren fri från höga träd framför husen
    if sp[1] > VH * .8 and VW * .25 < sp[0] < VW * .75 and random.random() < .5: continue
    tree(w[0], w[1], h, r)

# ---- staket (stolpar) längs gången ----
for i in range(10):
    x, y = m((700 + i * 22, 720 + i * 24))
    q0, q1 = P((x, y, 0)), P((x, y, 1.1))
    add(depth((x, y, 0)), f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#5a4a38" stroke-width="3"/>')

defs = f'''<defs><filter id="bl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter><filter id="bl1"><feGaussianBlur stdDeviation="1.5"/></filter>
<filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="lampg"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".55"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></radialGradient>
<radialGradient id="vig" cx="50%" cy="50%" r="70%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="{.55 if NIGHT else .35}"/></radialGradient></defs>'''
# ljuskäglor på marken framför fönstren (natt)
glowGround = ''
if NIGHT:
    for x0, y0, x1, y1, *_ in windows[:3]:
        g = P(PL((x0 + x1) / 2, 685 + 140, 0))
        glowGround += f'<ellipse cx="{g[0]:.1f}" cy="{g[1]:.1f}" rx="70" ry="34" fill="url(#lampg)"/>'
    g = P(PL(1180, 500, dz)); glowGround += f'<ellipse cx="{g[0]:.1f}" cy="{g[1]:.1f}" rx="120" ry="60" fill="url(#lampg)"/>'
body = ''.join(s for _, s in sorted(el, key=lambda x: -x[0]))
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="{VW}" height="{VH}">{defs}{"".join(svg_bg)}{glowGround}{body}<rect width="{VW}" height="{VH}" fill="url(#vig)"/></svg>'
open(OUT, 'w').write(svg)
print(json.dumps({'house': [round(HOUSE_PIN[0] / VW * 100, 1), round(HOUSE_PIN[1] / VH * 100, 1)], 'kids': [round(KIDS_PIN[0] / VW * 100, 1), round(KIDS_PIN[1] / VH * 100, 1)]}))
