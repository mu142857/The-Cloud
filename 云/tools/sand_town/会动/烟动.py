"""烟的动图：真的整屏里飘。python3 -B 烟动.py 临时夹（里头要有 town_map 出的 y1/y1e/y3/y4/y2…）"""
import sys; from 动图 import *
T=sys.argv[1]+'/'
def 屏(f,x,y,n,晚=False):
    im=Image.open(T+f+'.png').convert('RGBA'); J=json.loads((O/'烟/烟.json').read_text()); o=Image.new('RGBA',im.size)
    for e in J: o=放(o,e,n,x,y,O/'烟')
    if 晚: a=np.array(o); a[...,:3]=np.round(a[...,:3]*np.array((1.,.80,.66))); o=Image.fromarray(a)
    im.alpha_composite(o); return im
