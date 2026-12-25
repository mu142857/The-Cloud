"""镇上傍晚四整屏：龙窑、面铺、糖铺、面摊，新做的火和烟全挂上。底是 town_map 出的傍晚屏（四_窑、四_糖、晚_mian_evening、晚_摊_evening），放临时夹。python3 -B 傍晚四屏.py 临时夹"""
import sys; from 傍晚看 import *; from 烟动 import 帘
火=json.loads((FO/'火.json').read_text()); 摊=json.loads((O/'面摊.json').read_text()); 烟=json.loads((O/'烟/烟.json').read_text())
是晚=lambda e: 'evening' in e.get('when',['evening'])
def 挂(im,e,n,x,y,夹,让=None):
    o=Image.new('RGBA',im.size); o=放(o,e,n,x,y,夹); a=np.array(o)
    if e.get('dusk')!=[1,1,1]: a[...,:3]=np.round(a[...,:3]*晚色)
    if 让 is not None: a[让]=0
    o=Image.fromarray(a)
    if e.get('add'): p=np.array(im).astype(int); q=np.array(o).astype(int); p[...,:3]=np.clip(p[...,:3]+q[...,:3]*q[...,3:]//255,0,255); return Image.fromarray(p.astype(np.uint8))
    im=im.copy(); im.alpha_composite(o); return im
def 差(im,k,x,y): b=np.array(屋底(*房[k],x,y,480,270)).astype(float); p=np.array(im); return (np.abs(p[...,:3]-b[...,:3]*晚色).max(-1)>5)|(b[...,3]==0)
def 准备():
    开=lambda f: Image.open(T+f+'.png').convert('RGBA'); 窑,面,糖,摊_=开('四_窑'),开('晚_mian_evening'),开('四_糖'),开('晚_摊_evening'); 席=帘(60,190)(None); 窑墙=np.zeros((270,480),bool); 深=np.array(糖)[...,0]<120
    for 哪 in ('前墙','前景'):
        if (G/f'art/newlook/areas/sand_yaopo/houses/yao/{哪}.png').exists(): 窑墙|=np.array(屋底('sand_yaopo','yao',2200,-70,480,270,哪))[...,:3].sum(-1)!=74
    找=lambda L,*名: [e for e in L if any(e['pic'].startswith(m) for m in 名) and 是晚(e)]
    return [(窑,2200,-70,[(e,FO,None) for e in 找(火,'龙窑火眼')]+[(e,FO,窑墙) for e in 找(火,'窑里火眼')]+[(e,O/'烟',None) for e in 找(烟,'大烟囱')]),
            (面,60,190,[(e,O/'烟',席) for e in 找(烟,'面铺')]+[(e,FO,差(面,'mian',60,190)) for e in 找(火,'面铺')]),
            (糖,6450,130,[(e,O/'烟',深) for e in 找(烟,'炊烟_帐篷1')]+[(e,FO,差(糖,'tang',6450,130)) for e in 找(火,'糖铺')]+[(e,FO,None) for e in 找(火,'糖锅')]),
            (摊_,7120,420,[(e,O,None) for e in 找(摊,'面摊')])]
def 出(q,n):
    im,x,y,L=q
    for e,夹,让 in L: im=挂(im,e,n,x,y,夹,让)
    return im
if __name__=='__main__':
    P=准备(); W=Image.new('RGB',(1928,1088),(12,8,8))
    for i,q in enumerate(P): print(len(q[3]),end=' '); W.paste(出(q,6).convert('RGB').resize((960,540),0),(i%2*968,i//2*548))
    W.save(O/'傍晚四屏.png'); F=[]
    for n in range(0,48):
        W=Image.new('RGBA',(964,544),(12,8,8,255)); [W.paste(出(q,n),(i%2*484,i//2*274)) for i,q in enumerate(P)]; F.append(W)
    存动('傍晚四屏_动图.gif',F,1)
