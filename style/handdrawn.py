# -*- coding: utf-8 -*-
"""Hand-drawn vector primitives: wobbly sampled outlines + Catmull-Rom paths."""
import math, random

def noise_seq(n, seed, amp):
    r = random.Random(seed)
    harm = [(r.uniform(0.35, 1.0) / (h + 1), r.uniform(0, 2 * math.pi), h + 1) for h in range(4)]
    out = []
    for i in range(n):
        t = 2 * math.pi * i / float(n)
        out.append(sum(w * math.sin(k * t + p) for (w, p, k) in harm))
    m = max(abs(v) for v in out) or 1.0
    return [amp * v / m for v in out]

def jitter(pts, seed, amp=0.75):
    n = len(pts); nz = noise_seq(n, seed, amp); out = []
    for i in range(n):
        x, y = pts[i]
        xp, yp = pts[(i - 1) % n]; xn, yn = pts[(i + 1) % n]
        tx, ty = xn - xp, yn - yp
        L = math.hypot(tx, ty) or 1.0
        out.append((x + (ty / L) * nz[i], y - (tx / L) * nz[i]))
    return out

def cr(pts):
    n = len(pts)
    d = "M %.2f,%.2f" % pts[0]
    for i in range(n):
        p0 = pts[(i - 1) % n]; p1 = pts[i]; p2 = pts[(i + 1) % n]; p3 = pts[(i + 2) % n]
        d += " C %.2f,%.2f %.2f,%.2f %.2f,%.2f" % (
            p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0,
            p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0,
            p2[0], p2[1])
    return d + " Z"

def shape(pts, seed, amp=0.7):
    return cr(jitter(pts, seed, amp))

# ---- samplers (return point lists) ----
def s_circle(cx, cy, r, n=26, squash=1.0):
    return [(cx + r * math.cos(2 * math.pi * i / n),
             cy + r * squash * math.sin(2 * math.pi * i / n)) for i in range(n)]

def s_edge(a, b, n):
    return [(a[0] + (b[0] - a[0]) * i / float(n), a[1] + (b[1] - a[1]) * i / float(n)) for i in range(n)]

def s_quad(a, b, c, d, n=5):
    p = []
    for u, v in ((a, b), (b, c), (c, d), (d, a)):
        p += s_edge(u, v, n)
    return p

def s_band(p0, p1, w0, w1, n=7):
    """Tapered band from p0 (half-width w0) to p1 (half-width w1)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1.0
    px, py = -dy / L, dx / L
    a = (p0[0] - px * w0, p0[1] - py * w0); b = (p0[0] + px * w0, p0[1] + py * w0)
    c = (p1[0] + px * w1, p1[1] + py * w1); d = (p1[0] - px * w1, p1[1] - py * w1)
    return s_quad(a, b, c, d, n)

def s_rrect(x0, y0, x1, y1, rtl, rtr, rbr, rbl, n=4):
    """Rounded rectangle sampled clockwise from the top-left."""
    def arc(cx, cy, r, a0, a1):
        return [(cx + r * math.cos(a0 + (a1 - a0) * i / float(n)),
                 cy + r * math.sin(a0 + (a1 - a0) * i / float(n))) for i in range(n + 1)]
    p = []
    p += s_edge((x0 + rtl, y0), (x1 - rtr, y0), 4)
    if rtr: p += arc(x1 - rtr, y0 + rtr, rtr, -math.pi / 2, 0)
    p += s_edge((x1, y0 + rtr), (x1, y1 - rbr), 4)
    if rbr: p += arc(x1 - rbr, y1 - rbr, rbr, 0, math.pi / 2)
    p += s_edge((x1 - rbr, y1), (x0 + rbl, y1), 4)
    if rbl: p += arc(x0 + rbl, y1 - rbl, rbl, math.pi / 2, math.pi)
    p += s_edge((x0, y1 - rbl), (x0, y0 + rtl), 4)
    if rtl: p += arc(x0 + rtl, y0 + rtl, rtl, math.pi, 1.5 * math.pi)
    return p

def qbez(a, c, b, n):
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1])
            for t in [i / float(n) for i in range(n)]]

def s_hat(bl, br, tip, bulge=0.18, n=10):
    """Cone/hat: base-left -> tip -> base-right -> back along the base."""
    def side(a, b, sgn):
        mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        return qbez(a, (mx - sgn * dy / L * bulge * L, my + sgn * dx / L * bulge * L), b, n)
    return side(bl, tip, 1) + side(tip, br, 1) + s_edge(br, bl, 5)

def s_scallop(x0, x1, ytop, ybot, bumps=4, n=6):
    """Beard-like blob: straight top, bowed sides, scalloped bottom."""
    p = s_edge((x0, ytop), (x0 - 2.5, ytop + (ybot - ytop) * 0.55), 5)
    p += s_edge((x0 - 2.5, ytop + (ybot - ytop) * 0.55), (x0 + 2.0, ybot - 4), 4)
    w = (x1 - x0 - 4.0) / float(bumps)
    for i in range(bumps):
        a = (x0 + 2.0 + i * w, ybot - 4)
        b = (x0 + 2.0 + (i + 1) * w, ybot - 4)
        p += qbez(a, ((a[0] + b[0]) / 2.0, ybot + 4.5), b, n)
    p += s_edge((x1 - 2.0, ybot - 4), (x1 + 2.5, ytop + (ybot - ytop) * 0.55), 4)
    p += s_edge((x1 + 2.5, ytop + (ybot - ytop) * 0.55), (x1, ytop), 5)
    p += s_edge((x1, ytop), (x0, ytop), 5)
    return p

# ---------------------------------------------------------------
# 컷아웃(오려내는 인쇄물) 3겹 테두리
# ---------------------------------------------------------------
def cutout_layers(use_id, mode="color",
                  cut="#C98F4E", rim="#FFF8E9", ink="#2E2A28"):
    """실루엣 그룹을 세 번 겹쳐서 재단선 + 크림 테두리를 만들어요.
    sil 그룹에는 '윤곽을 이루는 도형'만 넣고, 색/선은 여기서 입혀요."""
    u = ('<use xlink:href="#%s" href="#%s" fill="%s" stroke="%s" '
         'stroke-width="%s" stroke-linejoin="round"/>')
    if mode == "line":          # 색칠용(흑백 선화)
        return (u % (use_id, use_id, ink, ink, "4.4")) + \
               (u % (use_id, use_id, "#FFFFFF", "#FFFFFF", "2.7"))
    return (u % (use_id, use_id, cut, cut, "5.8")) + \
           (u % (use_id, use_id, rim, rim, "4.0"))


def stitch(path_d, cx, cy, ink="#B86A3C", scale=0.88, dash="1.5 2.1", w=0.6):
    """박음질 점선. 같은 도형을 살짝 줄여서 점선으로 한 번 더 그려요."""
    return ('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" '
            'stroke-dasharray="%s" stroke-linecap="round" '
            'transform="translate(%.2f,%.2f) scale(%.3f) translate(%.2f,%.2f)"/>'
            % (path_d, ink, w, dash, cx, cy, scale, -cx, -cy))
