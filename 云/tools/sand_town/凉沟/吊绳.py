"""水闸转轮上头那根吊绳（原来一格宽，断成点，也没接到轮子上）。只出 9_绞盘架 一张，和水里跟着变的那几格；别的图不碰。
  python3 -W ignore -B 吊绳.py        存到 art/sand_town/凉沟/吊绳/水道/，不动原稿"""
import 换倒影 as R; from 换倒影 import *
OUT = C / '吊绳'
if __name__ == '__main__':
    J = {q['名']: q for q in json.loads((C / '水道/水道_层.json').read_text())['从后往前']}; 名 = '水道/水道_9_绞盘架.png'; 旧图 = 开(C / 名); x, y = J['9_绞盘架']['左上']; h, w = 旧图.shape[:2]
    u = 层('9_绞盘架', 1, 1, AX, AY, AW, AH); S2.架(u); 新图 = u.a[y - AY:y - AY + h, x - AX:x - AX + w].copy(); 变 = (旧图 != 新图).any(-1) & ((旧图[..., 3] > 0) | (新图[..., 3] > 0)); yy, xx = np.nonzero(变)
    print('绞盘架 变了', int(变.sum()), '格，沟坐标 x', xx.min() + x, xx.max() + x, 'y', yy.min() + y, yy.max() + y, '半透明', int(((新图[..., 3] > 0) & (新图[..., 3] < 255)).sum())); assert xx.min() + x >= 126 and xx.max() + x <= 133
    (OUT / '水道').mkdir(parents=True, exist_ok=True); Image.fromarray(新图).save(OUT / 名)
    def 水(架图):
        L = {}
        for n in ('5_崖身', '7b_叶', '8_脚下', '8b_小东西', '9_绞盘架'):
            l = 层(n, 1, 1, AX, AY, AW, AH); 叠(l.a, 架图 if n == '9_绞盘架' else 开(C / f'水道/水道_{n}.png'), J[n]['左上'][0] - AX, J[n]['左上'][1] - AY); L[n] = l
        return {f'水道/{m}_{f}.png': a[J['水面']['左上'][1] - W0:] for 高, m in ((0, '水道_水面'), (7, '水道_水面_满')) for f, a in enumerate(S2.水面二(L, 高))}
    甲, 乙 = 水(旧图), 水(新图)
    for n in 甲:
        b = 开(C / n); h, w = b.shape[:2]; p, q = 甲[n][:h, :w], 乙[n][:h, :w]; 变 = (p != q).any(-1); 错 = 变 & (p != b).any(-1); print(n, '变', int(变.sum()), '旧的算不准', int(错.sum()))
        if 变.any(): b[变] = q[变]; Image.fromarray(b).save(OUT / n)
