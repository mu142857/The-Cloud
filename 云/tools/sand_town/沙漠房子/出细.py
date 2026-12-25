"""python 出细.py <文件夹> [gang mian pi …]：每栋一个文件夹，几张图加一张 说明.json。"""
import sys,json; from pathlib import Path; from PIL import Image; import numpy as np, importlib
sys.path.insert(0,str(Path(__file__).parent)); MODS=['细_下街一','细_下街二','细_上街','细_车马','细_茶铺','细_暗渠']
def 全(): d={}; [d.update(importlib.import_module(m).ALL) for m in MODS]; return d
def 出(out,ids):
    A=全()
    for i in ids or A:
        o,d=A[i](); p=Path(out)/i; p.mkdir(parents=True,exist_ok=True); x0,y0=d['at']
        if i=='mian': b=A[i](True)[0]['屋身']; m=(b!=o['屋身']).any(-1); b[~m]=0; o['补瓦']=b
        for k,a in o.items():
            if k[0]!='_': Image.fromarray(a).save(p/f'{k}.png')
        h=d.pop('窗'); W=o['窗'][...,3]>0; H,Wd=W.shape; L=lambda b: [b[0]-x0,b[1]-y0,b[2],b[3]]
        d['画布']=[Wd,H]; d['窗']=[L(b) for b in h.框 if W[max(b[1]-y0,0):b[1]-y0+b[3],max(b[0]-x0,0):b[0]-x0+b[2]].any()]; d['口']=[L(b) for b in d['口']]
        for k,n in(('一直亮','灯'),('傍晚','晚灯')): d[n]=[dict(灯=[c[0]-x0,c[1]-y0,r,s],谁=t) for c,r,s,t in d.pop(k)]
        (p/'说明.json').write_text(json.dumps(d,ensure_ascii=False,indent=1)); print(i,d['画布'],'窗',len(d['窗']))
if __name__=='__main__': 出(sys.argv[1],sys.argv[2:])
