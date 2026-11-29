# -*- coding: utf-8 -*-
"""Hand-painted look Santa cut-outs, 6 poses x 8 suits."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from handdrawn import (shape, jitter, cr, s_circle, s_edge, s_quad, s_band,
                  s_rrect, s_hat, s_scallop, qbez)

FUR, FACE, NOSE = "#FDF8EC", "#F6C7A2", "#C5736A"
DARK, BELT, GOLD = "#5C3C32", "#4B2F27", "#E8B65C"
INK, CUT, RIM = "#2E2A28", "#C98F4E", "#FFF8E9"
OUT = "#B86A3C"          # warm hand-drawn outline
BLUSH = "#EFA293"

SUITS = [
    dict(ko="물결",   pat="squiggle", coat="#C4433C", acc="#FDF8EC"),
    dict(ko="체크",   pat="plaid",    coat="#B23A30", acc="#EDC45E"),
    dict(ko="삼각",   pat="tri",      coat="#4E52A2", acc="#9FD3EF"),
    dict(ko="하트",   pat="heart",    coat="#CE4B48", acc="#FAE9CF"),
    dict(ko="눈꽃",   pat="snow",     coat="#306B51", acc="#FDF8EC"),
    dict(ko="땡땡이", pat="dot",      coat="#8E3C54", acc="#EDBA5E"),
    dict(ko="지그재그", pat="zig",    coat="#BC3B38", acc="#FDF8EC"),
    dict(ko="동그라미", pat="ring",   coat="#3E6FA0", acc="#FDF8EC"),
]

# pose: mitten centres, shoulder joints, hat (base-l, base-r, tip, bulge), legs (hip_x, ankle_x)
POSES = [
    dict(ko="만세",   mL=(10, 17), mR=(90, 17), sL=(27, 76), sR=(73, 76), aw=8.4,
         hat=((34, 47), (66, 47), (50, 12), 0.16), legs=[(39, 36), (61, 64)]),
    dict(ko="쭉",     mL=(18, 10), mR=(82, 10), sL=(29, 75), sR=(71, 75), aw=8.0,
         hat=((35, 47), (65, 47), (57, 14), 0.18), legs=[(39, 39), (61, 61)]),
    dict(ko="기우뚱", mL=(8, 24),  mR=(89, 10), sL=(27, 76), sR=(72, 76), aw=8.4,
         hat=((34, 47), (65, 47), (43, 11), 0.18), legs=[(38, 32), (60, 62)]),
    dict(ko="폴짝",   mL=(12, 10), mR=(88, 24), sL=(28, 75), sR=(72, 75), aw=8.2,
         hat=((33, 47), (67, 47), (57, 20), 0.30), legs=[(39, 30), (61, 70)]),
    dict(ko="활짝",   mL=(6, 25),  mR=(94, 25), sL=(26, 77), sR=(74, 77), aw=8.6,
         hat=((36, 47), (64, 47), (50, 9), 0.12), legs=[(37, 27), (63, 73)]),
    dict(ko="씰룩",   mL=(15, 12), mR=(85, 22), sL=(29, 76), sR=(71, 76), aw=8.2,
         hat=((34, 47), (66, 47), (44, 13), 0.22), legs=[(39, 33), (61, 67, -9)]),
]

HEAD_C, HEAD_R = (50, 55), 18.5

def s_brim():
    """Fur band at the base of the hat, bowed gently over the skull."""
    p  = qbez((31.5, 38.5), (50, 33.0), (68.5, 38.5), 12)
    p += s_edge((68.5, 38.5), (68.5, 47.5), 2)
    p += qbez((68.5, 47.5), (50, 42.0), (31.5, 47.5), 12)
    p += s_edge((31.5, 47.5), (31.5, 38.5), 2)
    return p

def s_beard(x0=34.5, x1=65.5, ytop=46.5, ybot=82.0, bumps=4):
    p = qbez((x0, ytop), (x0 - 3.8, ytop + 17), (x0 + 1.5, ybot - 5), 8)
    w = (x1 - x0 - 3.0) / float(bumps)
    for i in range(bumps):
        a = (x0 + 1.5 + i * w, ybot - 5); b = (x0 + 1.5 + (i + 1) * w, ybot - 5)
        p += qbez(a, ((a[0] + b[0]) / 2.0, ybot + 5), b, 6)
    p += qbez((x1 - 1.5, ybot - 5), (x1 + 3.8, ytop + 17), (x1, ytop), 8)
    p += qbez((x1, ytop), (50, ytop + 21), (x0, ytop), 12)
    return p

def s_body():
    L = [(29, 62), (26, 72), (22.5, 86), (21.5, 99), (24, 108)]
    R = [(76, 108), (78.5, 99), (77.5, 86), (74, 72), (71, 62)]
    p = []
    for i in range(len(L) - 1):
        p += s_edge(L[i], L[i + 1], 3)
    p += s_edge(L[-1], R[0], 8)
    for i in range(len(R) - 1):
        p += s_edge(R[i], R[i + 1], 3)
    p += s_edge(R[-1], L[0], 8)
    return p

def tip_out(bl, br, tip, d=5.0):
    """Point a little beyond the hat tip, along the hat axis (for the pom-pom)."""
    bx, by = (bl[0] + br[0]) / 2.0, (bl[1] + br[1]) / 2.0
    vx, vy = tip[0] - bx, tip[1] - by
    L = math.hypot(vx, vy) or 1.0
    return (tip[0] + vx / L * d, tip[1] + vy / L * d)

# ---------------- pattern ----------------
def pattern(kind, acc, line, seed):
    k = 1.6 if line else 1.0
    col, fil = (INK, "none") if line else (acc, acc)
    sw = (0.85 if line else 1.45) / k
    XM, YM = int(108 / k) + 12, int(162 / k) + 12
    rr = random.Random(seed)
    j = lambda m=1.3: rr.uniform(-m, m)
    o = []
    if kind == "squiggle":
        for y in range(8, YM, 9):
            d = "M -4,%.1f" % (y + j())
            for _ in range(0, XM, 8):
                d += " q 2,%.1f 4,0 q 2,%.1f 4,0" % (-4 + j(0.8), 4 + j(0.8))
            o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round"/>' % (d, col, sw))
    elif kind == "plaid":
        w = sw + (0 if line else 0.9)
        for x in range(2, XM, 11):
            o.append('<path d="M %.1f,-4 L %.1f,%d" stroke="%s" stroke-width="%.2f" fill="none"/>' % (x + j(), x + j(), YM, col, w))
        for y in range(2, YM, 11):
            o.append('<path d="M -4,%.1f L %d,%.1f" stroke="%s" stroke-width="%.2f" fill="none"/>' % (y + j(), XM, y + j(), col, w))
        if not line:
            for x in range(7, XM, 11):
                o.append('<path d="M %.1f,-4 L %.1f,%d" stroke="#F6EFE0" stroke-width="0.5" fill="none"/>' % (x + j(), x + j(), YM))
            for y in range(7, YM, 11):
                o.append('<path d="M -4,%.1f L %d,%.1f" stroke="#F6EFE0" stroke-width="0.5" fill="none"/>' % (y + j(), XM, y + j()))
    elif kind == "tri":
        for i, y in enumerate(range(6, YM, 12)):
            for x in range(2 + (6 if i % 2 else 0), XM, 12):
                X, Y = x + j(), y + j()
                o.append('<path d="M %.1f,%.1f L %.1f,%.1f L %.1f,%.1f Z" fill="%s" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"/>'
                         % (X, Y + 6.2, X + 3.1, Y, X + 6.2, Y + 6.2, fil, col, sw))
    elif kind == "heart":
        for i, y in enumerate(range(6, YM, 13)):
            for x in range(2 + (6 if i % 2 else 0), XM, 13):
                X, Y = x + j(), y + j()
                o.append('<path d="M %.1f,%.1f c -1.7,-2.5 -5.2,-0.9 -5.2,2 c 0,2.6 3.4,4.6 5.2,6.6 '
                         'c 1.8,-2 5.2,-4 5.2,-6.6 c 0,-2.9 -3.5,-4.5 -5.2,-2 Z" fill="%s" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"/>'
                         % (X, Y, fil, col, sw))
    elif kind == "snow":
        for i, y in enumerate(range(6, YM, 11)):
            for x in range(2 + (5 if i % 2 else 0), XM, 11):
                X, Y = x + j(), y + j()
                o.append('<path d="M %.1f,%.1f v 7.2 M %.1f,%.1f h 7.2 M %.1f,%.1f l 5.1,5.1 M %.1f,%.1f l 5.1,-5.1" '
                         'stroke="%s" stroke-width="%.2f" stroke-linecap="round" fill="none"/>'
                         % (X, Y - 3.6, X - 3.6, Y, X - 2.55, Y - 2.55, X - 2.55, Y + 2.55, col, sw))
    elif kind == "dot":
        for i, y in enumerate(range(6, YM, 10)):
            for x in range(2 + (5 if i % 2 else 0), XM, 10):
                o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%.2f"/>'
                         % (x + j(), y + j(), 2.2 + rr.uniform(-0.3, 0.3), fil, col, sw))
    elif kind == "zig":
        for y in range(6, YM, 10):
            d = "M -4,%.1f" % (y + j())
            for _ in range(0, XM, 8):
                d += " l 4,%.1f l 4,%.1f" % (-3.4 + j(0.6), 3.4 + j(0.6))
            o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round"/>' % (d, col, sw))
    elif kind == "ring":
        for i, y in enumerate(range(6, YM, 11)):
            for x in range(2 + (5 if i % 2 else 0), XM, 11):
                o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="%.2f"/>'
                         % (x + j(), y + j(), 3.0 + rr.uniform(-0.3, 0.3), col, sw))
    return '<g transform="scale(%.3f)">%s</g>' % (k, "".join(o))

# ---------------- one santa ----------------
def santa(suit, pose, idx, line):
    uid = "n%d%s" % (idx, "L" if line else "C")
    rr = random.Random(idx * 97 + 11)
    sd = lambda n: idx * 1000 + n
    A = 0.65                                     # wobble amplitude

    coat = "#FFFFFF" if line else suit["coat"]
    fur  = "#FFFFFF" if line else FUR
    face = "#FFFFFF" if line else FACE
    dark = "#FFFFFF" if line else DARK
    belt = "#FFFFFF" if line else BELT
    gold = "#FFFFFF" if line else GOLD
    nose = "#FFFFFF" if line else NOSE
    oc   = INK if line else OUT
    def st(w=0.9):
        return ' stroke="%s" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round"' % (oc, (1.05 if line else w))

    bl, br, tip, bulge = pose["hat"]
    pom = tip_out(bl, br, tip, 1.4)
    armL = s_band(pose["mL"], pose["sL"], pose["aw"], pose["aw"] + 1.4)
    armR = s_band(pose["mR"], pose["sR"], pose["aw"], pose["aw"] + 1.4)
    cufL = s_band(pose["mL"], pose["sL"], pose["aw"] + 0.9, pose["aw"] + 0.9, 4)
    cufR = s_band(pose["mR"], pose["sR"], pose["aw"] + 0.9, pose["aw"] + 0.9, 4)

    def cuff(m, s, w):
        dx, dy = s[0] - m[0], s[1] - m[1]
        a = (m[0] + dx * 0.10, m[1] + dy * 0.10)
        b = (m[0] + dx * 0.24, m[1] + dy * 0.24)
        return s_band(a, b, w + 1.0, w + 1.1, 4)

    legs, boots = [], []
    for leg in pose["legs"]:
        hx, ax = leg[0], leg[1]
        dy = leg[2] if len(leg) > 2 else 0          # 다리 들기
        legs.append(s_band((hx, 102), (ax, 131 + dy), 8.6, 9.0, 5))
        boots.append(s_rrect(ax - 10, 127 + dy, ax + 10, 150 + dy, 2.5, 2.5, 7.5, 7.5))

    P = dict(
        body=s_body(), head=s_circle(HEAD_C[0], HEAD_C[1], HEAD_R, 26, 0.98),
        hat=s_hat(bl, br, tip, bulge), pom=s_circle(pom[0], pom[1], 6.6, 18),
        beard=s_beard(),
        mitL=s_circle(pose["mL"][0], pose["mL"][1], 9.6, 18),
        mitR=s_circle(pose["mR"][0], pose["mR"][1], 9.6, 18),
        hem=s_rrect(21.5, 100, 78.5, 109, 2, 2, 3, 3),
    )
    d = {k: shape(v, sd(i), A) for i, (k, v) in enumerate(sorted(P.items()))}
    d_armL, d_armR = shape(armL, sd(40), A), shape(armR, sd(41), A)
    d_legs = [shape(v, sd(50 + i), A) for i, v in enumerate(legs)]
    d_boots = [shape(v, sd(60 + i), A) for i, v in enumerate(boots)]
    d_brim = shape(s_brim(), sd(70), 0.45)
    d_cufL = shape(cuff(pose["mL"], pose["sL"], pose["aw"]), sd(71), 0.4)
    d_cufR = shape(cuff(pose["mR"], pose["sR"], pose["aw"]), sd(72), 0.4)

    sil = ([d_boots[0], d_boots[1], d_legs[0], d_legs[1], d["body"], d["hem"],
            d_armL, d_armR, d["mitL"], d["mitR"], d["head"], d["hat"], d["pom"], d["beard"]])

    g = ['<defs><g id="sil-%s">%s</g>' % (uid, "".join('<path d="%s"/>' % p for p in sil))]
    g.append('<clipPath id="coat-%s">%s</clipPath>' % (uid, "".join(
        '<path d="%s"/>' % p for p in [d["body"], d_armL, d_armR] + d_legs)))
    g.append('<clipPath id="hat-%s"><path d="%s"/></clipPath>' % (uid, d["hat"]))
    g.append('<clipPath id="body-%s"><path d="%s"/></clipPath>' % (uid, d["body"]))
    g.append('<clipPath id="head-%s"><path d="%s"/></clipPath>' % (uid, d["head"]))
    g.append('<clipPath id="aL-%s"><path d="%s"/><path d="%s"/></clipPath>' % (uid, d_armL, d["mitL"]))
    g.append('<clipPath id="aR-%s"><path d="%s"/><path d="%s"/></clipPath>' % (uid, d_armR, d["mitR"]))
    g.append('<clipPath id="bd-%s"><path d="%s"/></clipPath>' % (uid, d["beard"]))
    g.append('</defs>')

    u = '<use xlink:href="#sil-%s" href="#sil-%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>'
    if line:
        g.append(u % (uid, uid, INK, INK, "4.4"))
        g.append(u % (uid, uid, "#FFFFFF", "#FFFFFF", "2.7"))
    else:
        g.append(u % (uid, uid, CUT, CUT, "5.8"))
        g.append(u % (uid, uid, RIM, RIM, "4.0"))

    P_ = lambda dd, f, w=0.9: '<path d="%s" fill="%s"%s/>' % (dd, f, st(w))
    # legs + boots
    for i in (0, 1):
        g.append(P_(d_boots[i], dark))
        g.append(P_(d_legs[i], coat))
    g.append(P_(d["body"], coat))
    g.append(P_(d_armL, coat)); g.append(P_(d_armR, coat))
    g.append('<g clip-path="url(#coat-%s)">%s</g>' % (uid, pattern(suit["pat"], suit["acc"], line, idx * 31 + 7)))
    for dd in [d_legs[0], d_legs[1], d["body"], d_armL, d_armR]:
        g.append('<path d="%s" fill="none"%s/>' % (dd, st(0.95)))
    # mittens, cuffs
    g.append(P_(d["mitL"], dark)); g.append(P_(d["mitR"], dark))
    for cid, dd in (("aL", d_cufL), ("aR", d_cufR)):
        g.append('<g clip-path="url(#%s-%s)">%s</g>' % (cid, uid, P_(dd, fur, 0.8)))
    # belt, buckle, hem
    g.append('<g clip-path="url(#body-%s)">%s</g>' % (uid, P_(shape(s_rrect(18, 88, 82, 100, 1, 1, 1, 1), sd(80), 0.4), belt)))
    g.append('<g clip-path="url(#body-%s)"><path d="%s" fill="none" stroke="%s" stroke-width="0.7" stroke-dasharray="0.4 2.4" stroke-linecap="round"/></g>'
             % (uid, "M 19,96.5 L 81,96.5", "#FFFFFF" if line else "#C6A58F"))
    g.append(P_(shape(s_rrect(43, 87.5, 57, 101.5, 2.4, 2.4, 2.4, 2.4), sd(81), 0.35), gold, 0.85))
    g.append(P_(shape(s_rrect(46.6, 91, 53.4, 98, 1.2, 1.2, 1.2, 1.2), sd(82), 0.3), belt, 0.7))
    g.append(P_(d["hem"], fur))
    g.append('<path d="%s" fill="none" stroke="%s" stroke-width="0.65" stroke-dasharray="1.6 2.2" stroke-linecap="round" transform="translate(50,104.5) scale(0.93) translate(-50,-104.5)"/>'
             % (d["hem"], oc))
    # head + hat
    g.append(P_(d["head"], face))
    g.append(P_(d["hat"], coat))
    g.append('<g clip-path="url(#hat-%s)">%s</g>' % (uid, pattern(suit["pat"], suit["acc"], line, idx * 31 + 7)))
    g.append('<path d="%s" fill="none"%s/>' % (d["hat"], st(0.95)))
    g.append('<g clip-path="url(#head-%s)">%s</g>' % (uid, P_(d_brim, fur, 0.85)))
    g.append(P_(d["pom"], fur))
    # face
    if not line:
        for cx in (35.5, 64.5):
            g.append('<ellipse cx="%.1f" cy="60" rx="4.2" ry="3.2" fill="%s" opacity="0.6"/>' % (cx, BLUSH))
    ex = rr.uniform(-0.6, 0.6)
    for cx in (42.2 + ex, 57.8 + ex):
        g.append('<circle cx="%.2f" cy="53.6" r="2.15" fill="%s"/>' % (cx, INK))
        if not line:
            g.append('<circle cx="%.2f" cy="52.8" r="0.65" fill="#FFFFFF"/>' % (cx + 0.7))
    g.append(P_(d["beard"], fur, 0.95))
    if not line:   # brush strokes in the beard
        g.append('<g clip-path="url(#bd-%s)">' % uid)
        for i in range(5):
            y = 62 + i * 4.2 + rr.uniform(-0.8, 0.8)
            g.append('<path d="M %.1f,%.1f Q 50,%.1f %.1f,%.1f" fill="none" stroke="#EFE4CF" stroke-width="0.8" stroke-linecap="round" opacity="0.85"/>'
                     % (35 + rr.uniform(0, 3), y, y + 3.4, 65 - rr.uniform(0, 3), y))
        g.append('</g>')
    g.append('<path d="%s" fill="%s"%s/>' % (
        shape([(50, 64.6)] + qbez((50, 64.6), (41.5, 59.5), (38.6, 66.0), 7) +
              qbez((38.6, 66.0), (37.6, 73.2), (44.0, 72.6), 7) +
              qbez((44.0, 72.6), (48.6, 71.6), (50, 66.0), 6) +
              qbez((50, 66.0), (51.4, 71.6), (56.0, 72.6), 6) +
              qbez((56.0, 72.6), (62.4, 73.2), (61.4, 66.0), 7) +
              qbez((61.4, 66.0), (58.5, 59.5), (50, 64.6), 7), sd(90), 0.3), fur, st(0.85)))
    g.append(P_(shape(s_circle(50, 60.4, 5.4, 16), sd(91), 0.35), nose, 0.85))
    if not line:
        g.append('<circle cx="48.3" cy="58.8" r="1.35" fill="#FFFFFF" opacity="0.55"/>')
    # boot stitching
    for i in (0, 1):
        ax = pose["legs"][i][1]
        by = 138.5 + (pose["legs"][i][2] if len(pose["legs"][i]) > 2 else 0)
        g.append('<path d="%s" fill="none" stroke="%s" stroke-width="0.6" stroke-dasharray="1.5 2.1" stroke-linecap="round" '
                 'transform="translate(%.1f,%.1f) scale(0.82) translate(%.1f,%.1f)"/>' % (d_boots[i], oc, ax, by, -ax, -by))
    # punch holes
    for m in (pose["mL"], pose["mR"]):
        g.append('<path d="%s" fill="%s" stroke="%s" stroke-width="0.85"/>'
                 % (shape(s_circle(m[0], m[1], 3.1, 14), sd(95) + int(m[0]), 0.22),
                    "#FFFFFF" if line else RIM, INK if line else "#43291F"))
    return "".join(g)
