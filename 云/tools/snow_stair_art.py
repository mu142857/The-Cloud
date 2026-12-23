"""冰脉城 · 井壁暗梯 2026-12-07。街上进门，梯子收进独立暗井。
双稿选亮窗和暗色井壁。右上方的冰光穿过铸铁采光券，灯在门的内侧。冷丁香、蓝紫和铜褐。
AI Oscar Python -B tools/snow_stair_art.py --design / --thumbs / --preview / --check
"""
from pathlib import Path
import sys, math, argparse, json
from random import Random
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,'/Users/jiamulin/Desktop/程序programs/AI Oscar')
import oscarkit
from oscarkit.palette import from_lch, to_lab, oklab_to_srgb
from oscarkit.checks import check_image,report
import snowfield_art as Snow
root=Path(__file__).resolve().parents[1]
out=root/'art/snow_stair';pr=out/'_preview';de=out/'_design'
W,H=1120,1150
speeds={'back':(.65,.74),'main':(1,1),'front':(1.14,1.12)}
def save(im,p):
    assert str(p.relative_to(root)) not in json.loads((root/'art/手改清单.json').read_text())['files']
    p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
def pal(a,b,n=13):
    return [tuple(c) for c in oklab_to_srgb(np.linspace(to_lab(a),to_lab(b),n))]
def col(l,c,h):return tuple(from_lch(l,c,h))
def mix(a,b,t):return tuple(oklab_to_srgb(np.array([(1-t)*to_lab(a)+t*to_lab(b)]))[0])
ink=pal(col(.142,.037,278),col(.854,.044,307))
tin=pal(col(.181,.037,285),col(.842,.042,225))
ore=pal(col(.19,.042,312),col(.846,.07,55))
fire=pal(col(.24,.041,341),col(.952,.084,87))
ice=pal(col(.327,.059,267),col(.947,.026,326))
def pts(q):return [(round(x),round(y)) for x,y in q]
def p(d,a,c):d.polygon(pts(a),fill=c)
def l(d,a,c,w=1):d.line(pts(a),fill=c,width=w,joint='curve')
def oval(d,x,y,rx,ry,c):d.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=c)
def bez(a,*segments):
    q=[a]
    for b,c,z in segments:
        for t in np.arange(1,25)/24.:
            q.append(tuple(k*(1-t)**3+3*u*t*(1-t)**2+3*v*t*t*(1-t)+w*t**3 for k,u,v,w in zip(a,b,c,z)))
        a=z
    return q
def arch(x,b,w,h,r=None):
    r=min(h*.86,w*1.17) if r is None else r
    y=b-h
    return [(x-w,b),(x-w,y+r)]+bez((x-w,y+r),((x-w,y+r*.39),(x-w*.49,y),(x,y)),((x+w*.57,y),(x+w,y+r*.45),(x+w,y+r)))+[(x+w,b)]
def bolt(d,x,y,r=2):
    oval(d,x,y+1,r+1,r+1,ink[1]);oval(d,x,y,r,r,ore[5]);l(d,[(x-1,y),(x,y-1),(x+1,y-1)],ore[9])
def grain(w,h,f,g,seed):
    a=np.random.default_rng(seed).uniform(-1,1,(max(2,round(h/g)),max(2,round(w/f)))).astype('f')
    return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def paint(im,poly,colors,value):
    x0,y0=np.maximum(0,np.floor(np.min(poly,axis=0)).astype(int))
    x1,y1=np.minimum(im.size,np.ceil(np.max(poly,axis=0)).astype(int)+1)
    if x1<=x0 or y1<=y0:return
    y,x=np.mgrid[y0:y1,x0:x1]
    mask=Image.new('L',(x1-x0,y1-y0))
    p(ImageDraw.Draw(mask),[(u-x0,v-y0) for u,v in poly],255)
    arr=np.array(colors,np.uint8)[np.rint(value(x,y)).clip(0,len(colors)-1).astype(int)]
    im.paste(Image.fromarray(arr).convert('RGBA'),(int(x0),int(y0)),mask)
def grid(k):
    a,b=speeds[k];return math.ceil(480+(W-480)*a),math.ceil(270+(H-270)*b)
