import sys; sys.dont_write_bytecode=True
"""渠尾涨水要的底图：三屏，拿掉木盆、草堆、木箱、罐子。python3 -B 渠尾_拍底.py 放哪个夹"""
from pathlib import Path; S=sys.argv[1].rstrip("/")+"/"; C=str(Path(__file__).resolve().parents[3])+"/"; sys.path[:0]=[C+'tools/sand_town/暗渠整段',C+'../cloud_steam/tools']
import fresh; 老=fresh.walk; 丢={'渠尾的水草堆','渠尾的木盆','漂来的木箱','水边的罐一'}
def walk(*a,**k):
    w=老(*a,**k); w=dict(w); w['props']=[p for p in w['props'] if p['id'] not in 丢]; return w
fresh.walk=walk
import 看 as K
for t in ('noon','evening'):
    for x in (840,1300,1600): print(t,x,K.拍(S+f'底_{t}_{x}.png',x,-1121,t,净=True))
