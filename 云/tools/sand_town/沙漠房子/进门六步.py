"""进门六步：门外 → 门开 → 墙没一半 → 全进屋 → 往回一半 → 到门外。层次、时间照 door.gd；补上 六刻.py 没算的：吊着的跟墙淡、屋里的光（光柱、灯）、外墙新图
python3 -B 六步.py 出夹 [--改] [--新门] [--墙根] [--傍晚] 块/屋[#n] …"""
import sys,json,time; from pathlib import Path
HH=Path.cwd(); 成=HH.parents[2]/'art/sand_town/沙漠房子/成品'; sys.path[:0]=[str(HH.parent/'门'),str(HH.parent/'街影')]; A=sys.argv[1:]; EVE='--傍晚' in A; 出=HH/A[0]; 出.mkdir(parents=True,exist_ok=True); 要=[a for a in A[1:] if '/' in a]
sys.argv=['x']+(['--傍晚'] if EVE else [])
import 六刻 as S, numpy as np, hang_rest as HR
from PIL import Image
import 屋里三段 as L3
新={'sand_huaishu/bank':'bank','sand_huaishu/piao':'piao','sand_huaishu/gang':'gang','sand_ji_s2/bu':'bu','sand_ji_s3/zhan':'zhan','sand_ji_s3/guan':'guan','sand_ji_s4/liang2':'liang2','sand_ji_s4/cai':'cai','sand_ji_x4/cha':'cha'}
if '--旧' in A: 新={}
import jishi_art as JI, moved, fresh
def 装(k,d,n):
    """照 newlook_art.py、door_walls.py：墙脚沿街切掉、门洞贴回去"""
    b,h=k.split('/'); f=成/d/(n+'.png')
    if not f.exists(): return None
    im=Image.open(f).convert('RGBA'); raw=np.array(im)
    if b in JI.RECT: at=fresh.FRESH[b]['houses'][h]['at']; im=JI.under(im,[at[i]+JI.RECT[b][i] for i in (0,1)])
    o=np.array(im); D=成.parents[1]/'门'
    c,w=D/'成品/前墙'/f'{b}_{h}.png',D/'原墙'/f'{b}_{h}.png'
    if n=='前墙' and c.exists() and w.exists():
        door,old=[np.array(Image.open(q).convert('RGBA')) for q in (c,w)]; m=(door!=old).any(-1); solid=old[...,3]>0
        if not (o==old).all() and m.sum()<=solid.sum()/2: gone=solid&(o[...,3]==0)&(raw[...,3]==0); o[gone]=old[gone]; o[~solid]=0; o[m]=door[m]
        elif (o==old).all(): o=door
    return Image.fromarray(o)
for k,d in 新.items():
    b,h=k.split('/')
    for n in ('前墙','室内','屋身'):
        im=装(k,d,n) if n!='前墙' or d in ('guan','bank','gang') else None      # 别的前墙没改过，吊着的布已经拆走，用游戏里那张
        if im: 
            for r in (Path('.'),S.R): S._pics[str(r/f'art/newlook/areas/{b}/houses/{h}/{n}.png')]=im
if '--墙根' in A:
    for q in (HH.parents[2]/'art/sand_town/沙漠房子/待审').glob('墙根*/*/*/前墙.png'):
        im=Image.open(q).convert('RGBA'); g=q.parent/'探到地面.png'
        if g.exists(): j=Image.open(g).convert('RGBA'); im.paste(j,(0,0),j)
        for r in (Path('.'),S.R): S._pics[str(r/f'art/newlook/areas/{q.parts[-3]}/houses/{q.parts[-2]}/前墙.png')]=im
布影=None
if '--改' in A:      # 这一轮改的：压暗片换成改好的那份；布庄白布的影子跟着布，不画死在墙上
    S.G.program('res://planets/scripts/indoor.gdshader'); S.G.PROG['res://planets/scripts/indoor.gdshader']=S.G.program(str(HH/'进门六步_改/indoor.gdshader'))
    布影=np.array(Image.open(成.parent/'待审/吊着的洞/单出/bu_白布影.png')); q=np.array(Image.open(成.parent/'待审/吊着的洞/补好/bu_前墙.png')); g=np.array(S.pic(S.R/'art/newlook/areas/sand_ji_s2/houses/bu/前墙.png').convert('RGBA')); m=布影[...,3]>0; g[m]=q[m]
    for r in (Path('.'),S.R): S._pics[str(r/'art/newlook/areas/sand_ji_s2/houses/bu/前墙.png')]=Image.fromarray(g)
