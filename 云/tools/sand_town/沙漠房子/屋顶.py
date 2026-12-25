"""屋顶总图：走得到的每一块高处，她站在上面时脚底往上 52 格、往下 108 格，照游戏里一屏的画法拼。不开 Godot
python3 -B -W ignore 屋顶.py 出夹 [--傍晚] [--新] [从 到]     出 屋顶_NN_块.png（1 倍）、单.json；--新 = 贴上 待审/屋顶窗口*/ 里画好的"""
import sys,json; from pathlib import Path
HH=Path(__file__).resolve().parent; A0=A=sys.argv[1:]; 出=Path(A[0]).resolve() if A[0]!='_' else HH; 出.mkdir(parents=True,exist_ok=True); EVE='--傍晚' in A; 数=[int(a) for a in A[1:] if a.isdigit()]
sys.path[:0]=[str(HH.parent/'门'),str(HH.parents[3]/'cloud_steam/tools')]; sys.argv=['x']+(['--傍晚'] if EVE else [])
import fresh
台=[]
for b in fresh.blocks():
    w=fresh.walk(b['id'],True); L=[]
    for q in w['paths']:
        if q['kind']!='platform' or q.get('house'): continue
        xs=[p[0] for p in q['points']]; ys=[p[1] for p in q['points']]; L.append([min(xs)+b['at'][0],max(xs)+b['at'][0],min(ys)+b['at'][1],max(ys)+b['at'][1],q['a']])
    L.sort(); 合=[]
    for q in L:                                                # 一块顶被梯口切成几截的，接回一块
        m=next((k for k in 合 if abs(k[1]-q[0])<3 and abs(k[2]-q[2])<30 and k[3]-k[2]<60),None)
        if m: m[1]=q[1]; m[2]=min(m[2],q[2]); m[3]=max(m[3],q[3])
        else: 合.append(q[:])
    台+=[[b['id']]+k for k in 合]
def 换新(S):
    from PIL import Image
    for q in (HH.parents[2]/'art/sand_town/沙漠房子/待审').glob('屋顶窗口*/**/*.png'):
        i=q.parts.index(next(p for p in q.parts if p.startswith('屋顶窗口'))); p='art/newlook/'+'/'.join(q.parts[i+1:]); im=Image.open(q).convert('RGBA'); im.load()
        for r in (Path('.'),S.R): S._pics[str(r/p)]=im
    时=HH.parents[2]/'art/sand_town/沙漠房子/待审/屋顶窗口/时段/件.json'; 要='evening' if S.EVE else ('noon' if '--午帘' in A0 else '')      # 中午的帘子、傍晚的灯先叠在那张墙上看
    for q in json.loads(时.read_text())['件'] if 时.exists() else []:
        if 要 not in q['when']: continue
        b,h=q['house'].split('/'); p=f"art/newlook/areas/{b}/houses/{h}/{q['over']}.png"; im=S.pic(S.R/p).convert('RGBA').copy(); im.alpha_composite(Image.open(时.parent/f"{q['layer']}.png").convert('RGBA'),tuple(q['at_in_house']))
        for r in (Path('.'),S.R): S._pics[str(r/p)]=im
if __name__=='__main__':
    import 六刻 as S; from PIL import Image
    if '--新' in A: 换新(S)
    (出/'单.json').write_text(json.dumps(台,ensure_ascii=False)); a,b=(数+[0,999])[:2] if len(数)>1 else (0,999)
    for i,(k,x0,x1,y0,y1,名) in enumerate(台):
        if not a<=i<b: continue
        x=x0-30; W=max(480,int(x1-x0+60)); n=0
        while n<W:
            c=[int(x+n) if W-n>=480 else int(x+W-480),int(y0-110)]; S.shot(c).crop((0,58,480,218)).convert('RGB').save(出/f'屋顶_{i:02d}_{n//480}_{k}.png'); n+=480