levels=[188,474,768,1056]
N={};E=[];D=[];rungs=[]
def road(u,v,kind='walk',gate=''):
    q=dict(a=u,b=v,kind=kind,points=[N[u],N[v]])
    if gate:q['requires']=gate
    E.append(q)
def landing(y,data):
    last=None
    for x,key,target in data:
        N[key]=[x,y]
        if target:
            area,node=target.split('.');D.append(dict(at=key,to='snow_'+area,entry=node))
        if last:road(last,key)
        last=key
for i,(street,adjacent,apron) in enumerate([('cold','market','cold_lip'),('work','alley','steps'),('rich','exec',None)]):
    row=[(68,street,'quarters.'+street+'_stair'),(153,'w'+str(i),None),(308,'v'+str(i),None),(368,'well'+str(i),'spindle.'+adjacent)]
    if apron:row.append((444,'inner'+str(i),'spindle.'+apron))
    landing(levels[i],row)
for i,key in enumerate(('scangate','warmgate','lowergate','bottom')):
    landing(levels[i],[(727,'east'+str(i),'spindle.'+key),(833,'a'+str(i),None),(968,'b'+str(i),None),(1046,'sill'+str(i),None)])
for col0,i in [('w',0),('v',1),('a',0),('b',1),('a',2)]:
    a,b=col0+str(i),col0+str(i+1)
    road(a,b,'ladder','scanned' if col0 in 'ab' else '');rungs.append((N[a][0],N[a][1],N[b][1]))
