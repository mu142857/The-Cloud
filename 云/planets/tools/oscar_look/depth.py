"""每一层离镜头多远：只有这一张表。横着竖着同一个数，不随位置变、不分段、不拿横坐标推竖坐标。
画面里的位置 = 站在喷泉前那一屏的位置 -（镜头 - 喷泉前的镜头）× 倍率。stage.py、replay.py 直接用，sky.gd 从导出的数据里读，自己不写数。"""
from oscar_mall import layout as L
HOME = (2160, 818)                                                     # 站在喷泉前（2360, 1040）的镜头左上角，各层在这一屏对齐
RATE = {"天": .05, "光": .18, "远": .22, "中": .32, "近": .46, "隔壁": .62, "塔": .78, "街": 1.0, "前": 1.32}      # 从后往前
BACK = ("天", "光", "远", "中", "近", "隔壁")                             # 铺满全城的几张底图；塔单独一张
CROWN = 96                                                             # 抬头看塔顶时镜头的上沿。mall.gd 的 CROWN_Y 是同一个数
def size(n): return round(480 + (L.W - 480) * RATE[n]) + 2, round(270 + (L.H - 270) * RATE[n]) + 2
def col(n, x): return round(HOME[0] * RATE[n]) + x                      # 喷泉前那一屏的第 x 列 → 图里第几列
def row(n, y): return round(HOME[1] * RATE[n]) + y
def at(n, cx, cy): return -round(cx * RATE[n]), -round(cy * RATE[n])     # 整张底图画在屏幕哪里
def tower(cx, cy, tx, ty, base=1040):
    """金楼那张图画在屏幕哪里。tx 是图里的中线，ty 是图顶的世界坐标"""
    k = RATE["塔"]; return round(L.MID - HOME[0] - (cx - HOME[0]) * k) - tx, round(ty - HOME[1] - (cy - HOME[1]) * k)
def front(cx, cy, x, dx, y, lv, w):
    """前景：主角站在 lv 那层、走到 x 时，它的中线在镜头正中往右 dx 格"""
    k = RATE["前"]; return round(240 + dx - (cx + 240 - x) * k - w / 2), round(y - (lv - L.FOOT[1]) - (cy - (lv - L.FOOT[1])) * k)
