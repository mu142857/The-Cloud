"""只出早上那一套街影，白天、傍晚的图不动：python3 -B 出早上.py。影子比晌午长一半，朝向一样。影.json 里白天那套不再管早上"""
from 出 import *
import 出
A=[q for q in json.loads((O/'影.json').read_text()) if q['layer']!='街影_早上']
for q in A: q['when']=[p for p in q['when'] if p!='morning']
for f in O.glob('影_早上_*.png'): f.unlink()
T,P,*_=算((7420,130),'morning'); 出.X0,出.Y0=T.X0,T.Y0; A+=条(P,'早上',['morning']); (O/'影.json').write_text(json.dumps(A,ensure_ascii=False,indent=1)); print(len(A),'条')
