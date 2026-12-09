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

# altan längs hela entrégaveln, från husets ena långsida till den andra, smal trappa på NO-sidan
dz = .45
DA0, DA1, DB0, DB1 = LEN, LEN + 3.0, 0.0, WID
deck = [H(DA0, DB0), H(DA1, DB0), H(DA1, DB1), H(DA0, DB1)]
deckTop = [(p[0], p[1], dz) for p in deck]
def _planks(a0, a1, b0, b1):   # golvplankor tvärs huset: en linje per planka, parallellt med gaveln
    out = ''
    for i in range(1, int((a1 - a0) / .14)):
        a = a0 + i * .14; q0, q1 = P(H(a, b0, dz)), P(H(a, b1, dz))
        out += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="{C["deckD"]}" stroke-width=".8"/>'
    return out
_dl = _planks(DA0, DA1, DB0, DB1)
SA_, SW_ = LEN, .9   # smala trappan på NO-sidan, mot huset
_steps = ''.join(f'<polygon points="{pts([H(SA_, DB0 - (k + 1) * .3, dz - (k + 1) * .15), H(SA_ + SW_, DB0 - (k + 1) * .3, dz - (k + 1) * .15), H(SA_ + SW_, DB0 - k * .3, dz - (k + 1) * .15), H(SA_, DB0 - k * .3, dz - (k + 1) * .15)])}" fill="{C["deck"]}" stroke="{C["deckD"]}"/>' for k in range(2))
add(depth(H(LEN + 1.5, WID / 2)) + 2, _steps + f'<polygon points="{pts(deckTop)}" fill="{C["deck"]}"/>' + _dl +
    f'<polygon points="{pts([deck[3], deck[2], deckTop[2], deckTop[3]])}" fill="{C["deckD"]}"/><polygon points="{pts([deck[1], deck[2], deckTop[2], deckTop[1]])}" fill="{C["deckD"]}"/>')
# altanen fortsätter in under taket (verandan) + två små trappor, en på var sida om hörnstolpen
RA0, RB0 = (960 - 120) * SC, (300 - 130) * SC
_por = [H(RA0, RB0, dz), H(LEN, RB0, dz), H(LEN, WID, dz), H(RA0, WID, dz)]
_pl = _planks(RA0, LEN, RB0, WID)
def _stair(a0, a1):   # två steg ut från altankanten, med sättsteg så att de ser ut som en trappa
    s = ''
    for k in range(2):
        z = dz - (k + 1) * .15; b0, b1 = WID + k * .3, WID + (k + 1) * .3
        s += f'<polygon points="{pts([H(a0, b0, z), H(a1, b0, z), H(a1, b1, z), H(a0, b1, z)])}" fill="{C["deck"]}" stroke="{C["deckD"]}"/>'
        s += f'<polygon points="{pts([H(a0, b1, 0), H(a1, b1, 0), H(a1, b1, z), H(a0, b1, z)])}" fill="{C["deckD"]}"/>'
    return s
_side = f'<polygon points="{pts([H(RA0, WID, 0), H(LEN, WID, 0), H(LEN, WID, dz), H(RA0, WID, dz)])}" fill="{C["deckD"]}"/>'
PORCH_SVG = f'<polygon points="{pts(_por)}" fill="{C["deck"]}"/>' + _pl + _side + _stair(LEN - 1.15, LEN - .2) + _stair(LEN + .2, LEN + 1.15)
rail = []
for a, b in [((DA1, DB0), (DA1, DB1)), ((DA1, DB1), (LEN + 1.25, DB1)), ((SA_ + SW_, DB0), (DA1, DB0))]:
    p0, p1 = H(*a, dz + .95), H(*b, dz + .95)
    rail.append(f'<line x1="{P(p0)[0]:.1f}" y1="{P(p0)[1]:.1f}" x2="{P(p1)[0]:.1f}" y2="{P(p1)[1]:.1f}" stroke="{C["deckD"]}" stroke-width="3"/>')
    n_ = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / .8))
    for t in [i / n_ for i in range(n_ + 1)]:
        q = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
        b0, b1 = P((q[0], q[1], dz)), P((q[0], q[1], dz + .95))
        rail.append(f'<line x1="{b0[0]:.1f}" y1="{b0[1]:.1f}" x2="{b1[0]:.1f}" y2="{b1[1]:.1f}" stroke="{C["deckD"]}" stroke-width="2.2"/>')

