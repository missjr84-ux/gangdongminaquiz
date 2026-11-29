# -*- coding: utf-8 -*-
"""산타 가랜드 좌표 검사 — 그림 안 보고 숫자로만 확인해요."""
import sys, os
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from santa_garland import POSES, SUITS, santa
import math

BOOT_HW, POM_R, MIT_R, VB = 10.0, 6.6, 9.6, (-7, -7, 107, 159)
bad = []
for i, p in enumerate(POSES):
    a = [l[1] for l in p["legs"]]
    if abs(a[0] - a[1]) < 2 * BOOT_HW + 1:
        bad.append("%s: 신발 겹침 (발목 간격 %.0f, 필요 %.0f)" % (p["ko"], abs(a[0]-a[1]), 2*BOOT_HW+1))
    bl, br, tip, _ = p["hat"]
    bx, by = (bl[0]+br[0])/2.0, (bl[1]+br[1])/2.0
    v = (tip[0]-bx, tip[1]-by); L = math.hypot(*v)
    pom = (tip[0]+v[0]/L*1.4, tip[1]+v[1]/L*1.4)
    for m, nm in ((p["mL"], "왼손"), (p["mR"], "오른손")):
        if math.hypot(pom[0]-m[0], pom[1]-m[1]) < POM_R + MIT_R + 2:
            bad.append("%s: 방울이 %s 장갑에 붙음" % (p["ko"], nm))
    for x in [l[1]-BOOT_HW for l in p["legs"]] + [p["mL"][0]-MIT_R]:
        if x - 3 < VB[0]: bad.append("%s: 왼쪽 밖으로 나감 (%.1f)" % (p["ko"], x))
    for x in [l[1]+BOOT_HW for l in p["legs"]] + [p["mR"][0]+MIT_R]:
        if x + 3 > VB[2]: bad.append("%s: 오른쪽 밖으로 나감 (%.1f)" % (p["ko"], x))

for i, suit in enumerate(SUITS):
    for mode in (False, True):
        svg = santa(suit, POSES[i % len(POSES)], i, mode)
        if "nan" in svg or "inf" in svg:
            bad.append("%s: 좌표에 nan/inf" % suit["ko"]); continue
        try:
            ET.fromstring('<svg xmlns="http://www.w3.org/2000/svg" '
                          'xmlns:xlink="http://www.w3.org/1999/xlink">%s</svg>' % svg)
        except ET.ParseError as e:
            bad.append("%s: XML 깨짐 — %s" % (suit["ko"], e))

print("\n".join(bad) if bad else "통과 — 겹침·이탈·문법 이상 없음 (%d자세 %d무늬)" % (len(POSES), len(SUITS)))
sys.exit(1 if bad else 0)
