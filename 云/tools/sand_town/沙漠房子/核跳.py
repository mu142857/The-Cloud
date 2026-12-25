"""屋顶上几处要跳的地方，照 cloud_steam/scripts/player.gd 的数逐帧算（60 帧，先加重力再走）。只读，不改那边。"""
import re; from pathlib import Path
t=(Path(__file__).resolve().parents[4]/'cloud_steam/scripts/player.gd').read_text(); V=lambda k: float(re.search(rf'const {k} := ([\d.]+)',t)[1]); JV,G,RUN,F,MF=V('JUMP_V'),V('GRAVITY'),V('RUN_SPEED'),V('FAST'),V('MAX_FALL')
def far(rise,sp):
    v,y,x,up=-JV,0,0,False
    while y<400:
        v=min(v+G/60,MF); y+=v/60; x+=sp/60; up|=y<=-rise
        if v>0 and y>=-rise: return x if up else 0
J=[('缸婆家顶 甲→横杆',(174,325),(174,312)),('缸婆家顶 乙→横杆',(174,320),(174,312)),('面铺顶→瓦坯垛',(419,311),(419,298)),('瓦坯垛→槐树粗枝',(442,298),(465,280)),('面铺顶→槐树粗枝（不踩垛）',(438,311),(465,280)),('槐树粗枝→拉坯铺晾坯板',(535,280),(594,263)),('槐树粗枝→拉坯铺顶（没有晾坯板）',(535,280),(618,263)),('旧：槐树粗枝→拉坯铺',(535,280),(596,272)),('拉坯铺晾坯板→槐树粗枝',(594,263),(535,280)),('槐树粗枝→瓦坯垛',(465,280),(442,298))]
if __name__=='__main__':
    print(f'一跳最高 {-min(0,*[sum((-JV+G/60*(i+1))/60 for i in range(n)) for n in range(1,40)]):.1f}')
    for n,a,b in J: r,d=a[1]-b[1],abs(b[0]-a[0]); print(f'{n}：升 {r}，跨 {d}，走着能跨 {far(r,RUN):.0f}，跑着 {far(r,RUN*F):.0f}','行' if far(r,RUN)>d+8 else '太紧')