# väggar: huvudkropp x 120..960 (plan) + WC-del 960..1125 y130..300, veranda under taket
WALLS = [  # polygon i plan-px, motsols
    (120, 130), (1125, 130), (1125, 300), (960, 300), (960, 685), (120, 685)]
faces = []
for i in range(len(WALLS)):
    a, b = WALLS[i], WALLS[(i + 1) % len(WALLS)]
    z0 = .45 if {a, b} in ({(1125, 300), (960, 300)}, {(960, 300), (960, 685)}, {(1125, 130), (1125, 300)}) else 0   # väggar mot verandan och altanen står på golvet
    poly = [PL(*a, z0), PL(*b, z0), PL(*b, WH), PL(*a, WH)]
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
door = (960, 330, 960, 405, .45, 2.5)   # dörren står på verandagolvet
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
            p0, p1 = P(PL(x, y, max(.05, poly[0][2]))), P(PL(x, y, WH))   # panelen slutar vid golvet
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
            p0, p1 = P(PL(*pnt, poly[0][2])), P(PL(*pnt, WH))
            s += f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{C["trim"]}" stroke-width="3.5"/>'
    else:
        # gavelspets: liten ventil
        pass
    add(d, s)

add(depth(PL(620, 407, 0)) + 20, PORCH_SVG)   # golvet under taket ligger alltid bakom väggarna
# verandastolpe vid hörnet (1125,685)
p0, p1 = P(PL(1125, 685, dz)), P(PL(1125, 685, WH))
add(depth(PL(620, 407, 0)) - 5.9, f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{C["trim"]}" stroke-width="5"/>' + ''.join(rail))   # stolpen mellan trapporna: efter golvet, före taket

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

# ---- barnens stuga (L) – efter fotona ----
P1 = m((150, 430)); P2 = m((260, 312)); P6 = m((268, 536))
ka = (P2[0] - P1[0], P2[1] - P1[1]); _l = math.hypot(*ka); ka = (ka[0] / _l, ka[1] / _l)
kb = (P6[0] - P1[0], P6[1] - P1[1]); _l = math.hypot(*kb); kb = (kb[0] / _l, kb[1] / _l)
def K(a, b, z=0.0): return (P1[0] + ka[0] * a + kb[0] * b, P1[1] + ka[1] * a + kb[1] * b, z)
AW, AL, BW, BL, BH, PK = 3.5, 6.8, 3.8, 6.7, 2.1, 2.75
KO = [(0, 0), (AL, 0), (AL, AW), (BW, AW), (BW, BL), (0, BL)]
Lp = [K(a, b)[:2] for a, b in KO]
ccwK = area(Lp) > 0
LOG = '#a2402f' if not NIGHT else C['wall']
def kq(a0, b0, a1, b1, z0, z1): return [K(a0, b0, z1), K(a1, b1, z1), K(a1, b1, z0), K(a0, b0, z0)]
def kwin(a0, b0, a1, b1, z0, z1, curtain=True):
    s = f'<polygon points="{pts(kq(a0, b0, a1, b1, z0, z1))}" fill="#cfcabb"/>'
    da, db = (a1 - a0) * .1, (b1 - b0) * .1
    gl = kq(a0 + da, b0 + db, a1 - da, b1 - db, z0 + .08, z1 - .08)
    s += f'<polygon points="{pts(gl)}" fill="{C["glass"] if NIGHT else "#2c3236"}"{" filter=\"url(#glow)\"" if NIGHT else ""}/>'
    if curtain and not NIGHT:
        s += f'<polygon points="{pts(kq(a0 + da, b0 + db, a0 + da * 3, b0 + db * 3, z0 + .08, z1 - .08))}" fill="#ecebe4" opacity=".9"/><polygon points="{pts(kq(a1 - da * 3, b1 - db * 3, a1 - da, b1 - db, z0 + .08, z1 - .08))}" fill="#ecebe4" opacity=".9"/>'
    return s
kitems = []
KSIL = []   # Barnens stugas siluett (för att dölja elslingan bakom huset)
for i in range(len(KO)):
    (a0, b0), (a1, b1) = KO[i], KO[(i + 1) % len(KO)]
    w0, w1 = K(a0, b0, 0), K(a1, b1, 0)
    ok, nn = outvis(w0, w1, ccwK)
    if not ok: continue
    top = PK if i == 4 else BH
    poly = [K(a0, b0, 0), K(a1, b1, 0), K(a1, b1, BH), K(a0, b0, BH)]
    if i == 4:  # gaveln mot SO med spets
        poly = [K(a0, b0, 0), K(a1, b1, 0), K(a1, b1, BH), K((a0 + a1) / 2, b0, PK), K(a0, b0, BH)]
    KSIL.append(poly)
    s = f'<polygon points="{pts(poly)}" fill="{wallfill(nn)}"/>'
    for k in range(1, 10):
        z = BH * k / 10; q0, q1 = P(K(a0, b0, z)), P(K(a1, b1, z))
        s += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#000" stroke-opacity=".18"/>'
    if i == 4:   # stort gavelfönster med gardiner
        s += kwin(2.75, BL, 1.05, BL, .75, 1.95)
    if i == 2:   # långsidan: fönster, lykta, dörr
        s += kwin(BW + .35, AW, BW + 1.4, AW, .9, 1.8)
        s += f'<polygon points="{pts(kq(BW + 1.95, AW, BW + 2.6, AW, 0, 1.9))}" fill="#5a4436"/>'
        lmp = P(K(BW + 1.7, AW, 1.95)); s += f'<rect x="{lmp[0]-3:.1f}" y="{lmp[1]-7:.1f}" width="6" height="8" fill="{"#ffd99a" if NIGHT else "#b08a3a"}"/>'
    if i == 5:   # SV-sidan: liten dörr under skärmtak + litet fönster till vänster
        s += f'<polygon points="{pts(kq(0, BL - .55, 0, BL - 1.25, 0, 1.75))}" fill="#5a4436"/>'
        s += kwin(0, BL - 2.0, 0, BL - 2.55, 1.05, 1.65, False)
    for (aa, bb_) in [(a0, b0), (a1, b1)]:
        q0, q1 = P(K(aa, bb_, 0)), P(K(aa, bb_, BH))
        s += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#d6d1c2" stroke-width="2.5"/>'
    kitems.append((sum(depth(p) for p in poly) / len(poly), s))
bs = ''.join(s for _, s in sorted(kitems, key=lambda x: -x[0]))
o = .3
RF = C['roof']; RFL = C['roofL']
def rpoly(pp, fill): return f'<polygon points="{pts(pp)}" fill="{fill}"/>'
def ribs(p0, p1, p2, p3, n, op=.25):
    s = ''
    for k in range(1, n):
        t = k / n
        a = tuple(p0[j] + (p1[j] - p0[j]) * t for j in range(3)); b = tuple(p3[j] + (p2[j] - p3[j]) * t for j in range(3))
        q0, q1 = P(a), P(b); s += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#000" stroke-opacity="{op}"/>'
    return s
# barnens stuga: samma sadeltak (korrugerad plåt) på båda delarna, som ett L uppifrån
for a in (BW + 1.9, BW + 2.7):  # stolpar under skärmtaket vid dörren
    q0, q1 = P(K(a, AW + .5, 0)), P(K(a, AW + .5, BH - .1)); bs += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#8a7a66" stroke-width="2.5"/>'
_cid = [0]
def rplane(poly, fill, rib_from, rib_to, n, edge=None):
    """Takyta med plåtveck nedåt lutningen: rib_from/rib_to(t) ger 3D-ändpunkter för veck t∈[0,1]."""
    KSIL.append(poly); _cid[0] += 1; cid = f'kr{_cid[0]}{"n" if NIGHT else "d"}'
    s = f'<clipPath id="{cid}"><polygon points="{pts(poly)}"/></clipPath><polygon points="{pts(poly)}" fill="{fill}"/><g clip-path="url(#{cid})">'
    for k in range(n + 1):
        t = k / n; q0, q1 = P(rib_from(t)), P(rib_to(t))
        s += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#000" stroke-opacity=".28" stroke-width="1.2"/>'
        s += f'<line x1="{q0[0]+1.2:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]+1.2:.1f}" y2="{q1[1]:.1f}" stroke="#fff" stroke-opacity=".07" stroke-width="1"/>'
    s += '</g>'
    if edge:
        for a3, b3 in edge:
            q0, q1 = P(a3), P(b3); s += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#c9c4b4" stroke-width="2.5"/>'
    return s
o, o2 = .3, .55
J = K(BW / 2, AW / 2, PK)                    # där nockarna möts
KR = '#4b4a45' if not NIGHT else '#1c1c1d'; KRL = '#5d5b55' if not NIGHT else '#232324'
nA = int((AL + 2 * o) / .28); nB = int((BL + 2 * o) / .28)
# A bak (mot NV), B vänster (mot SV)
bs += rplane([K(-o, -o, BH), K(AL + o, -o, BH), K(AL + o, AW / 2, PK), J], KR,
             lambda t: K(-o + t * (AL + 2 * o), AW / 2, PK), lambda t: K(-o + t * (AL + 2 * o), -o, BH), nA)
bs += rplane([K(-o, BL + o, BH), K(-o, -o, BH), J, K(BW / 2, BL + o, PK)], KR,
             lambda t: K(BW / 2, -o + t * (BL + 2 * o), PK), lambda t: K(-o, -o + t * (BL + 2 * o), BH), nB,
             [(K(-o, BL + o, BH), K(BW / 2, BL + o, PK))])
# A fram (mot SO, skärmtak över dörren), B höger (mot NO)
bs += rplane([J, K(AL + o, AW / 2, PK), K(AL + o, AW + o2, BH - .08), K(BW + o2, AW + o2, BH - .08)], KRL,
             lambda t: K(-o + t * (AL + 2 * o), AW / 2, PK), lambda t: K(-o + t * (AL + 2 * o), AW + o2, BH - .08), nA)
bs += rplane([J, K(BW + o2, AW + o2, BH - .08), K(BW + o, BL + o, BH), K(BW / 2, BL + o, PK)], KRL,
             lambda t: K(BW / 2, -o + t * (BL + 2 * o), PK), lambda t: K(BW + o, -o + t * (BL + 2 * o), BH), nB,
             [(K(BW / 2, BL + o, PK), K(BW + o, BL + o, BH))])
for a3, b3 in [(J, K(AL + o, AW / 2, PK)), (J, K(BW / 2, BL + o, PK))]:   # nockplåtar
    q0, q1 = P(a3), P(b3); bs += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#2b2b29" stroke-width="3"/>'
# skärmtak på SV-sidan över lilla dörren
st = [K(0, BL - 1.45, 2.25), K(0, BL - .35, 2.25), K(-.95, BL - .35, 1.95), K(-.95, BL - 1.45, 1.95)]
bs += rpoly(st, RF); KSIL.append(st)
for b in (BL - 1.4, BL - .4):
    q0, q1 = P(K(-.9, b, 0)), P(K(-.9, b, 1.95)); bs += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#8a7a66" stroke-width="2.5"/>'
if not NIGHT:
    shp = [(p[0] + 1.4, p[1] + 1.0, 0) for p in Lp]
    svg_bg.append(f'<polygon points="{pts(shp)}" fill="{C["shadow"]}" filter="url(#bl)"/>')
cen = (sum(p[0] for p in Lp) / len(Lp), sum(p[1] for p in Lp) / len(Lp))
add(depth((cen[0], cen[1], 0)) - 4, bs)
# pump och vagnshjul framför långsidan
pq0, pq1 = P(K(BW + 2.1, AW + .35, 0)), P(K(BW + 2.1, AW + .35, 1.15))
wh = P(K(BW + 1.0, AW + .25, .45))
add(depth(K(BW + 2, AW + .4, 0)) - .2, f'<line x1="{pq0[0]:.1f}" y1="{pq0[1]:.1f}" x2="{pq1[0]:.1f}" y2="{pq1[1]:.1f}" stroke="#2f8a5a" stroke-width="4"/><ellipse cx="{wh[0]:.1f}" cy="{wh[1]:.1f}" rx="9" ry="12" fill="none" stroke="#6b4a30" stroke-width="2"/>')
KBOX = [K(a, b, z) for a in (-1, AL + .3) for b in (-.3, BL + .3) for z in (0, PK)]

# ---- vedskjul: där Patrik ritade in det (bakom huvudstugan, mitt i bild uppe) ----
def ground_at(sx, sy):
    import numpy as _np
    a_ = _np.array([[R[0] * S, R[1] * S], [-U[0] * S, -U[1] * S]]); b_ = _np.array([sx - OFF[0], sy - OFF[1]])
    q_ = _np.linalg.solve(a_, b_); return (q_[0] + ORG[0], q_[1] + ORG[1])
_g = ground_at(VW * .545, VH * .235)
_la = (_g[0] - ctr[0]) * u[0] + (_g[1] - ctr[1]) * u[1] + LEN / 2
_lb = (_g[0] - ctr[0]) * v[0] + (_g[1] - ctr[1]) * v[1] + WID / 2
# vriden 90° åt vänster: långsidan går tvärs huset, framsidan mot sydost
SA0, SA1, SB0, SB1, SHH = _la - 1.25, _la + 1.25, _lb - 2.75, _lb + 2.75, 1.9
SROT = math.radians(-15)   # vriden lite så att portarna syns
FLIP = False
_cw = H(_la, _lb)
def _rot(x, y): return (x * math.cos(SROT) - y * math.sin(SROT), x * math.sin(SROT) + y * math.cos(SROT))
_ua, _va = _rot(*u), _rot(*v)
def Q(sv, tv, z=0.0):   # sv längs boden 0..5.5, tv djup 0..2.5 (2.5 = framsidan)
    if FLIP: tv, sv = 2.5 - tv, 5.5 - sv
    da, db = tv - 1.25, sv - 2.75
    return (_cw[0] + _ua[0] * da + _va[0] * db, _cw[1] + _ua[1] * da + _va[1] * db, z)
_n = (_ua[0], _ua[1], 0)
FLIP = dot(_n, D) > 0      # framsidan (dörrarna) alltid mot betraktaren
fr_ = [Q(0, 2.5, 0), Q(5.5, 2.5, 0), Q(5.5, 2.5, SHH), Q(0, 2.5, SHH)]
en_ = [Q(5.5, 0, 0), Q(5.5, 2.5, 0), Q(5.5, 2.5, SHH), Q(5.5, 0, SHH + .45)]
ss = f'<polygon points="{pts(en_)}" fill="{C["wallD"]}"/><polygon points="{pts(fr_)}" fill="{C["wall"]}"/>'
for k in range(1, 18):
    q0, q1 = P(Q(5.5 * k / 18, 2.5, 0)), P(Q(5.5 * k / 18, 2.5, SHH))
    ss += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#000" stroke-opacity=".15"/>'
# två gamla, lite risiga träportar i stället för fönster och ved
def _door(s0, s1, tilt=0.0, seed=0):
    rnd = random.Random(seed); d = ''
    d += f'<polygon points="{pts([Q(s0 - .06, 2.51, 0), Q(s1 + .06, 2.51, 0), Q(s1 + .06, 2.51, 1.82), Q(s0 - .06, 2.51, 1.82)])}" fill="#2a1f18"/>'
    d += f'<polygon points="{pts([Q(s0, 2.53, .03), Q(s1, 2.53, .03 + tilt), Q(s1, 2.53, 1.74 + tilt), Q(s0, 2.53, 1.74)])}" fill="{"#3a2c22" if NIGHT else "#7a5a40"}"/>'
    n = 6
    for k in range(1, n):
        sv = s0 + (s1 - s0) * k / n; q0, q1 = P(Q(sv, 2.54, .05 + tilt * k / n)), P(Q(sv, 2.54, 1.72 + tilt * k / n))
        d += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#3b2a1e" stroke-width="1.2"/>'
    for k in range(n):   # slitna, blekta plankor
        if rnd.random() < .45:
            a0 = s0 + (s1 - s0) * k / n; a1 = s0 + (s1 - s0) * (k + 1) / n; zt = rnd.uniform(.9, 1.6)
            d += f'<polygon points="{pts([Q(a0 + .02, 2.545, .05), Q(a1 - .02, 2.545, .05), Q(a1 - .02, 2.545, zt), Q(a0 + .02, 2.545, zt - .1)])}" fill="#a28a70" opacity=".35"/>'
    for z in (.35, 1.0, 1.5):   # tvärslåar
        q0, q1 = P(Q(s0 + .04, 2.55, z)), P(Q(s1 - .04, 2.55, z + tilt))
        d += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#5b4330" stroke-width="2.4"/>'
    for z in (.4, 1.4):  # rostiga gångjärn
        q0, q1 = P(Q(s0, 2.56, z)), P(Q(s0 + .35, 2.56, z))
        d += f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#7a3e1e" stroke-width="2"/>'
    return d
ss += _door(.7, 1.95, .04, 1) + _door(3.3, 4.6, -.06, 2)
sr = [Q(-.3, -.3, SHH + .5), Q(5.8, -.3, SHH + .5), Q(5.8, 2.9, SHH - .05), Q(-.3, 2.9, SHH - .05)]
ss += rpoly(sr, RF) + ribs(sr[0], sr[1], sr[2], sr[3], 20)
if not NIGHT: svg_bg.append(f'<polygon points="{pts([(p[0] + 1.2, p[1] + .9, 0) for p in [Q(0, 0), Q(5.5, 0), Q(5.5, 2.5), Q(0, 2.5)]])}" fill="{C["shadow"]}" filter="url(#bl)"/>')
add(depth(Q(2.75, 2.5, 0)), ss)

# lyktstolpe mellan stugorna
lp = m((262, 640))
q0, q1 = P((lp[0], lp[1], 0)), P((lp[0], lp[1], 3.0))
lamp = f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#222" stroke-width="3"/><rect x="{q1[0]-5:.1f}" y="{q1[1]-11:.1f}" width="10" height="12" fill="{"#ffd99a" if NIGHT else "#3a3a36"}"/>'
if NIGHT: lamp = f'<circle cx="{q1[0]:.1f}" cy="{q1[1]-5:.1f}" r="70" fill="url(#lampg)"/>' + lamp
add(depth((lp[0], lp[1], 0)), lamp)

# ---- träd ----
TREES = []   # (ritdjup, kronans cirklar) – för att låta elkabeln försvinna under träden
def tree(x, y, h, r):
    _tc = []
    base = (x, y, 0); top = (x, y, h)
    c = P(top); rr = r * S
    tr = P(base)
    s = f'<line x1="{tr[0]:.1f}" y1="{tr[1]:.1f}" x2="{c[0]:.1f}" y2="{c[1]:.1f}" stroke="#3b2f24" stroke-width="{max(2, rr * .09):.1f}"/>'
    rnd = random.Random(int(x * 100 + y * 7))
    for k in range(9):
        ang = rnd.uniform(0, 6.28); dd = rnd.uniform(0, rr * .6)
        cx, cy = c[0] + math.cos(ang) * dd, c[1] + math.sin(ang) * dd * .8
        _r = rr * rnd.uniform(.45, .7); _tc.append((cx, cy, _r))
        s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{_r:.1f}" fill="{rnd.choice(C["tree"])}"/>'
    for k in range(4):
        ang = rnd.uniform(3.4, 5.6); dd = rnd.uniform(rr * .2, rr * .55)
        s += f'<circle cx="{c[0] + math.cos(ang) * dd:.1f}" cy="{c[1] + math.sin(ang) * dd * .8:.1f}" r="{rr * .22:.1f}" fill="{C["treeH"]}" opacity=".7"/>'
    if not NIGHT:
        sp = P((x + h * .45, y + h * .3, 0))
        svg_bg.append(f'<ellipse cx="{sp[0]:.1f}" cy="{sp[1]:.1f}" rx="{rr * .9:.1f}" ry="{rr * .55:.1f}" fill="{C["shadow"]}" filter="url(#bl)"/>')
    add(depth(base) - h * .1, s); TREES.append((depth(base) - h * .1, _tc))

# fyll skogen utanför gläntan + några träd inne
def inside(pt, poly):
    x, y = pt; c = False
    for i in range(len(poly)):
        a, b = poly[i], poly[i - 1]
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
houses = [m((581, 486)), cen, H((SA0 + SA1) / 2, (SB0 + SB1) / 2)[:2]]
def bb(ps):
    q = [P(p) for p in ps]; xs = [a for a, _ in q]; ys = [b for _, b in q]
    return (min(xs) - 15, min(ys) - 15, max(xs) + 15, max(ys) + 15)
BBS = [bb([PL(x, y, z) for x in (0, 1430) for y in (60, 820) for z in (0, ridgeZ + 1)]), bb(KBOX), bb([H(a, b, z) for a in (SA0 - .4, SA1 + .4) for b in (SB0 - .4, SB1 + .5) for z in (0, 2.5)]), bb([(lp[0], lp[1], z) for z in (0, 3.2)])]
HDEP = max(depth(PL(1430, 820, 0)), max(depth(p) for p in KBOX), depth((lp[0], lp[1], 0))) + 2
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
def pb(ps):
    q = [P(p) for p in ps]; xs = [a for a, _ in q]; ys = [b for _, b in q]
    return [round(min(xs) / VW * 100, 1), round(min(ys) / VH * 100, 1), round((max(xs) - min(xs)) / VW * 100, 1), round((max(ys) - min(ys)) / VH * 100, 1)]
# ---- elslingan (ritas som animerat lager ovanpå bilden på webbsidan) ----
# Matningen kommer i marken nerifrån (under träden), förbi lyktstolpen, till elcentralen vid vecket på
# Barnens stuga. Därifrån i marken till huvudstugan, längs fasaden till den vita knuten vid verandan.
def _bez(p0, c, p1, n=28):   # kvadratisk kurva på marken
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1], 0) for t in [i / n for i in range(n + 1)]]
def _cub(p0, c1, c2, p1, n=40):
    return [tuple((1 - t) ** 3 * p0[k] + 3 * (1 - t) ** 2 * t * c1[k] + 3 * (1 - t) * t * t * c2[k] + t ** 3 * p1[k] for k in (0, 1)) + (0,) for t in [i / n for i in range(n + 1)]]