if '--新门' in A:      # 待审/新门 里重画的八扇，贴进门扇大图里同一格
    D=json.loads((S.R/'data/doors.json').read_text())['houses']; g=S.LEAF.convert('RGBA')
    for n,(k,i) in {'瓦匠家':('sand_huaishu/yan',0),'银行':('sand_huaishu/bank',0),'车马店':('sand_zhenxi/che',0),'漂姐家':('sand_huaishu/piao',0),'通铺西门':('sand_yaopo/pu',0),'粮行':('sand_ji_s4/liang2',0),'写信的':('sand_ji_x2/xin',0),'淘渠人家':('sand_qu_x2/tao',0),'赶鸟人家':('sand_huaishu/shu',0),'糖铺':('sand_ji_s2/tang',0),'布庄':('sand_ji_s2/bu',0),'敲鼓的家':('sand_ji_s3/gu',0),'茶馆':('sand_ji_x4/cha',0),'药铺':('sand_ji_x3/yao',0)}.items():
        d=D[k]['doors'][i]; c=d['cell']; x,y=d['at']; P=成.parent/'待审/新门'/n
        for j,q in enumerate([P/f'门_{j}.png' for j in range(5)]+[P/'洞影.png']):
            if not q.exists(): continue                          # 帘子只换帘后的暗
            im=Image.open(q).convert('RGBA'); b=im.getbbox(); assert b[0]>=x and b[1]>=y and b[2]<=x+c[2] and b[3]<=y+c[3],(n,j,b,x,y,c); g.paste(im.crop((x,y,x+c[2],y+c[3])),(c[0]+c[2]*j if j<5 else d['shade'][0],c[1]))
    S.LEAF=g
段='evening' if EVE else 'noon'; 册={}
def 书(n):
    if n not in 册: f=HR.FOLDERS[n]; 册[n]=(f,json.loads((f/'件.json').read_text()),Image.open(f/'图.png').convert('RGBA'))
    return 册[n]
def 一层(l,x0,y0):
    o=Image.new('RGBA',(480,270))
    if 布影 is not None and l=='front@sand_ji_s2/bu': h=S.house('sand_ji_s2/bu'); o.paste(Image.fromarray(布影),(h['at'][0]-x0,h['at'][1]-y0))
    for n,f in HR.FOLDERS.items():
        if n=='凉沟' or not (f/'件.json').exists(): continue
        b=书(n)[1]; T=[d for d in b['things'] if d['layer']==l]
        if not T: continue
        o.alpha_composite(HR.still(n,x0+b['corner'][0],y0+b['corner'][1],480,270,layer=l.split('@')[0],off=[d['name'] for d in b['things'] if d['layer']!=l]))
    return o
亮屋={}; 现=[None]
def 光(h):
    k=h['key']
    if k not in 亮屋:
        raw=np.array(S.pic(h['dir']/'室内.png').convert('RGBA')); 亮屋[k]=np.dstack([L3.屋(k,段,室内=raw.astype(float)),raw[...,3]]).astype(np.uint8) if k in L3.T else raw
    return Image.fromarray(亮屋[k])
窗册={}; 此刻=[None]
def 窗亮(im,m,h):
    """sun_window.gdshader：窗玻璃和外头那圈光，跟着它那块墙一起淡"""
    k=h['key']
    if not EVE or k not in L3.T: return
    if k not in 窗册:
        d=成/k.split('/')[1] if k in 新 else None; j=json.loads((成/新[k]/'说明.json').read_text()) if k in 新 and (成/新[k]/'说明.json').exists() else None
        窗册[k]=L3.B.house({'晚灯':[]}|L3.T[k])
    r,at=窗册[k]; hh=r.shape[0]//2; t=r[:hh].astype(float)/255; W=S.pic(h['dir']/'前墙.png').convert('RGBA'); P=L3.B.PAD; H_,W_=t.shape[:2]; w=np.zeros((H_,W_)); a=np.array(W).astype(float)/255; w[P:P+a.shape[0],P:P+a.shape[1]]=a[...,:3].mean(-1)[:H_-P,:W_-P]
    e=float(L3.光['evening'].get('夜',1)); lit=np.floor(np.clip((e-.25-t[...,0]*.6)*9,0,1)*4+.5)/4; R=t[...,0]>0; G=~R&(t[...,1]>0); _=0
    g1,g2=[np.array(L3.SUN['屋'][n])/255 for n in ('玻璃','窗外')]; c=np.zeros((H_,W_,4)); m2=1+(np.array([.74,.55,.42])-1)*t[...,1:2]
    c[R]=(np.dstack([g1*np.clip(.84+w[...,None]*.6,0,1.12)*m2,np.ones((H_,W_))])*lit[...,None])[R]; q=np.floor(np.clip((e-.45)*2.5,0,1)*10+.5)/10; c[G]=np.dstack([g2*(t[...,1:2]*q),np.zeros((H_,W_))])[G]
    o=此刻[0]['open']; g=0. if o<=S.NONE else 1. if o>=1 else S.shares(h,o,None,-P,-P,W_,H_)[0][...,None]; c=c*(1-g)
    x,y=h['at'][0]-P-m.X0,h['at'][1]-P-m.Y0; b=np.array(im.convert('RGB')).astype(float)/255; x0,y0,x1,y1=max(x,0),max(y,0),min(x+W_,b.shape[1]),min(y+H_,b.shape[0]); z=c[y0-y:y1-y,x0-x:x1-x]; b[y0:y1,x0:x1]=np.clip(b[y0:y1,x0:x1]*(1-z[...,3:])+z[...,:3],0,1); im.paste(Image.fromarray((b*255).round().astype(np.uint8)))
