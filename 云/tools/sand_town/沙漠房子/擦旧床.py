"""擦掉七家的旧床（漂姐家连床尾的箱子）、六块旧搁板：画屋里的原脚本里把那几件空画一遍，露出来的是原来的墙和光，不是抹的。
python3 -B -W ignore 擦旧床.py [屋…]     读 成品/<屋>/室内.png，写 待审/擦旧床/<屋>/室内.png。只改原来画着床和搁板（连影子）的格子"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
要=sys.argv[1:]; sys.argv=['x']; import 厚, 土
A=Path(__file__).resolve().parents[3]/'art/sand_town/沙漠房子'; T=getattr(厚,'厚',None)
import 细_下街一 as 一, 细_下街二 as 二, 细_上街 as 上, 细_车马 as 车_, 磨_街 as J
# 屋：(画它的, [床的 x0], [搁板的 x0])，x 是镇坐标
屋=dict(gang=(一.缸,[124],[]),mian=(一.面,[401],[]),yan=(二.瓦,[980],[]),piao=(上.漂,[250],[253]),tuo=(上.驼,[908],[908]),shu=(上.鸟,[1182],[]),che=(车_.车,[-895,-817],[-894]),bank=(上.行,[],[494]),pu=(二.铺,[],[1590]),liang=(上.粮,[],[680]))
类=next(c for c in vars(厚).values() if isinstance(c,type) and '铺' in vars(c) and '架' in vars(c)); 原铺,原架=类.铺,类.架; 跳=dict(铺=[],架=[],空=False,中=0)
def 空画(原,名):
    def f(s,x0,*a,**k):
        if not(跳['空'] and x0 in 跳[名]): return 原(s,x0,*a,**k)
        存={n:v.copy() for n,v in vars(s).items() if isinstance(v,np.ndarray)}; 原(s,x0,*a,**k); 跳['中']+=1       # 照样走一遍，后头的纹理才和原来一格不差
        for n,v in 存.items(): setattr(s,n,v)
    return f
类.铺,类.架=空画(原铺,'铺'),空画(原架,'架')
原框=类.box; 箱=(288,104,298,115)                                          # 漂姐家床太短，床尾接的那只箱子
原形=类.poly; 兜=(1011,303,1012,304),(1008,305)                                  # 瓦匠家床头的皮围兜和它的钉子：给吊杆背后留一块空墙
类.box=lambda s,*b,**k: np.zeros_like(s.M) if 跳['空'] and b in(箱,兜[0]) else 原框(s,*b,**k)
类.poly=lambda s,p,*b,**k: np.zeros_like(s.M) if 跳['空'] and tuple(p[0])==兜[1] else 原形(s,p,*b,**k)
def 画(k,空):
    f,床,板=屋[k]; 跳.update(铺=床,架=板,空=空,中=0); o=f(); o=o[0] if isinstance(o,tuple) else o; a=np.array(o['室内'])
    if k=='mian': a=np.array(J.灶(J.压里('mian',a)))
    if 空: assert 跳['中']>=len(床)+len(板),(k,跳['中'])
    return a
if __name__=='__main__':
    for k in 要 or 屋:
        旧,新=画(k,False),画(k,True); 现=np.array(Image.open(A/f'成品/{k}/室内.png').convert('RGBA')); print(k,旧.shape,现.shape,end=' ')
        if 旧.shape!=现.shape: print('大小不同'); continue
        d=(旧!=新).any(-1); 对=(旧==现).all(-1); y,x=np.nonzero(d); print('旧画和成品差',int((~对).sum()),'要换',int(d.sum()),(int(x.min()),int(y.min()),int(x.max()),int(y.max())),'其中对不上',int((d&~对).sum()))
        b=A/f'待审/蓝灰布/{k}/室内.png'; o=np.array(Image.open(b).convert('RGBA')) if b.exists() else 现.copy(); o[d]=新[d];      # 银行的毯子也换了色，两样叠在一张里
        q=A/'待审/擦旧床'/k; q.mkdir(parents=True,exist_ok=True); Image.fromarray(o).save(q/'室内.png')
