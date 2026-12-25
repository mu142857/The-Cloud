"""傍晚楼上点着的窗，第 1 轮：六扇新的，加车马店塔窗（原来在 屋顶窗口/时段/ 里，改到这儿）。屋里那盏灯在哪边，窗里就从哪边亮。
python3 -B -W ignore 傍晚灯.py [--看 出.png]    出 待审/傍晚的灯/lamps/：窗_<名>_<第几步>.png、窗照_<名>_<第几步>.png、件_加.json
件_加.json 是要接在 art/newlook/lamps/件.json 后头的几行，scripts/morning.gd 现成就认：层「墙」= 贴在街上房子的前墙上，「房」= 她进了屋跟前墙一起淡，
「晚」= 天黑到几成亮。同一扇分四步亮，每步差一点点，看着是慢慢点起来的。窗照 是加亮的：窗台、窗侧、檐底，照墙自己的颜色乘的，墙上的裂缝纹理都在。
灯什么时候点，照屋里那盏的「晚」（云/tools/sand_town/街影/屋里的灯.py），里外一起亮。车马店那扇在塔上，塔画在 屋身 里，她进了店塔还立着，所以没有「房」；塔上那间进不去，屋里没有画"""
import json,sys; from pathlib import Path; import numpy as np; from PIL import Image
HH=Path(__file__).resolve().parent; C=HH.parents[3]/'cloud_steam'; D=HH.parents[2]/'art/sand_town/沙漠房子/待审'; OUT=D/'傍晚的灯/lamps'
在={k:v['在'] for k,v in json.loads((C/'data/sun/taowa.json').read_text())['屋'].items()}
屋灯=[q for q in json.loads((C/'art/newlook/lamps/件.json').read_text()) if q['图']=='火苗' and q['时']=='晚']
阶=np.array([(92,46,32),(124,64,38),(158,88,46),(190,122,60),(216,162,85),(232,187,113),(243,211,148)])      # 和街上点着的灯笼同一条色
# 名: 屋, 窗洞的框, 洞里多暗算洞, 灯在哪（屋子图里）, 光走多远, 多亮, 窗台顶那一行, 露不露火苗
窗={'银行':('sand_huaishu/bank',(47,121,52,133),200,(63,140),26,5.2,134,0),
 '瓦匠':('sand_huaishu/yan',(89,163,111,180),62,(93,163),19,5.6,180,0),
 '通铺':('sand_yaopo/pu',(145,101,154,112),52,(149,106),8,5.4,112,1),
 '敲鼓':('sand_ji_s3/gu',(26,52,46,72),0,(17,64),26,5.6,71,0),
 '药铺':('sand_ji_x3/yao',(115,49,134,70),64,(90,38),42,5.6,70,0),
 '歇脚':('sand_qu_s3/xie',(112,78,126,94),46,(122,72),17,5.4,92,0),
 '车马店':('sand_zhenxi/che',(77,89,92,107),60,(82,99),10,5.4,109,1)}
def 图(k):
    b,h=k.split('/'); o=None
    for n in('屋身','前墙'):
        p=D/f'屋顶窗口/areas/{b}/houses/{h}/{n}.png'; p=p if p.exists() else C/f'art/newlook/areas/{b}/houses/{h}/{n}.png'; a=Image.open(p).convert('RGBA'); o=a if o is None else Image.alpha_composite(o,a)
    return np.array(o)
