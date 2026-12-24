"""看主层随便一段（不带别的层速）。一段.py <输出> x0 y0 x1 y1 倍数（本地坐标）"""
import sys
from 标杆看 import *
o, a, b, c, d, k = sys.argv[1], *map(int, sys.argv[2:7]); im = NEW(); im.crop((a + T.X0, b + T.Y0, c + T.X0, d + T.Y0)).resize(((c - a) * k, (d - b) * k), 0).convert('RGB').save(o)
