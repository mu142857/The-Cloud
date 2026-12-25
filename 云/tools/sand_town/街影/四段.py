# 一屏拼四个时段：在 cloud_steam 下跑 python3 -B ../云/tools/sand_town/街影/四段.py 出图.png x,y x,y …（颜色照 data/day.json 的几成）
import sys; sys.path.insert(0,'tools'); from PIL import Image
名=sys.argv[1]; C=[tuple(map(int,q.split(','))) for q in sys.argv[2:]]
import json; D=json.load(open('data/day.json'))['几成']; W=Image.new('RGB',(4*484,len(C)*274))
class F(float):
    def __bool__(s): return False
def 拍(c,段,晚,k):
    for n in ('town_map','fresh','crowd_spots','swing','hang_rest','hang_sim','hang_town'): sys.modules.pop(n,None)
    sys.argv=['town_map.py','屏',*map(str,c),'--newlook','--时段','evening' if 晚 else 段]; import town_map as T
    T.PART=段; T.EVENING=(float if 晚 else F)(k); u,v=c[0]-T.X0,c[1]-T.Y0
    return T.whole(False).crop((u,v,u+480,v+270)).convert('RGB')
for r,c in enumerate(C):
    for i,段 in enumerate(D):
        k=D[段]; W.paste(拍(c,段,False,k) if k==0 else 拍(c,段,True,k) if k==1 else Image.blend(拍(c,段,False,k),拍(c,段,True,k),k),(i*484,r*274))
W.save(名)