def 挪(m,x,y): return np.roll(np.roll(m,x,1),y,0)
def 画(名):
    k,(x0,y0,x1,y1),黑,(lx,ly),远,亮,台,露=窗[名]; a=图(k).astype(float); H,W=a.shape[:2]; Y,X=np.mgrid[0:H,0:W]; 框=(X>=x0)&(X<x1)&(Y>=y0)&(Y<y1); 深=a[...,:3].max(-1)
    if 名=='敲鼓': 洞=(np.hypot(X-35.2,Y-61.6)<9.4)&(深<96)&(X!=35)&(Y!=62); 洞&=np.abs(a[...,:3]-a[62,35,:3]).max(-1)>9
    elif 名=='车马店': 洞=框&(np.array(Image.open(D/'屋顶窗口/areas/sand_zhenxi/houses/che/原_屋身.png').convert('RGBA'))[...,:3].max(-1)<60)
    else: 洞=框&(深<黑)
    影=np.zeros((H,W),bool); 盒=lambda *q:(X>=q[0])&(X<q[2])&(Y>=q[1])&(Y<q[3])
    # 逆着光的东西：照屋里那张图上窗边真有的画
    if 名=='银行': 影|=盒(49,126,51,127)|盒(48,127,52,131)|盒(47,131,52,133)
    if 名=='瓦匠': 影|=盒(107,171,111,180)|(盒(105,174,111,180)&(X+Y>281))|盒(89,177,111,180)
    if 名=='通铺': 影|=盒(150,108,154,112)&~((Y==108)&(X==153))|盒(145,110,154,112)
    if 名=='敲鼓': 影|=盒(38,64,44,72)&(np.hypot(X-41,Y-68)<3.4)
    if 名=='药铺': 影|=盒(115,51,134,52)|盒(118,52,119,54)|((np.abs(X-118)<=(Y-53)*.45)&盒(115,54,122,60))|盒(122,52,123,53)|((np.abs(X-122)<=(Y-52)*.4)&盒(119,53,125,57))|盒(130,52,131,55)|((np.abs(X-130)<=(Y-54)*.42)&盒(126,55,134,62))|盒(115,67,134,68)|((np.hypot((X-120.5)*.9,Y-65)<2.5)&(Y<67))|盒(119,62,122,63)|((np.hypot((X-129.5)*.8,Y-65.6)<1.9)&(Y<67))
    if 名=='车马店': 影|=盒(77,92,92,93)|盒(77,105,92,106)|((Y>107-np.minimum(4,(X-83)*.5))&盒(84,100,92,109))|(np.hypot((X-88)*.85,Y-94.6)<1.9)|盒(80,102,85,105)&(Y-101>=np.abs(X-82)-1)
    铁=np.zeros((H,W),bool)
    if 名=='瓦匠': 铁=((X==89)|(X==97)|(Y==168)|(Y==169))&盒(89,163,98,170)      # 吊着的铁笼灯，下半截正好露在窗里
    if 名=='通铺': 铁=((X==146)|(X==153))&盒(145,101,154,109)|(Y==109)&盒(147,109,153,110)
    r=np.random.default_rng(len(名)*7+x0); 粗=r.random((H//3+2,W//3+2)); 噪=np.kron(粗,np.ones((3,3)))[:H,:W]-.5
    步=[]; d=np.hypot(X+.5-lx,(Y+.5-ly)*1.05)
    for 几,(k远,k亮) in enumerate(((.42,.45),(.66,.70),(.86,.9),(1,1))):
        格=[]
        for f in range(6):
            抖=(0,.22,-.12,.3,.05,-.2)[f]; 近=d[洞].min(); 宽=np.ptp(d[洞]); 级=亮*k亮-3.6*((d-近)/宽).clip(0,None)**.8/k远**.5+噪*.8+抖*(1 if 露 else .7); 级=级-1.1*(洞&~挪(洞,0,1))-.7*(洞&~挪(洞,1,0)); 级=np.clip(np.round(级),0,5).astype(int); o=np.zeros((H,W,4)); o[洞,:3]=阶[级[洞]]; o[洞,3]=255
            q=影&洞; o[q,:3]=np.where((级[q]>3)[:,None],(98,50,34),(72,36,30)); 沿=q&~挪(q,1 if lx<(x0+x1)/2 else -1,0)&(级>2); o[沿,:3]=(150,84,48); q=铁&洞; o[q,:3]=(70,38,32)
            if 露:                                                                       # 火苗：底宽头尖，尖头左右摆
                h=(4,5,4,5,5,4)[f] if 几>1 else 2+几; 歪=(0,0,1,1,0,-1)[f] if 几>1 else 0
                for v in range(h):
                    w=0 if v>=h-2 else 1; c=(255,238,178) if v<max(1,h-3) else (252,196,104)
                    for u in range(-w,w+1):
                        yy,xx=ly+1-v,lx+u+(歪 if v==h-1 else 0)
                        if 洞[yy,xx] and not 铁[yy,xx]: o[yy,xx,:3]=c if u==0 else (250,176,88)
            格.append(o)
        步.append(格)
    # 照出来的：窗侧（朝着光的那边）、窗台顶、檐底，再往外墙上只有一小圈
    有=a[...,3]>127; 外=有&~洞; dy=np.where(Y<y0,y0-Y,np.where(Y>=y1,Y-y1+1,0)); dx=np.where(X<x0,x0-X,np.where(X>=x1,X-x1+1,0)); 距=np.hypot(dx,dy)
    if 名=='敲鼓': 距=np.maximum(0,np.hypot(X-35,Y-61.5)-9); s=np.clip(1-距/5,0,1)*.13+.20*(距<2.2)*(X>38)*(Y>62)
    else:
        s=np.clip(1-距/6,0,1)**1.6*.16; 台面=(Y==台)&(X>=x0-1)&(X<x1+3); s[台面]=(.62*np.clip(1-np.abs(X-(x0+x1)/2)/((x1-x0)*.5+5),0,1)+.1)[台面]; 台前=(Y==台+1)&(X>=x0)&(X<x1+2); s[台前]=.22
        深侧=(dy==0)&外&(X>=x1)&(X<x1+3); s[深侧]=(.62-.13*(X-x1))[深侧]*(np.clip(.55+.45*(Y-y0)/(y1-y0),0,1))[深侧]; 左侧=(dy==0)&外&(X<x0)&(X>=x0-2); s[左侧]=.24 if lx>(x0+x1)/2 else .10
        棂=框&外; s[棂]=.18
        檐=(dx<=0)&(Y<y0)&(Y>=y0-3)&外&(深<100); s[檐]=.34                                          # 窗洞顶上那道暗檐的底面
    s=np.round(s/.07)*.07*外; 照=[]
    前=0
    for k亮 in(.35,.65,.85,1):
        o=np.zeros((H,W,4)); v=(s*k亮-前)[...,None]*a[...,:3]*np.array([1.0,.70,.42]); 前=s*k亮; o[...,:3]=v.clip(0,92); o[...,3]=255*(o[...,:3].max(-1)>1.5); o[o[...,3]==0]=0; 照.append(o)
    return k,步,照
def 屋里几成(k,lx,ly):
    ox,oy=在[k]; q=min(屋灯,key=lambda q:np.hypot(q['在'][0]+4-ox-lx,q['在'][1]+6-oy-ly)); d=np.hypot(q['在'][0]+4-ox-lx,q['在'][1]+6-oy-ly); return (round(q['晚'],3),round(float(d),1))
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True); 件=[]
    for i,名 in enumerate(窗):
        k,步,照=画(名); 房={} if 名=='车马店' else {'房':k}; 晚,差=屋里几成(k,*窗[名][3]); 晚=.45 if 差>6 else 晚; print(名,k,'屋里那盏',晚,'差',差)
        for n,(格,光,加) in enumerate(zip(步,照,(0,.012,.026,.042))):
            m=格[0][...,3]>0; y,x=np.nonzero(m); b=(x.min(),y.min(),x.max()+1,y.max()+1); s=np.concatenate([g[b[1]:b[3],b[0]:b[2]] for g in 格],1); Image.fromarray(s.clip(0,255).astype(np.uint8)).save(OUT/f'窗_{名}_{n+1}.png')
            件.append({'图':f'窗_{名}_{n+1}','在':[int(在[k][0]+b[0]),int(在[k][1]+b[1])],'格':6,'毫秒':150+10*(i%4),'层':'墙','加':False,'时':'晚','晚':round(晚+加,3),'起':(i*5+0)%6,**房})
            m=光[...,3]>0; y,x=np.nonzero(m); b=(x.min(),y.min(),x.max()+1,y.max()+1); Image.fromarray(光[b[1]:b[3],b[0]:b[2]].astype(np.uint8)).save(OUT/f'窗照_{名}_{n+1}.png')
            件.append({'图':f'窗照_{名}_{n+1}','在':[int(在[k][0]+b[0]),int(在[k][1]+b[1])],'格':1,'毫秒':150,'层':'墙','加':True,'时':'晚','晚':round(晚+加,3),'起':0,**房})
    (OUT/'件_加.json').write_text('[\n'+',\n'.join(json.dumps(q,ensure_ascii=False) for q in 件)+'\n]\n')
