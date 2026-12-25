"""把窑烟（和煤灰）放回坡顶看：喷烟那 2.5 秒里取四刻。只出看图，不碰游戏。一次一个时段：python3 -B 看.py morning|noon|evening [gif]（约 5 秒）
出烟的数是给 lid.gd 的建议，都写在 class 烟 里。"""
import sys,json; A=sys.argv[1:]; import numpy as np; from PIL import Image; from pathlib import Path
H0=Path(__file__).resolve().parent; sys.path.insert(0,str(H0.parent/'街影')); from 影 import 开; O=H0.parents[2]/'art/sand_town/烟囱上的飞碟'
段=A[0] if A else 'noon'; CX,CY=2221,-102; T=开(CX,CY,段); G=T.ROOT; 亮=np.array(json.loads((G/'data/air_new.json').read_text())['时段'].get(段,{}).get('亮') or json.loads((G/'data/day.json').read_text())['光'][段]['亮'])
图=np.array(Image.open(O/'窑烟.png').convert('RGBA')); 格=lambda 种,k: 图[种*48:种*48+48,k*64:k*64+64]
def 底():
    T.J['wide']=[w for w in T.J['wide'] if '大烟囱_' not in w['pic']]; im=T.whole(False); x,y=CX-T.X0,CY-T.Y0; im=im.convert('RGBA').crop((x,y,x+480,y+270)); 洞=Image.open(G/'art/newlook/nooks/矮烟囱脚_门洞.png').convert('RGBA'); hx,hy=json.loads((G/'data/nooks.json').read_text())['kiln']['hole']; im.alpha_composite(乘(洞),(int(hx)-CX,int(hy)-CY)); return im      # 门洞那张是 nook_town.gd 另画的
人=Image.open(G/'art/hero/hero.png').convert('RGBA').crop((0,0,80,76))
class 烟:
    """一团活 0.9～1.5 秒。头四格一格 0.1 秒，后四格平分剩下的，所以一直在变；左边右边不翻图。越低越暗，近地的煤色才兜得住"""
    门=(2461,152)
    def __init__(s): s.r=np.random.RandomState(5); s.L=[]; s.欠=0.
    def 走(s,t,dt):
        r=s.r; 多=(25 if t<1.9 else 25*(1-(t-1.9)/.6) if t<2.5 else 0)+2.; s.欠+=多*dt
        for q in s.L: q['a']+=dt; q['v'][0]*=1-1.7*dt; q['v'][1]*=1-1.7*dt; q['v'][1]-=17*dt; q['x']+=q['v'][0]*dt; q['y']=min(q['y']+q['v'][1]*dt,s.门[1]-6)
        s.L=[q for q in s.L if q['a']<q['命']]
        while s.欠>=1:
            s.欠-=1; w=1 if r.rand()<.5 else -1; 低=r.rand()<.5
            s.L.append(dict(a=0.,命=.9+.6*r.rand() if t<2.5 else 1.6,x=s.门[0]+r.uniform(-4,4),y=s.门[1]-r.uniform(8,20),v=[w*(r.uniform(4,45) if r.rand()<.35 else r.uniform(50,215)),r.uniform(-14,4) if 低 else r.uniform(-62,-16)],种=int(低),前=r.rand()<.45))
    def 画(s,im,前):
        for q in sorted((q for q in s.L if q['前']==前),key=lambda q:q['y']):
            a=q['a']; k=int(a/.1) if a<.4 else 4+int((a-.4)/(q['命']-.4)*4); k=min(k,7); c=格(q['种'],k).astype(float).copy(); 高=np.clip((s.门[1]-q['y'])/38,0,1)
            g=np.floor(高*5)/5; c[...,:3]*=亮*(np.array((.62,.46,.42))*(1-g)+1.04*g); t=Image.fromarray(c.clip(0,255).astype(np.uint8)); x,y=int(q['x'])-32-CX,int(q['y'])-26-CY; im.alpha_composite(t,(max(x,0),max(y,0)),(max(-x,0),max(-y,0)))
def 飞碟(im,dy,脏,lid=4,row=3):
    x,y=2507-CX-62,-61-CY-56-dy; f=lambda n,c,w=124: Image.open(G/f'art/newlook/drone/{n}.png').convert('RGBA').crop((c*124,row*86,c*124+124,row*86+86)); im.alpha_composite(乘(f('机身',0)),(x,max(y,0)),(0,max(-y,0)))
    if 脏 and (O/'煤灰.png').exists(): im.alpha_composite(乘(Image.open(O/'煤灰.png').crop((0,row*86,124,row*86+86))),(x,max(y,0)),(0,max(-y,0)))
    im.alpha_composite(乘(f('眼皮',lid)),(x,max(y,0)),(0,max(-y,0)))
def 乘(t): a=np.array(t).astype(float); a[...,:3]*=亮; return Image.fromarray(a.clip(0,255).astype(np.uint8))
def 演(到):
    s=烟(); 出=[]; B=底(); n=0
    for i in range(int(到/.05)+1):
        t=i*.05; s.走(t,.05)
        if i%2: continue
        im=B.copy(); s.画(im,False); 跳=[0,.5,.95,1.45,1.9]; u=min((t-j for j in 跳 if t>=j),default=9); 飞碟(im,int(round(7*max(0,1-(u/.2-1)**2))) if u<.4 and t<2.5 else 0,1); 
        h=人; im.alpha_composite(h,(2562-CX-40,153-CY-70)); s.画(im,True); 出.append(im.convert('RGB'))
    return 出
if __name__=='__main__':
    F=演(4.2); 选=[3,9,18,31]; W=Image.new('RGB',(1924,1084))
    for i,n in enumerate(选): W.paste(F[n].resize((960,540),0),(i%2*964,i//2*544))
    W.save(O/f'看图_坡顶的烟_{段}.png')
    if 'gif' in A: g=[f.crop((60,0,460,270)).resize((800,540),0).quantize(128,dither=0) for f in F]; g[0].save(O/f'动图_坡顶的烟_{段}.gif',save_all=True,append_images=g[1:],duration=100,loop=0)
