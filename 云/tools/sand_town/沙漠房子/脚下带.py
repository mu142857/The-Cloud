"""房子和街当中那一带：每栋墙根往上 80 格、往下 14 格，两边各多 40 格，早上的光。看院墙、矮墙、台基、梯子脚
python3 -B -W ignore 脚下带.py 出夹 [--新] [从 到]    --新：贴上 待审/脚下/ 的图（夹里的路 = 云/planets/art/newlook/ 底下的路，或 art/ 底下的）"""
import sys; from pathlib import Path
A=sys.argv[1:]; 晚=['--傍晚']*('--傍晚' in A); A=[a for a in A if a!='--傍晚']+晚; HH=Path(__file__).resolve().parent; 出=Path(A[0]).resolve(); 出.mkdir(parents=True,exist_ok=True); 数=[int(a) for a in A[1:] if a.isdigit()]; a,b=(数+[0,99])[:2] if len(数)>1 else (0,99)
sys.path[:0]=[str(HH.parent/'门'),str(HH.parents[3]/'云/planets/tools')]; import fresh; 单=[f"{b_['id']}/{q['id']}" for b_ in fresh.blocks() for q in fresh.walk(b_['id'],True)['houses']]
sys.argv=['x']+(['--傍晚'] if '--傍晚' in A else []); import 六刻 as S; from PIL import Image
if '--新' in A:
    D=HH.parents[2]/'art/sand_town/沙漠房子/待审/脚下'
    for q in D.rglob('*.png'):
        if q.name.startswith('原_') or '贴片' in q.name: continue
        im=Image.open(q).convert('RGBA'); im.load()
        if q.stem=='石墙尾': S.town(False).J['wide'].append({'layer':'下街','pic':'res://planets/art/石墙尾.png','at':[-20,374],'size':list(im.size),'over':['lower',2],'look':'new'})
        for r in (Path('.'),S.R): S._pics[str(r/'art'/q.relative_to(D))]=im
def 段(名,x,底,W=480):
    图=S.shot([x,底-190]).crop((0,110,W,204)).convert('RGB'); 图.save(出/f'段_{名}.png'); print(名,'左',x,'顶',底-80,flush=True)
if __name__=='__main__' and '--段' in A:
    for 名,x,底 in (('上街西',-20,182),('上街东',1190,182),('下街西',-420,402),('下街中',1080,402),('集上一',7130,300),('集上二',7960,290),('集上三',9170,300),('集上四',9640,300),('集下一',6990,608),('集下二',8080,608)): 段(名,x,底)
elif __name__=='__main__':
    for i,k in enumerate(单):
        if not a<=i<b: continue
        h=S.house(k); x0,y0,x1,y1=[int(v) for v in h['box']]; x=x0-40; W=x1-x0+80; 图=Image.new('RGB',(W,94)); n=0
        while n<W: 图.paste(S.shot([x+n,y1-190]).crop((0,110,min(480,W-n),204)).convert('RGB'),(n,0)); n+=480
        图.save(出/f"{i:02d}_{k.replace('/','_')}.png"); print(i,k,'左',x,'顶',y1-80,flush=True)
