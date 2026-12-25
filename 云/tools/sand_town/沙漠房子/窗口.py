"""房子上半截总图：檐口往上 30 格到楼上窗台底下，照游戏里一屏的画法拼（3 倍）。不开 Godot
python3 -B -W ignore 窗口.py 出夹 [--傍晚] [--新] [块/屋 …]"""
import sys; from pathlib import Path
A=sys.argv[1:]; sys.argv=['x','_']+(['--傍晚'] if '--傍晚' in A else [])
HH=Path(__file__).resolve().parent; 出=Path(A[0]).resolve(); 出.mkdir(parents=True,exist_ok=True)
sys.path[:0]=[str(HH.parent/'门'),str(HH.parents[3]/'cloud_steam/tools')]; import fresh, 屋顶; 单=[(b['id'],q['id']) for b in fresh.blocks() for q in fresh.walk(b['id'],True)['houses']]
sys.argv=['x']+(['--傍晚'] if '--傍晚' in A else [])
import 六刻 as S; from PIL import Image
屋顶.A0=A
if '--新' in A: 屋顶.换新(S)
要=[a for a in A[1:] if '/' in a] or [f'{b}/{h}' for b,h in 单]
if __name__=='__main__':
    for k in 要:
        h=S.house(k); x0,y0,x1,y1=[int(v) for v in h['box']]; print(k,[x0,y0,x1,y1],h['at'],flush=True); x=x0-24
        顶=int(h['at'][1])-8; W=max(240,x1-x0+48); 图=Image.new('RGB',(W,170)); n=0
        while n<W: 图.paste(S.shot([x+n,顶-50]).crop((0,50,min(480,W-n),220)).convert('RGB'),(n,0)); n+=480
        图.save(出/(k.replace('/','_')+'.png'))