def 接(m):
    if getattr(m,'改过',0): return
    m.改过=1; 老=m.hung
    for b in m.ALL: b['w']={**b['w'],'props':[{**p,'when':[]} if p.get('house') and b['id']+'/'+p['house']==现[0]['key'] else p for p in b['w'].get('props',[])]}
    def hung(im,l):
        x0,y0=m.X0,m.Y0; 层=sorted({d['layer'] for n in ('集市','暗渠','陶瓦镇','屋里') for d in 书(n)[1]['things'] if d['layer'].split('@')[0]==l}); h=现[0]
        if l=='in': m.put(im,光(h),h['at'][0]-x0,h['at'][1]-y0)
        if l=='front': 窗亮(im,m,h)
        for q in 层:
            k=q.partition('@')[2]
            if l=='in' and k in 新 or l=='front' and k and S.gone(k,''): continue
            t=一层(q,x0,y0)
            if not t.getbbox(): continue
            if l=='in' and k==h['key'] and k in L3.T:           # 屋里吊着的：照它背后那块光
                raw=np.array(S.pic(h['dir']/'室内.png').convert('RGB')).astype(float).mean((0,1)); 亮=np.array(光(h)).astype(float)[...,:3].mean((0,1)); a=np.array(t).astype(float); a[...,:3]*=np.clip(亮/raw,0,1.1); t=Image.fromarray(a.clip(0,255).astype(np.uint8))
            elif m.TINT: t=m.world(t,x0,y0)
            m.put(im,t,0,0)
    m.hung=hung
def 时(go,on):
    """墙没了一半的那一刻"""
    c=[(abs(S.Y2.share(go.h,S.Y2.front(q['open'],S.ease))-.5),t) for t,q in go.fr.items() if (t>0)==on and t!=-9 and S.NONE<q['open']<1]; return min(c)[1]
def 六(key,多=()):
    k,n=(key.split('#')+['0'])[:2]; h=S.house(k,int(n)); 现[0]=h; go=S.Go(h,wait=1.5,out=2.2); t=[-9.,.2,时(go,True),1.5,时(go,False),-2.2]; r=[]
    for d in (0,1): S._town.pop(d,None)
    y,x=h['y'],h['x']; m=S.town(y-190<-700 and x<5700); 接(m)
    for v in list(t)+list(多): 此刻[0]=S.at(go,v); im,cam=S.moment(h,S.at(go,v)); r.append((im,cam))
    return h,go,t,r
def 拼(h,r,每行=3):
    b=h['box']; g=26; f=[(max(0,b[0]-g-c[0]),max(0,b[1]-g-c[1]),min(480,b[2]+g-c[0]),min(270,b[3]+18-c[1])) for _,c in r]; w=max(q[2]-q[0] for q in f); ht=max(q[3]-q[1] for q in f)
    W=Image.new('RGB',(每行*(w+4),-(-len(r)//每行)*(ht+4)),(255,0,255)); [W.paste(im.crop(q),(i%每行*(w+4),i//每行*(ht+4))) for i,((im,_),q) in enumerate(zip(r,f))]; return W
if __name__=='__main__':
    for key in 要:
        t0=time.time(); h,go,t,r=六(key); W=拼(h,r); nm=h['name']+(key.split('#')[1] if '#' in key else '')+('_傍晚' if EVE else ''); W.save(出/(nm+'.png')); [im.save(出/f'整_{nm}_{i}.png') for i,(im,_) in enumerate(r)]; print(nm,W.size,[round(v,2) for v in t],round(time.time()-t0,1),'秒',flush=True)
