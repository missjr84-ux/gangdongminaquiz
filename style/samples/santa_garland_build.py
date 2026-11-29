# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from santa2 import SUITS, POSES, santa

S = 0.80
VBW, VBH = 114.0, 166.0
CW, CH = VBW * S, VBH * S
COLS, ROWS = 2, 2
X0 = (210.0 - CW * COLS) / 2.0
Y0 = 15.0
FONT = "Jua, Noto Sans CJK KR, sans-serif"
PAIRS = [(i, SUITS[i], POSES[i % len(POSES)]) for i in range(len(SUITS))]

def page(items, title, pno, ptot, line):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
         'width="210mm" height="297mm" viewBox="0 0 210 297">',
         '<rect width="210" height="297" fill="#FFFFFF"/>',
         '<text x="14" y="10" font-family="%s" font-size="4.2" fill="#3A3A3A">%s</text>' % (FONT, title),
         '<text x="196" y="10" text-anchor="end" font-family="%s" font-size="4.2" fill="#3A3A3A">%d / %d</text>' % (FONT, pno, ptot),
         '<path d="M 14,12.2 L 196,12.2" stroke="#BBBBBB" stroke-width="0.35"/>']
    for n, (gi, suit, pose) in enumerate(items):
        X = X0 + (n % COLS) * CW
        Y = Y0 + (n // COLS) * CH
        o.append('<g transform="translate(%.3f,%.3f) scale(%.4f) translate(7,7)">%s</g>'
                 % (X, Y, S, santa(suit, pose, gi, line)))
        o.append('<text x="%.2f" y="%.2f" text-anchor="middle" font-family="%s" font-size="3.4" fill="#9A9A9A">%s · %s</text>'
                 % (X + CW / 2.0, Y + CH - 1.5, FONT, pose["ko"], suit["ko"]))
    o.append('<path d="M 14,283 L 196,283" stroke="#BBBBBB" stroke-width="0.35"/>')
    o.append('<text x="14" y="289.5" font-family="%s" font-size="4" fill="#4A4A4A">'
             '바깥 테두리를 따라 오리고, 두 손 동그라미에 펀치로 구멍을 뚫어 끈을 끼워요</text>' % FONT)
    o.append('<text x="196" y="289.5" text-anchor="end" font-family="%s" font-size="4" fill="#8A8A8A">강동미나 뮤엠영어</text>' % FONT)
    return "".join(o) + '</svg>'

def build(line, tag, title):
    per = COLS * ROWS
    pages = [PAIRS[i:i + per] for i in range(0, len(PAIRS), per)]
    out = []
    for n, ch in enumerate(pages, 1):
        f = "/home/claude/garland/%s_p%d.svg" % (tag, n)
        open(f, "w").write(page(ch, title, n, len(pages), line))
        out.append(f)
    return out

if __name__ == "__main__":
    a = build(False, "c2", "산타 가랜드 도안 · 컬러")
    b = build(True, "l2", "산타 가랜드 도안 · 색칠용")
    print("\n".join(a + b))
