"""傍晚整屏：灯常亮 / 灯最暗 各一张并排，下面一张是把两张的差放大 6 倍，看有没有直边。用 cloud_steam/tools/lianggou_look.py 的画法（只读），灯换成 会动/灯 里的。
python3 -B 灯看.py 临时夹 哪几屏(0-4)"""
import sys,json; from pathlib import Path; import numpy as np; from PIL import Image
C=Path(__file__).resolve().parents[4]/'cloud_steam'; O=C.parent/'云/art/sand_town/会动/灯'; T=Path(sys.argv[1])/'lianggou_dusk'; T.mkdir(parents=True,exist_ok=True); sys.path.insert(0,str(C/'tools'))
屏=[('葱家和姐妹家',2060,960,2300,1160),('姥姥家',1200,1610,1420,1770),('茶棚',1610,1060,1720,1250),('码头',2230,2080,2400,2280),('别人家的窗',2280,1130,2420,1330)]
import importlib.util; 灯=json.loads((O/'灯.json').read_text())
def 出(x,y,fx,fy,暗):
    src=(C/'tools/lianggou_look.py').read_text(); src=src.replace('night = (arg("--晚") or [0])[0]','night = 1.0\nfor _q in DUSK["lamps"]:\n    if _q["n"] in 换: _q.update(换[_q["n"]])',1); src=src.replace('| {"亮": np.ones(3)}','| {"亮": np.ones(3)} | {_k: np.array(_v) for _d in DUSK.values() if isinstance(_d, dict) for _k, _v in _d.items() if isinstance(_v, list) and len(_v) == 3 and all(isinstance(_c0, (int, float)) for _c0 in _v)}',1); 换={}
    for q in 灯:
        im=Image.open(O/f"{q['n']}.png"); h=q['size'][1]; 亮=[np.asarray(im.crop((0,k*h,q['size'][0],k*h+h)))[...,3].astype(int).sum() for k in range(q['cells'])]; k=int(np.argmin(亮)) if 暗 else 0; p=T/f"{q['n']}_{int(暗)}.png"; im.crop((0,k*h,q['size'][0],k*h+h)).save(p); 换[q['n']]=dict(pic=str(p),at=q['at'],size=q['size'],cells=1,ms=0)|(dict(z=['main',7]) if q['n']=='灯_茶灶' else {})
    sys.argv=['x',str(T/'a.png'),str(x),str(y),'--脚',str(fx),str(fy),'--晚','1']; g={'__name__':'look','__file__':str(C/'tools/lianggou_look.py'),'换':换}; exec(compile(src,'look','exec'),g); return g['shot']()
if __name__=='__main__':
    for i in map(int,sys.argv[2]):
        名,*p=屏[i]; a,b=出(*p,False),出(*p,True); d=np.abs(np.asarray(a).astype(int)-np.asarray(b)); print(名,'洋红',int((np.asarray(a)==(255,0,255)).all(-1).sum()),'最大差',d.max())
        W=Image.new('RGB',(968,544)); W.paste(a,(0,0)); W.paste(b,(484,0)); W.paste(Image.fromarray(np.clip(d*6,0,255).astype(np.uint8)),(0,274)); W=W.resize((1936,1088),0); W.save(O/f'整屏_{名}.png')