def _inside2(pt, poly):
    x, y = pt; c = False
    for i in range(len(poly)):
        a, b = poly[i], poly[i - 1]
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
def _d(ps): return 'M' + ' L'.join(f'{P(q)[0]:.1f} {P(q)[1]:.1f}' for q in ps)
_hid = lambda q: any(_inside2(P(q), [P(c) for c in pl]) for pl in KSIL)
_veck = K(BW + .35, AW + .75, 0)                     # i vecket, precis utanför takfoten (döljs bakom huset)
_j = H(.9, WID + .9, 0)                              # utanför huvudstugans västra hörn
_cc = ((_veck[0] + _j[0]) / 2 - v[0] * 1.6, (_veck[1] + _j[1]) / 2 - v[1] * 1.6)
_vm = _bez(_veck[:2], _cc, _j[:2], 60)
_k0 = next(i for i, q in enumerate(_vm) if not _hid(q))
_box = K(BW + .18, BL + .18, 0)                      # elcentralens punkt: vid marken, vid husknuten närmast vecket
_s0 = ground_at(VW * .372, VH * 1.06)                # under bildkanten
_s1 = (lp[0] - (lp[0] - _s0[0]) * .15 - u[0] * .9, lp[1] - (lp[1] - _s0[1]) * .15 - u[1] * .9)   # strax till vänster om lyktstolpen
_c2 = K(BW + 1.0, BL + 2.2, 0)
_supply = _cub(_s0, _s1, _c2[:2], _box[:2])
_wall = [K(BW + .18, BL - k * (BL - AW - .75) / 12, 0) for k in range(1, 13)]   # längs väggen bakom huset in i vecket
_main = _vm[1:]
_kn = H(RA0, WID + .05, 0)                           # nedre kanten på den vita knuten vid verandan
_end = [H(RA0 - .5, WID + .9, 0), H(RA0 - .12, WID + .55, 0), _kn]
# träd framför kabeln: kronorna döljer den så att den ser ut att gå i backen under träden
_tm = []
for dep, circ in TREES:
    for cx, cy, r in circ:
        if any(math.hypot(P(q)[0] - cx, P(q)[1] - cy) < r and dep < depth(q) for q in _supply):
            _tm.append(' '.join(f'{cx:.0f},{cy:.0f},{r:.0f}' for cx, cy, r in circ)); break
FLOW = {
    'trunk': _d(_supply + _wall + _main + _end),     # matning → elcentralen i vecket → huvudstugans knut
    'box': [round(P(_box)[0], 1), round(P(_box)[1], 1)],
    'mask': [' '.join(f'{x:.0f},{y:.0f}' for x, y in map(P, pl)) for pl in KSIL],
    'trees': _tm,
    'pole': ' '.join(f'{x:.1f},{y:.1f}' for x, y in [(P((lp[0], lp[1], 0))[0] - 2.5, P((lp[0], lp[1], 0))[1] + 2), (P((lp[0], lp[1], 0))[0] + 2.5, P((lp[0], lp[1], 0))[1] + 2), (P((lp[0], lp[1], 3.0))[0] + 6, P((lp[0], lp[1], 3.0))[1] - 12), (P((lp[0], lp[1], 3.0))[0] - 6, P((lp[0], lp[1], 3.0))[1] - 12)]),   # lyktstolpen står framför kabeln
}
print(json.dumps({'house': pb([PL(x, y, z) for x in (120, 1430) for y in (100, 760) for z in (0, ridgeZ)]), 'kids': pb(KBOX), 'flow': FLOW}))