cams={'0':(0,0,N['cold']),'中层':(0,271,N['work']),'暖风':(0,565,N['rich']),'风缝':(0,390,[308,593]),'东井':(640,0,N['east0']),'炉层':(640,565,N['east2']),'下口':(640,853,N['east3'])}
def design():
    data=dict(size=[W,H],spawn='cold',nodes=N,paths=E,doors=D,actions=[],effects=[],layers=[dict(name=k,speed=s) for k,s in speeds.items()],cameras=cams)
    (out/'walk.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    im=Image.new('RGB',(W,H),ink[1]);d=ImageDraw.Draw(im)
    for x,z in ((232,3),(890,4)):
        for y in levels[:z]:p(d,arch(x,y,104,166),ice[5])
    for gate in D:
        x,y=N[gate['at']];p(d,arch(x,y,25,74),ore[6])
    for e in E:
        l(d,e['points'],tin[5],14);l(d,e['points'],fire[11],3)
    save(im,de/'布局.png')
def rough():
    for idx,name in enumerate(('mid','bright')):
        im=Image.new('RGB',(480,270),ink[1]);d=ImageDraw.Draw(im)
        x=210+idx*48
        p(d,arch(x,213,124,203),ink[4]);p(d,arch(x,205,100,182),ice[4+idx*4])
        for j in (-1,1):
            l(d,[(x+70*j,32),(x+70*j,210)],ink[3],9)
            p(d,[(x-90,68),(x+94,33),(x+76,78),(x-102,118)],ice[5+idx*4])
        for xx in (64,364,439):p(d,arch(xx,190,28,76),ore[4]);p(d,arch(xx,190,16,63),ink[0]);oval(d,xx,120,4,5,fire[10])
        l(d,[(0,193),(480,193)],ink[3],16)
        u=222-idx*69
        for k in (-9,9):l(d,[(u+k,170),(u+k,270)],tin[6],4)
        for y in range(191,270,11):l(d,[(u-9,y),(u+9,y)],tin[9],2)
        save(im,pr/'thumbs'/('thumb_'+name+'.png'))
if __name__=='__main__':
    if '--design' in sys.argv:design();sys.exit()
    if '--thumbs' in sys.argv:rough();sys.exit()
def lamp(d,x,y,s=1):
    # Caged glass, hanging from an iron eye.
    l(d,[(x,y-11*s),(x,y-4*s)],ink[1],2)
    p(d,[(x-5*s,y-5*s),(x-2*s,y-8*s),(x+2*s,y-8*s),(x+5*s,y-5*s),(x+3*s,y+5*s),(x-3*s,y+5*s)],ore[3])
    p(d,[(x-3*s,y-4*s),(x+3*s,y-4*s),(x+2*s,y+3*s),(x-2*s,y+3*s)],fire[8])
    l(d,[(x,y-3*s),(x,y+2*s)],fire[12],2)
    l(d,[(x-4*s,y+4*s),(x+3*s,y+4*s)],ore[6],2)
def door(im,x,y,typ=0,cold=False):
    """Stone reveal, wooden inner leaf, one sidelight and a hinged brass pull."""
    d=ImageDraw.Draw(im);metal=tin if cold else ore
    b=y+1;h=(71,80,65,75)[typ%4];w=(23,25,20,22)[typ%4]
    a=arch(x,b,w+5,h+7)
    paint(im,a,ink,lambda u,v:3.9+1.12*np.sin(u*.22+v*.052)+.57*np.sin(v*.4)-1.8*((b-v)<9))
    l(d,a[:29],ink[2],4);l(d,a[24:44],ink[7],2)
    for k in [8,16,25,33,41]:
        u,v=a[k];l(d,[(u,v),(x+(u-x)*.79,v+5)],ink[2],2)
    q=arch(x,b,w,h)
    p(d,q,metal[4]);l(d,q[11:45],metal[7],2)
    inset=arch(x+1,b,w-4,h-5)
    p(d,inset,ink[0]);l(d,inset[:16],metal[6],2)
    p(d,arch(x+4,b-1,w-10,h-10),ink[2])
    for j in range(3):
        u=x+3+j*4
        l(d,[(u,y-h+18+j),(u-1,y-4)],metal[3])
    oval(d,x+3,y-h+21,8,9,metal[5]);oval(d,x+3,y-h+21,6,7,ink[1])
    oval(d,x+3,y-h+21,5,5,fire[6] if not cold else ice[5])
    l(d,[(x-2,y-h+20),(x+7,y-h+20)],ink[3])
    l(d,[(x+3,y-h+16),(x+3,y-h+25)],ink[3])
    l(d,[(x-w+6,y-h+27),(x-w+6,y-4),(x+5,y-4)],fire[8],2)
    l(d,[(x-w+8,y-h+23),(x-w+8,y-6)],fire[5])
    for yy in (y-11,y-39):l(d,[(x+w-6,yy),(x+9,yy)],metal[5],2)
    oval(d,x-4,y-26,2,3,metal[7]);oval(d,x-4,y-26,1,2,ink[1])
    l(d,[(x-w-6,y),(x-13,y-2),(x+w+4,y-2)],metal[7],2)
    l(d,[(x-w-7,y+2),(x+w+6,y+2)],ink[1],3)
    if typ==0:
        l(d,[(x-7,y-10),(x-2,y-10),(x-2,y-14),(x+3,y-14),(x+3,y-18),(x+8,y-18)],fire[8],2)
    l(d,[(x-1,b-h-7),(x-1,b-h-15),(x+7,b-h-15),(x+7,b-h-11)],metal[3],3)
    lamp(d,x+7,b-h-5)
def distance():
    w,h=grid('back');y,x=np.mgrid[:h,:w]
    v=grain(w,h,52,120,119)
    cloud=grain(w,h,14,51,478)
    z=.9+v+.56*cloud+1.55*np.cos(y/35+x/110)
    for cx,cy in [(254,94),(640,122),(192,318),(701,336),(228,512),(666,587),(618,815)]:
        z+=8.8*np.exp(-((x-cx+.38*(y-cy))/112)**2-((y-cy)/148)**2)
    base=pal(col(.245,.052,280),col(.835,.055,313),22)
    z+=2.3*np.clip(np.cos((x+y*.51)/17),.15,.93)+2
    im=Image.fromarray(np.array(base,'uint8')[np.rint(z).clip(0,21).astype(int)]).convert('RGBA')
    distant_city(im)
    return im
def glow(im,x,y,r,h,c,amount,skew=.0):
    # Tint only existing material. The window openings keep their alpha.
    b=(max(0,x-r),max(0,y-h),min(im.width,x+r),min(im.height,y+h))
    arr=np.array(im.crop(b));v,u=np.mgrid[b[1]:b[3],b[0]:b[2]]
    fall=np.clip(1-((u-x+(v-y)*skew)/(r*.94))**2-((v-y)/h)**2,0,1)
    a=(np.rint(12*fall**2)/12*amount)[:,:,None]
    arr[:,:,:3]=np.rint(arr[:,:,:3]*(1-a)+np.array(c)*a).astype('uint8')
    im.paste(Image.fromarray(arr),b[:2])
def spire(d,x,y,w,h,C,seed):
    r=Random(seed);b=y-h
    a=bez((x-w-4,b),((x-w*.39,b-6),(x-2,b-h*.33),(x,b-h*.57)),((x+4,b-h*.28),(x+w*.45,b-3),(x+w+4,b+2)))
    p(d,[(x-w,y),(x-w,b),(x+w,b),(x+w,y)],C[3])
    p(d,[(x+1,b),(x+w,b),(x+w,y),(x+w*.32,y)],C[5])
    p(d,a,C[2]);l(d,a[24:],C[7],2)
    l(d,[(x-w-1,b+2),(x+1,b+3),(x+w,b+2)],C[6],2)
    l(d,[(x,b-h*.53),(x,b-h*.61)],C[4])
    for j in range(b+13,y-2,15):
        for u in range(x-w+6,x+w-2,9):
            c=C[r.choice([1,2,4])] if r.random()>.27 else mix(C[7],fire[9],.51)
            p(d,arch(u,j,2,8),c)
    for a in (-1,1):
        l(d,[(x+w*a,y-3),(x+w*a,b+8)],C[2 if a<0 else 7],2)
def return_wall(im):
    d=ImageDraw.Draw(im)
    for o in (0,640):
        for j,y in enumerate(levels[:3+int(o>0)]):
            cx=o+[237,208,239,201][j]+(12 if o else 0)
            a=y-9-(181,237,217,244)[j]
            p(d,[(cx-12,a-19),(cx-7,a-24),(cx+8,a-23),(cx+11,a-17),(cx+6,a-1),(cx-5,a-1)],ink[3])
            l(d,[(cx+4,a-1),(cx+10,a-18),(cx+7,a-22)],tin[6],2)
            bolt(d,cx,a-11)
            if j<2:
                rng=Random(cx*3+y)
                for u in [cx-84,cx-64,cx+39]:
                    v=y-15
                    snow=bez((u,v),((u+8,v-2),(u+8,v-5),(u+17,v-4)),((u+28,v-4),(u+25,v),(u+39,v)))
                    p(d,snow+[(u+13,v+2)],ice[6]);l(d,snow[15:30],ice[9])
                    for dx in (5,10,14):
                        h=rng.randint(3,9);p(d,[(u+dx-2,v),(u+dx+1,v+h),(u+dx+2,v)],ice[6])
                for sign in (-1,1):
                    r=89 if j==2 else 100
                    u=cx+sign*r;v=a+102
                    l(d,[(u-sign*4,v-25),(u,v-6),(u,v+20)],tin[6],2)
                    for k in range(6):
                        u1=u-sign*(4+k);v1=v-20-k*4
                        p(d,[(u1+sign*6,v1-2),(u1,v1+rng.randrange(3,18)),(u1-sign*2,v1)],ice[rng.randint(5,8)])
            # Strata follow the compression at the abutment.
            for sign in (-1,1):
                x=o+(22 if sign<0 else 461)
                z=bez((x,y-216),((x-sign*23,y-196),(x-sign*31,y-151),(x-sign*15,y-115)),((x-sign*9,y-75),(x-sign*19,y-34),(x-sign*54,y-9)))
                l(d,z,ink[2],6);l(d,z[3:15],ink[4],2);l(d,z[-22:],ink[3],3)
                l(d,[(x,y-20),(x-sign*3,y-8),(x-sign*29,y-4)],ink[2],6)
            if o:
                drain=bez((o+405,y-156),((o+402,y-83),(o+427,y-61),(o+412,y-35)),((o+405,y-18),(o+381,y-36),(o+379,y-3)))
                l(d,drain,ink[1],13);l(d,drain,ore[3],8);l(d,drain[3:43],tin[4],4);l(d,drain[6:22],ore[6])
                for k in (0,11,24,47):
                    u,v=drain[k];l(d,[(u-8,v),(u+8,v)],ink[1],5);l(d,[(u-7,v-1),(u+5,v-1)],tin[5],2)
                bend=bez((o+405,y-132),((o+405,y-173),(o+406,y-181),(o+442,y-181)),((o+451,y-181),(o+459,y-181),(o+482,y-181)))
                l(d,bend,ink[1],14);l(d,bend,ore[3],9);l(d,bend,tin[4],5);l(d,bend[6:19],ore[6])
                for u in (437,452):l(d,[(o+u,y-187),(o+u,y-175)],tin[3],4)
                oval(d,o+380,y-5,15,5,ink[1]);oval(d,o+380,y-6,11,3,tin[4]);oval(d,o+381,y-7,8,2,ink[1])
                l(d,[(o+371,y-6),(o+375,y-5),(o+384,y-5)],tin[7])
    for j,entry in enumerate(D):
        x,y=N[entry['at']];h=(71,80,65,75)[1+j%3]
        door(im,x,y,1+j%3,x<130 or x>640)
        if x<130:
            l(d,[(x-5,y-15),(x,y-20),(x+5,y-15),(x+4,y-11),(x-4,y-11),(x-4,y-16)],ore[8])
        elif x==444:
            l(d,[(x-6,y-11),(x-4,y-15),(x,y-17),(x+4,y-15),(x+6,y-11)],ore[9],2)
        else:
            d.ellipse((x-4,y-19,x+4,y-11),outline=ore[8],width=1)
            l(d,[(x,y-19),(x,y-11)],ore[8])
        glow(im,x+7,y-h-4,38,40,fire[8],.19)
        glow(im,x-14,y-7,30,18,fire[7],.21)
        lamp(d,x+7,y-h-4)
def headframe(d,x,b,k,C):
    for u in (x-33,x+43):
        l(d,[(u,b),(x+(u-x)*.33,b-111)],C[3],7)
        l(d,[(u+1,b),(x+(u-x)*.33+2,b-111)],C[5],2)
    for j in range(2):
        d.ellipse((x-16+j*3,b-118+j*3,x+16-j*3,b-86-j*3),outline=C[4-j],width=2)
    for j in range(6):
        t=math.pi*j/3;l(d,[(x,b-102),(x+12*math.cos(t),b-102+12*math.sin(t))],C[4],2)
    l(d,[(x-16,b),(x-16,b-103)],C[3],2);l(d,[(x+15,b-102),(x+15,b)],C[2],2)
    l(d,[(x-22,b-77),(x+22,b-77)],C[4],6)
    p(d,[(x-14,b-61),(x+14,b-61),(x+8,b-37),(x-9,b-37)],C[3])
    l(d,[(x-14,b-58),(x+14,b-58)],C[6],2)
    l(d,[(x-16,b-60),(x+15,b-60)],C[4],2)
def distant_city(im):
    # The ice is brightest just beyond the hoist. Mine-cage towers disappear in steam below.
    rng=Random(732);w,h=im.size
    for j,(x,y) in enumerate([(227,139),(656,148),(197,356),(676,368),(244,578),(643,568),(625,778)]):
        glow(im,x+27,y-48,149,156,(ice[12],ice[10],fire[10],ore[9])[j//2],.87,.29)
        d=ImageDraw.Draw(im)
        for k in range(2):
            c=pal([ice[6],ink[4]][k],[ice[10],ice[8]][k],9)
            b=y-6+k*45
            if j%2 and k:
                headframe(d,x+(24 if j==1 else -37),b,k,c)
            for n in range(7):
                if (j%2 and k and 1<=n<=5) or (j>=4 and 2<=n<=4):continue
                u=x-136+n*43+rng.randint(-9,9)
                spire(d,u,b,rng.randint(13,25),rng.randint(24,74)+k*3,c,n+j*13)
            # The support and its feet are a single continuous arcade.
            for u in range(x-167,x+154,77):
                a=arch(u+38,b+105,37,96,33)
                p(d,[(u-3,b-2),(u-3,b+106)]+a+[(u+79,b+106),(u+79,b-2)],c[2])
                l(d,a[3:47],c[5],2)
            l(d,[(x-167,b),(x+217,b)],c[1],6)
        glow(im,x+6,y+30,214,65,ice[9] if j<4 else ore[9],.49)
def trim(im):
    d=ImageDraw.Draw(im)
    for o in (0,640):
        for j,y in enumerate(levels[:3+int(o>0)]):
            cx=o+[237,208,239,201][j]+(12 if o else 0)
            for side in (-1,1):
                x=cx+side*(113 if j!=2 else 102)
                v=y-9-(181,237,217,244)[j]+100
                for u in (v+2,y-40):
                    a=bez((x-16,u-2),((x-5,u+2),(x+10,u+1),(x+15,u-2)))
                    l(d,a,ink[1],9);l(d,a,ore[4],5);l(d,a[2:15],ore[7])
                    bolt(d,x+4,u,2)
                for k in (0,1,3):
                    u=x-8+5*k
                    l(d,[(u,v+5),(u,v+12+k*3),(u-1,v+14+k*4)],ink[2],2)
            a=bez((o+5,y+41),((o+85,y+45),(o+74,y+19),(o+179,y+17)),((o+268,y+14),(o+344,y+6),(o+412,y+41)))
            l(d,a,ink[0],5);l(d,a[12:29],ore[4],2)
            for x in [o+27,o+161,o+273,o+417]:
                l(d,[(x-5,y+2),(x,y+12),(x+6,y+13)],ink[1],4);bolt(d,x,y+6)
            for k in range(16):
                x=o+(k*43+j*11)%459
                l(d,[(x,y+2),(x+7+k%7,y+2)],tin[4 if k%3 else 7])
    for gate in D:
        x,y=N[gate['at']];h=(71,80,65,75)[1+D.index(gate)%3]
        glow(im,x+7,y-h-4,51,48,fire[9],.35)
        glow(im,x-14,y-7,35,22,fire[8],.30)
    for x,y in [(249,89),(850,81),(198,318),(902,338),(191,630),(941,589),(862,928)]:
        glow(im,x,y,142,161,ice[9] if y<500 else ore[9],.27,.45)
def frame(im,cx,cy,j,east):
    # Recessed, lancet-shaped mine galleries. The glazing is real negative space.
    d=ImageDraw.Draw(im);w=100 if j!=2 else 89;ht=(181,237,217,244)[j]
    b=cy-9;top=b-ht
    a=arch(cx,b,w+22,ht+19,121)
    l(d,a,ink[1],24);l(d,a[11:43],ink[4],4)
    q=arch(cx,b,w+8,ht+8,111)
    l(d,q,ink[5],9);l(d,q[:24],tin[6],3);l(d,q[29:44],ore[4],3)
    l(d,q[16:25],tin[9])
    for k in (7,13,19,26,33,40,46):
        u,v=q[k];l(d,[(u,v),(cx+(u-cx)*1.14,v-13)],ink[2],3)
    outline=arch(cx,b,w,ht,104)
    p(d,outline,(0,0,0,0));l(d,outline,tin[3],5)
    # Liquid metal tracery, gathered at the spring line.
    r=32 if j%2==0 else 27
    mid=top+55
    for sign in (-1,1):
        k=sign*(w-5)
        a=bez((cx+k,b),((cx+k,mid+43),(cx+k,mid+22),(cx+sign*r,mid)),((cx+sign*(r-3),mid-15),(cx+sign*23,top+13),(cx+sign*12,top+1)))
        l(d,a,ink[2],6);l(d,[(u-1,v) for u,v in a[:33]],tin[6],2)
        q=bez((cx+sign*58,b),((cx+sign*58,mid+56),(cx+sign*58,mid+44),(cx,mid+r)),((cx+sign*42,mid+r),(cx+sign*78,mid+19),(cx+sign*(w-3),top+86)))
        l(d,q,tin[3],4);l(d,q[:17],tin[5])
    for rad,c,wid in [(r+3,ink[2],5),(r,tin[6],2),(r-3,ink[2],2)]:
        d.ellipse((cx-rad,mid-rad,cx+rad,mid+rad),outline=c,width=wid)
    for k in range(6):
        def ray(a,s):
            t=(a/3-.5)*math.pi
            return cx+s*math.cos(t),mid+s*math.sin(t)
        q=bez(ray(k,3),(ray(k-.63,.61*r),ray(k-.24,.68*r),ray(k,r)),(ray(k+.34,.66*r),ray(k+.51,.53*r),ray(k,3)))
        l(d,q,tin[3],2);l(d,q[5:20],tin[6])
    bolt(d,cx,mid,4)
    for sign in (-1,1):
        x=cx+sign*(w+13)
        for width,c in [(24,ink[2]),(17,ink[4]),(10,ink[3]),(4,ink[5])]:
            l(d,[(x+2,top+100),(x,b)],c,width)
        q=bez((x-19,b),((x-17,b-14),(x-12,b-8),(x-11,b-33)),((x-2,b-30),(x+11,b-32),(x+13,b-30)),((x+11,b-13),(x+18,b-5),(x+23,b)))
        p(d,q,ink[2]);l(d,q[4:37],tin[5],2)
    l(d,[(cx-w-16,b-2),(cx+w+16,b-2)],ink[2],13)
    l(d,[(cx-w+6,b-7),(cx+w-13,b-7)],tin[6],2)
    # Prismatic light enters only through the aperture, at the same slant across levels.
    a0=np.asarray(im.crop((cx-193,cy-252,cx+154,cy))).copy()
    y,x=np.mgrid[-252:0,-193:154];z=x+.54*y
    m=(a0[:,:,3]>0)&(y>-ht-10)
    dv=(np.exp(-((z+83)/38)**2)*3.6+np.exp(-((z+138)/9)**2)*1.65)*np.clip(-y/85,0,1)
    v=np.rint(dv).astype(int)
    pal0=np.array([col(.81,.036,265),col(.89,.056,283)])[int(east)].astype(float)
    a0[m,:3]=(a0[m,:3]*(1-v[m,None]*.075)+pal0*v[m,None]*.075).astype('uint8')
    im.paste(Image.fromarray(a0),(cx-193,cy-252))
def deck(d,offset,y,j):
    bottom=bez((offset-1,y+46),((offset+71,y+46),(offset+77,y+17),(offset+157,y+16)),((offset+250,y+14),(offset+371,y+13),(offset+400,y+38)),((offset+413,y+48),(offset+450,y+69),(offset+480,y+76)))
    p(d,[(offset,y),(offset+480,y)]+bottom[::-1],ink[1]);l(d,bottom,tin[3],4)
    l(d,[(offset,y+6),(offset+481,y+6)],tin[3],11)
    for i in range(12):
        u=offset+i*41
        l(d,[(u,y),(u+40,y)],tin[6+(i+j)%2],2)
        if i%4!=1:l(d,[(u+4,y+10),(u+26,y+10)],ore[4],2)
        bolt(d,u+4,y+6,1)
def ladder(im,u,a,b):
    d=ImageDraw.Draw(im)
    for sign in (-1,1):
        x=u+sign*11
        l(d,[(x,a+1),(x,b+5)],ink[0],8)
        l(d,[(x,a+1),(x,b+2)],tin[4],5)
        l(d,[(x-1,a),(x-1,b-3)],tin[7])
        q=bez((x,a+3),((x,a-12),(x-sign*2,a-26),(x+sign*4,a-26)),((x+sign*13,a-26),(x+sign*10,a-8),(x+sign*12,a+4)))
        l(d,q,ink[1],6);l(d,q,tin[5],3);l(d,q[5:28],tin[8])
        for v in (a+5,b+3):
            p(d,[(x-7,v+4),(x-4,v-6),(x+3,v-8),(x+7,v+4)],ore[4]);bolt(d,x,v)
    n=round((b-a)/12)
    for j in range(1,n):
        y=a+round((b-a)*j/n)
        l(d,[(u-12,y),(u+12,y)],ink[1],5)
        l(d,[(u-11,y-1),(u+11,y-1)],tin[5],3)
        l(d,[(u-9,y-2),(u+8-j%4,y-2)],ore[8] if j%5==3 else tin[8])
def full():
    ls={k:Image.new('RGBA',grid(k)) for k in speeds};ls['back']=distance()
    im=ls['main'];w,h=im.size;yy,xx=np.mgrid[:h,:w]
    v=2.55+1.05*grain(w,h,38,85,32)+.67*grain(w,h,9,39,44)+.44*np.sin(xx/19+2*np.cos(yy/93))
    v+=np.clip(2.2-abs((xx%640)-235)/76,0,2)
    im.paste(Image.fromarray(np.array(ink,'uint8')[np.rint(v).clip(0,9).astype(int)]))
    d=ImageDraw.Draw(im)
    for o in [0,640]:
        for j,y in enumerate(levels[:3+int(o>0)]):
            frame(im,o+[237,208,239,201][j]+(12 if o else 0),y,j,o>0)
            deck(d,o,y,j)
    trim(im)
    return_wall(im)
    for x,a,b in rungs:ladder(im,x,a,b)
    for x,a,b in rungs:
        for side in (-1,1):
            u=x+11*side
            for y in range(a+37,b-19,71):
                l(d,[(u-3,y),(u+3,y)],ore[3],9);l(d,[(u-3,y-3),(u+3,y-3)],ore[7]);bolt(d,u,y,1)
                l(d,[(u-1,y+4),(u-1,y+21)],ore[5])

    # Immediate framing of the two shaft walls, projecting lips at the floor changes.
    d=ImageDraw.Draw(ls['front']);h=ls['front'].height
    for o in [0,730]:
        for x,s in [(o,1),(o+479,-1)]:
            q=[(x+s*(9+4*math.cos(y/44)+5*math.sin(y/86)+2*math.cos(y/17)),y)for y in range(0,h+7,6)]
            p(d,[(x-s*17,0)]+q+[(x-s*17,h)],ink[0]);l(d,q,tin[2],3)
    return ls
def comp(ls,cam):
    x,y,(u,v)=cam;im=Image.new('RGBA',(480,270))
    for k,(a,b) in speeds.items():
        xx,yy=round(x*a),round(y*b);im.alpha_composite(ls[k].crop((xx,yy,xx+480,yy+270)))
        if k=='main':im.alpha_composite(Image.fromarray(Snow.chen_frame(7)),(u-x-28,v-y-56))
    return im
def outputs(ls):
    for k,im in ls.items():save(im,out/(k+'.png'))
    for label,cam in cams.items():
        im=comp(ls,cam);save(im,pr/f'final_cam_{label}.png')
        if label=='0':save(im,pr/'final.png');save(im.resize((1920,1080),0),pr/'final_1920.png')
    route=ls['main'].copy();d=ImageDraw.Draw(route)
    for e in E:l(d,e['points'],fire[10],4)
    for a in D:oval(d,*N[a['at']],6,6,fire[11])
    save(route,pr/'路线.png')
def checks(ls):
    from snow_orefold_art import labels8
    f=pr/'selfcheck/分层';f.mkdir(exist_ok=True,parents=True)
    for k,im in ls.items():
        assert im.size==grid(k)
        assert set(np.unique(np.asarray(im.getchannel('A'))))<={0,255}
        g,loose=labels8(im)
        print(k,'孤立块',loose[:15]);assert not loose
        mat=Image.new('RGB',im.size,'#b8a08f');mat.paste(im,mask=im.getchannel('A'));save(mat,f/(k+'.png'))
    for x,y,z in rungs:
        test=Image.new('RGBA',(W,H));ladder(test,x,y,z)
        test=test.crop((x-29,y-33,x+30,z+12))
        assert len(labels8(test)[1])==1
        for dx in (-11,11):
            assert all(test.getpixel((29+dx,i-y+33))[3] for i in range(y,z+1))
        save(test.resize((test.width*4,test.height*4),0),f/f'梯_{x}_{y}.png')
    for label,cam in cams.items():
        result=check_image(np.asarray(comp(ls,cam)),'block_room');print(report(result,label))
        assert all(v['level']!='FAIL' for v in result)

if __name__=='__main__':
    ls=full()
    if '--preview' in sys.argv:outputs(ls)
    if '--check' in sys.argv:checks(ls)
