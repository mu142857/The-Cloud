"""深井的光：左 改前盖着、中 现在盖着、右 推开。光柱用 art/sun 里烘好的。python3 -B 深井看.py"""
import sys; from pathlib import Path; R=Path(__file__).resolve().parents[4]; G=R/'cloud_steam'; sys.path.insert(0,str(G/'tools'))
C=(2700,-1390); import json
from PIL import Image
W=Image.new('RGB',(1456,1092),(12,8,8)); S=json.loads((G/'art/sun/sheets.json').read_text())
for j,段 in enumerate(('noon','evening')):
    for i,(开,亮) in enumerate(((0,1),(0,0),(1,1))):
        for k in ('town_map','fresh','crowd_spots','swing','hang_rest','hang_sim','hang_town'): sys.modules.pop(k,None)
        sys.argv=['town_map.py','屏',*map(str,C),'--newlook','--时段',段]+['--通']*开; import town_map as T
        T.J['wide']=[w for w in T.J['wide'] if w['layer']!='光柱']; W0=T.wides
        def wides(im,s,o):
            W0(im,s,o)
            if s==[['main',5]]:
                for n,q in S.items():
                    if not n.startswith('taowa_sand_qu_x') or n.endswith('水') or '水闸' in n or '深井' in n and not 亮: continue
                    f=G/'art/sun'/(n+'_光.png'); f=f if f.exists() else G/'art/sun'/('taowa_sand_qu_x2_光_深井.png'); t=Image.open(f).convert('RGBA')
                    if 段=='evening': t=T.beam(t,{'layer':'','at':q[:2]})
                    T.put(im,t,q[0]-T.X0,q[1]-T.Y0,True)
        T.wides=wides; x,y=C[0]-T.X0,C[1]-T.Y0; W.paste(T.whole(False).crop((x,y,x+480,y+270)).convert('RGB').crop((120,0,360,270)).resize((480,540),0),(i*488,j*548))
W.save(R/'云/art/sand_town/街影/对照_深井.png')
