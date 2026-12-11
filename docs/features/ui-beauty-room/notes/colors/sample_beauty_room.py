# -*- coding: utf-8 -*-
from PIL import Image
from collections import Counter
im = Image.open("_xy_test_temp/参考图_美容室.png").convert("RGB")
W,H = im.size
px = im.load()
def hx(c): return "#%02X%02X%02X" % c
def band(name, box, n=8):
    x0,y0,x1,y1 = box
    c = Counter(px[x,y] for y in range(y0,y1) for x in range(x0,x1))
    print("%-24s %-20s -> %s" % (name, str(box), [(hx(rgb),cnt) for rgb,cnt in c.most_common(n)]))

# 横扫 y=8（标题栏中段）每20px
print("=== 标题栏横扫 y=8 ===")
for x in range(0, W, 20):
    print("x=%3d %s" % (x, hx(px[x,8])))

print("\n=== 页签横扫 y=30 每8px (x=0..130) ===")
for x in range(0, 130, 8):
    print("x=%3d %s" % (x, hx(px[x,30])))

print("\n=== 关键矩形（修正坐标）===")
R = [
 ("title_bar",        (200, 4, 400, 14)),
 ("title_left",       (2,   4, 50,  14)),
 ("tab_pink_active",  (5,  24, 38,  38)),
 ("tab_gray1",        (45, 24, 72,  38)),
 ("tab_gray2",        (78, 24, 105, 38)),
 ("price_bg",         (500,24, 560, 38)),
 ("card_bg",          (130, 50, 200, 75)),
 ("card_border",      (114, 70, 117, 130)),
 ("nameplate_dark",   (130,149, 205,159)),
 ("btn_apply",        (12, 164, 45, 173)),
 ("btn_delete",       (70, 164, 100,173)),
 ("btn_save_row2",    (30, 310, 100,320)),
 ("shadow_area",      (150, 262, 210,275)),
]
for r in R: band(*r)

print("\n=== 阴影纵扫 x=175, y=258..278 ===")
for y in range(258, 279, 2):
    print("y=%3d %s" % (y, hx(px[175,y])))
