# -*- coding: utf-8 -*-
from PIL import Image
from collections import Counter
im = Image.open("_xy_test_temp/参考图_美容室.png").convert("RGB")
W,H = im.size
px = im.load()
def hx(c): return "#%02X%02X%02X" % c

# 按钮行纵向扫描：x=30(应用/黄绿) x=85(删除/粉) 找色带
for label, x in [("应用x30",30), ("删除x85",85), ("保存x60",60)]:
    print("=== %s 纵向 y=160..190 ===" % label)
    prev=None
    for y in range(160,192):
        c=hx(px[x,y])
        if c!=prev:
            print("y=%3d %s"%(y,c)); prev=c

# 第二行保存按钮 y=305..325 x=60
print("\n=== 保存按钮 x=60 y=300..325 ===")
prev=None
for y in range(300,326):
    c=hx(px[60,y])
    if c!=prev: print("y=%3d %s"%(y,c)); prev=c

# 阴影横向：第2行角色(第2格x~175)脚下 y=270 横扫
print("\n=== 阴影横扫 y=270 x=140..215 ===")
for x in range(140,216,5):
    print("x=%3d %s"%(x,hx(px[x,270])))

def band(name, box, n=6):
    x0,y0,x1,y1=box
    c=Counter(px[x,y] for y in range(y0,y1) for x in range(x0,x1))
    print("%-20s -> %s"%(name,[(hx(rgb),cnt) for rgb,cnt in c.most_common(n)]))
print("\n=== 纯色块确认 ===")
band("btn_apply_yellow",(20,172,45,182))
band("btn_delete_pink",(70,172,100,182))
band("btn_save_blue",(35,312,95,320))
band("nameplate_dark",(130,149,205,158))
