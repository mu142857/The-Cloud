"""墙根总图：每栋房子挨着地的那一圈，墙脚往上 40 格、往下 20 格，照游戏里一屏的画法拼（没有主角）。不开 Godot
python3 -B -W ignore 墙根.py 出夹 [--傍晚] [--新] [--新地面] [块/屋 …]     出 <屋>.png（1 倍）；--新 = 贴上 待审/墙根 里画好的"""
import sys; from pathlib import Path
HH=Path(__file__).resolve().parent; A=sys.argv[1:]; 出=Path(A[0]).resolve(); 出.mkdir(parents=True,exist_ok=True); EVE='--傍晚' in A; 要=[a for a in A[1:] if '/' in a]
sys.path.insert(0,str(HH.parent/'门')); sys.argv=['x']+(['--傍晚'] if EVE else [])
import 六刻 as S, json
from PIL import Image
def 换新():
    W=HH.parents[2]/'art/sand_town/沙漠房子/待审'
    for q in W.glob('墙根*/*/*/前墙.png'):
        p=f'art/newlook/areas/{q.parts[-3]}/houses/{q.parts[-2]}/{q.name}'; im=Image.open(q).convert('RGBA'); im.load()
        g=q.parent/'探到地面.png'
        if g.exists() and '--不探' not in A: im=im.copy(); j=Image.open(g).convert('RGBA'); im.paste(j,(0,0),j)
        for r in (Path('.'),S.R): S._pics[str(r/p)]=im
def 沟(X,Y):
    """凉沟四间是洞屋，门脸画在崖上：用 tools/lianggou_look.py 出一屏（崖都在）"""
    import subprocess; f=出/'_沟.png'; subprocess.run([sys.executable,'-B','-W','ignore','tools/lianggou_look.py',str(f),str(X-5440),str(Y+3445),'--崖','1','--镇']+(['--晚','1'] if EVE else []),cwd=S.R,check=True,stdout=subprocess.DEVNULL); W=Image.open(f).convert('RGB'); W.load(); f.unlink(); return W
def 截(k):
    h=S.house(k); x0,_,x1,_=[int(v) for v in h['box']]; y=int(h['y']); x0-=14; x1+=14; W=Image.new('RGB',(x1-x0,60)); x=x0
    while x<x1:
        n=min(480,x1-x); im=沟(x,y-203) if k.startswith('sand_lg') else S.shot([x,y-203]); W.paste(im.crop((0,163,n,223)),(x-x0,0)); x+=n
    return W
if __name__=='__main__':
    if '--新' in A: 换新()
    if '--新地面' in A:                                              # sand-land 审过、还没装的地面
        for d in ('脚边石头','路面打散'):
            for q in (HH.parents[2]/'art/sand_town'/d).glob('*/main.png'):
                im=Image.open(q).convert('RGBA'); im.load()
                for r in (Path('.'),S.R): S._pics[str(r/f'art/newlook/areas/{q.parent.name}/main.png')]=im
    for k in 要 or [k for k in S.BOOK['houses'] if not k.startswith('sand_lg')]: W=截(k); W.save(出/(k.replace('/','_')+'.png')); print(k,W.size,flush=True)
