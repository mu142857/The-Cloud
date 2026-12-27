"""把火、面摊、盆、飞絮放回画面里出动图，给人看的。python3 -B 动图.py"""
import sys,math; from 火 import *; from PIL import ImageChops
J={e['pic'][:-4]:e for e in json.loads((FO/'火.json').read_text())}; 柱=next(q for q in json.loads((G/'data/maps/sand_jing.json').read_text())['wide'] if q['layer']=='光柱' and 'yaopo' in q['pic']); 柱图=Image.open(G/柱['pic'].removeprefix('res://planets/')).convert('RGBA')
def 加(im,t,p): l=Image.new('RGBA',im.size); l.paste(t,p); m=np.array(l); m[m[...,3]==0]=0; return ImageChops.add(im.convert('RGB'),Image.fromarray(m[...,:3])).convert('RGBA')
def 放(im,e,n,x,y,夹=FO):
    s=Image.open(夹/e['pic']).convert('RGBA'); W_,H_=e['size']; i=n%e['cells']; c=s.crop((i*W_,0,i*W_+W_,H_)); p=(e['at'][0]-x,e['at'][1]-y)
    if e.get('add'): return 加(im,c,p)
    l=Image.new('RGBA',im.size); l.paste(c,p); im.alpha_composite(l); return im
def 屋底(b,h,x,y,w,ht,哪='室内'): A,at=屋(b,h,哪); im=Image.new('RGBA',(w,ht),(30,22,22,255)); t=Image.fromarray(A); im.paste(t,(at[0]-x,at[1]-y),t); return im
def 存动(名,F,f): F=[q.convert('RGB').resize((q.width*f,q.height*f),0).quantize(256,dither=0,kmeans=2) for q in F]; F[0].save(O/名,save_all=True,append_images=F[1:],duration=100,loop=0); print(名,F[0].size,len(F))
格=[('矿道油灯1',1610,490,None),('矿道油灯3',2655,550,None),('龙窑火眼',2190,110,None),('窑里火眼1',1950,240,('sand_yaopo','yao')),('缸屋小炉',2000,-1620,('sand_qu_s2','gang')),('淘家油灯',2726,-1240,('sand_qu_x2','tao'))]
if __name__=='__main__':
    w,h=130,92; F=[]; 底图=[]
    for 名,x,y,r in 格: 底图.append(Image.fromarray(取(x,y,w,h)) if r is None else 屋底(r[0],r[1],x,y,w,h,*r[2:]))
    for 排,叫 in enumerate(('矿道和龙窑','窑里缸屋淘家')):
        F=[]
        for n in range(48):
            W=Image.new('RGBA',(3*w+8,h),(12,8,8,255))
            for i,(名,x,y,r) in enumerate(格[排*3:排*3+3]):
                im=底图[排*3+i].copy()
                for k,e in J.items():
                    if k.startswith(名): im=放(im,e,n,x,y)
                if 名[0]=='矿': im=加(im,柱图,(柱['at'][0]-x,柱['at'][1]-y))
                W.paste(im,(i*(w+4),0))
            F.append(W)
        存动(f'火_{叫}_动图.gif',F,3)
    T='/private/tmp/claude-501/s/258972481156/scratchpad/door/'; a=Image.open(T+'t1.png').convert('RGBA').crop((160,70,340,170)); b=Image.open(O/'暗渠_木盆.png'); F=[]
    for n in range(24): im=a.copy(); im.paste(b,(51,53+round(1.2*math.sin(n/24*2*math.pi))),b); F.append(im)
    存动('暗渠_木盆_动图.gif',F,5)
