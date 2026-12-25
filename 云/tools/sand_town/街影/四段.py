# 一屏拼四个时段：在 cloud_steam 下跑 python3 -B ../云/tools/sand_town/街影/四段.py 出图.png x,y x,y …（颜色照 data/day.json 的「光」）
import sys; sys.path.insert(0,'tools'); from PIL import Image
名=sys.argv[1]; C=[tuple(map(int,q.split(','))) for q in sys.argv[2:]]; W=Image.new('RGB',(4*484,len(C)*274))
for r,c in enumerate(C):
    for i,段 in enumerate(('morning','noon','afternoon','evening')):
        for n in ('town_map','fresh','crowd_spots','swing','hang_rest','hang_sim','hang_town'): sys.modules.pop(n,None)
        sys.argv=['town_map.py','屏',*map(str,c),'--newlook','--时段',段]; import town_map as T
        u,v=c[0]-T.X0,c[1]-T.Y0; W.paste(T.whole(False).crop((u,v,u+480,v+270)).convert('RGB'),(i*484,r*274))
W.save(名)
