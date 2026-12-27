"""nice -n 15 python3 -W ignore -B 老前景_镜头.py 出.png 中午|傍晚 件 …   → 左旧右新，放回游戏镜头里（镇上、集市、暗渠都行；凉沟的走 凉沟/看走一遍.py）。不开 Godot，只读 云/planets"""
import sys; 二轮 = sys.argv[-1] == '二'; 命镜 = [v for v in sys.argv[1:] if v != '二']; sys.argv = ['x']
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import json, 看镇上 as K; from PIL import Image, ImageDraw
路表 = dict(封口缸='封口缸.png', 地窖缸_翻='地窖缸_翻.png', 前景_旧鼓='前景_旧鼓.png', 倒罐='倒罐.png', 泥燕窝='新件/泥燕窝.png', 吊筐_动='会晃/吊筐_动.png', 前景_花盆='前景_花盆.png')
路二 = dict(篷布_动='篷布_动.png', 船壳圈='船壳圈.png', 晾绳_动='会晃/晾绳_动.png', 染线_动='新件/会动/染线_动.png', 撑木_动='会晃/撑木_动.png', 翻倒的车_动='翻倒的车_动.png', 花栏='花栏.png', 仙人掌='仙人掌.png', 封口缸='封口缸.png')      # 第 2 轮：命令最后加「二」
def 摆新(J):
    for q in J['wide']:
        for k in ('pic', 'with'):
            n = Path(q.get(k, '')).stem
            if 二轮 and n in 路二 and '/晚/' not in q[k]: q[k] = 'res://planets/../art/sand_town/前景/老前景近看/第2轮/' + 路二[n]
            elif n in 路表 and '/晚/' not in q[k]: q[k] = 'res://planets/../art/sand_town/前景/老前景近看/' + 路表[n]
K.摆 = 摆新; W全 = json.loads((Path(__file__).resolve().parents[4] / '云/planets/data/maps/sand_jing.json').read_text())['wide']
脚表 = dict(封口缸=(881, 399), 地窖缸_翻=(3360, 639), 前景_旧鼓=(8020, 269), 吊筐_动=(44, 325), 泥燕窝=(7350, 638), 前景_花盆=(6400, 360), 倒罐=(4233, -1537), 篷布_动=(4372, 336), 船壳圈=(-1640, 404), 晾绳_动=(-460, 396), 染线_动=(8436, 648), 撑木_动=(3052, -1328), 翻倒的车_动=(5328, 408), 花栏=(296, 180), 仙人掌=(2608, -1548))      # 站得住、又看得见这件的地方
if __name__ == '__main__':
    时 = dict(中午='noon', 傍晚='evening', 早上='morning')[命镜[1]]; I = []
    for n in 命镜[2:]:
        q = next(z for z in W全 if Path(z['pic']).stem == n and '/晚/' not in z['pic'] and z.get('look') != 'old'); 脚 = 脚表[n]
        a, b = (K.屏(脚, 时, 新=v) for v in (False, True)); I.append((n, a['全'], b['全'])); print(n, a['脚'], a['镜'], '有' if any(n in m for m, _ in b['件']) else '没画到', '变了', int((K.np.array(a['全']) != K.np.array(b['全'])).any(-1).sum()))
    W = Image.new('RGB', (970, 288 * len(I)), (24, 22, 20)); d = ImageDraw.Draw(W)
    for i, (n, a, b) in enumerate(I): W.paste(a, (0, i * 288 + 18)); W.paste(b, (490, i * 288 + 18)); d.text((4, i * 288 + 1), f'{n} {命镜[1]}  旧', font=K.字(13), fill='white'); d.text((494, i * 288 + 1), '新', font=K.字(13), fill='white')
    W.save(命镜[0])
