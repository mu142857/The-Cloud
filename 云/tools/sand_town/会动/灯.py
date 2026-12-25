"""凉沟傍晚的十盏灯会闪：原来每盏一张定图，用 凉沟/傍晚.py 的 点灯() 多点三张（大一圈、小一圈、暗一下），按各自的拍子排开，多半不动，偶尔一跳。
出到 云/art/sand_town/会动/灯/：灯_名字.png（竖排，和游戏里 vframes 一样）、灯.json（cells、ms、at、size，换进 sand_lg_dusk.json 的 lamps）。只读 cloud_steam。python3 -B 灯.py"""
import sys,json; from pathlib import Path
H=Path(__file__).resolve().parents[1]/'凉沟'; sys.path.insert(0,str(H)); import os; os.chdir(H)
from 傍晚 import *
OUT=ROOT/'art/sand_town/会动/灯'; 工程=ROOT.parent/'cloud_steam'
变=((1.,1.),(1.07,1.05),(.94,.93),(.88,.80))            # 照多远、照多亮：平常、旺、弱、跳一下
def 拍(sd,稳):
    """一圈十来格：平常的拉长，跳的只一格。稳 = 罩着玻璃、挂在屋里的，跳得少"""
    r=np.random.RandomState(sd); 格,ms=[],[]
    for _ in range(5 if 稳 else 7):
        格.append(0); ms.append(int(r.randint(50,130)*10) if 稳 else int(r.randint(26,80)*10)); w=r.rand()
        if w<.45: 格.append(1); ms.append(int(r.randint(12,30)*10))
        elif w<.8: 格.append(2); ms.append(int(r.randint(12,26)*10))
        else: 格+=[3,2] if not 稳 else [2]; ms+=[100,140] if not 稳 else [160]
    return 格,ms
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True); J=[]; 横=[]
    for n,q in enumerate(灯们):
        L=[点灯((q[0],q[1],q[2],q[3],round(q[4]*a),q[5]*b,q[6],q[7]),工程) for a,b in 变]; R_=max(l[0].shape[0] for l in L); x0=min(l[1][0] for l in L); y0=min(l[1][1] for l in L); F=[]
        for a,(x,y) in L: f=np.zeros((R_,R_,4),np.uint8); f[y-y0:y-y0+a.shape[0],x-x0:x-x0+a.shape[1]]=a; F.append(f)
        旧=np.array(Image.open(ROOT/f'art/sand_town/凉沟/傍晚/灯_{q[0]}.png')); y,x=L[0][1][1]-y0,L[0][1][0]-x0; 差=(旧!=F[0][y:y+旧.shape[0],x:x+旧.shape[1]]).any(-1).sum()
        格,ms=拍(40+n*7,'窗' in q[0]); Image.fromarray(np.concatenate([F[k] for k in 格],0)).save(OUT/f'灯_{q[0]}.png',optimize=True); J.append(dict(n=f'灯_{q[0]}',size=[R_,R_],cells=len(格),at=[x0,y0],ms=ms)); print(q[0],R_,格,'和原来差',差,'像素'); 横.append(np.concatenate(F,1))
    (OUT/'灯.json').write_text(json.dumps(J,ensure_ascii=False,indent=1)+'\n')
    w=max(a.shape[1] for a in 横); Image.fromarray(np.concatenate([np.pad(a,((0,4),(0,w-a.shape[1]),(0,0))) for a in 横],0)).save(OUT/'四样_给人看.png')
