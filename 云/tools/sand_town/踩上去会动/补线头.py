"""线头.py 查出来、画死在图上的线头，补到能拴的地方。补过的再跑不会再补。跑：python3 -B 补线头.py，然后 cloud_steam/tools/装图.sh"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
A = Path(__file__).resolve().parents[3] / 'art/sand_town'

def 坡顶的陶铃():
    """窑坡顶那串陶铃：右头离树杈差四格。绳接上去，在树杈上绕两道，留一截绳尾"""
    p = A / '标杆_镇里/_层/坡顶_墙.png'; assert json.loads(p.with_suffix('.json').read_text()) == [1640, -80]; a = np.array(Image.open(p).convert('RGBA'))
    if a[17, 160, 3]: return print('陶铃：补过了')
    绳 = a[21, 158].copy(); assert 绳[3]; 暗, 亮 = 绳.copy(), 绳.copy(); 暗[:3] = (绳[:3] * .62).astype(np.uint8); 亮[:3] = np.minimum(255, 绳[:3] * 1.18).astype(np.uint8)
    def 点(c, *q):
        for x, y in q: a[y, x] = c
    点(绳, (160, 19), (160, 18), (160, 17), (161, 16), (161, 15)); 点(亮, (161, 14), (161, 13), (161, 12), (163, 13), (163, 12), (163, 11)); 点(暗, (162, 13), (162, 12), (162, 14), (164, 12))
    点(绳, (163, 14), (164, 15), (164, 16), (165, 17))                              # 绳尾
    Image.fromarray(a).save(p, optimize=True); print('陶铃：补好')

def 柱上台子的斜撑():
    """集市底下桥柱（镇 7825,790）右边那根斜撑：原来朝外斜，下头悬在半空。改成朝柱子斜，撑脚顶在柱身上。原图和 拆集市.py 出的那张一起改"""
    for p in (A / '逆光/集市/sand_ji_x3/lower.png', A / '踩上去会动/集市/抠好的/sand_ji_x3_lower.png'):
        a = np.array(Image.open(p).convert('RGBA')); X, Y = 7695, 420; q = np.s_[797 - Y:826 - Y, 7836 - X:7858 - X]
        if not a[818 - Y, 7848 - X:7856 - X, 3].any(): print(p.parent.name, '斜撑：补过了'); continue
        c = a[q][a[q][..., 3] > 0]; 暗, 亮 = c[c[:, :3].sum(1).argmin()].copy(), c[c[:, :3].astype(int).sum(1).argmax()].copy(); a[q] = 0; 中 = 暗.copy(); 中[:3] = ((暗[:3].astype(int) + 亮[:3]) // 2).astype(np.uint8)
        for i in range(27):
            x = round(7850 - i * 1.0); y = 797 + i
            for d in range(5):
                if x + d >= 7823: a[y - Y, x + d - X] = 亮 if d == 4 and i % 9 != 5 else 中 if d == 3 else 暗
        for x in range(7821, 7828): a[823 - Y, x - X] = 中; a[824 - Y, x - X] = 暗      # 撑脚下垫的一块短木，嵌在柱子里
        Image.fromarray(a).save(p, optimize=True); print(p.parent.name, '斜撑：改好')

if __name__ == '__main__': 坡顶的陶铃(); 柱上台子的斜撑()
