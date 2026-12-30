"""拼缝_石沿右端.py  暗渠 7 号水闸右边那块浅色石头（世界 x 5461 到 5487）的右端，开闸、关闸两个样子一起收。
python3 -B 拼缝_石沿右端.py    从 docs/连接处/旧图/8_砂岩星拼缝/石沿右端/ 的存样读，改完写回原稿和游戏的图。跑几遍都一样。
石头（两个样子共用一张，开闸不会跳）：右端收角，x 5488 一条和右边几块一样的暗缝，右边两块往右一块一块暗下去。
关闸的高水：原来压在石头身上，直着切（漏水那条从 5477 起，水面_满 从 5480 起）。现在从石头外头 5488 起，贴着石头暗一点；石头脚下的低水接到 5487，再往下顺着水纹让回去。
闸前那一小条因此从 40 宽改成 48 宽，sand_lg.json 里的 size 跟着改。
两条细缝.py、渠闸.py 交、水道_8_脚下 重画以后，删掉存样里对应的图，再跑这个。"""
import json, re, shutil
from pathlib import Path
import numpy as np
from PIL import Image
根 = Path(__file__).resolve().parents[4]; 旧 = 根 / 'docs/连接处/旧图/8_砂岩星拼缝/石沿右端'
原 = 'art/sand_town/凉沟/'; 游 = 'planets/art/newlook/'; 闸稿 = 'art/sand_town/逆光/暗渠/水闸/'
def 存样(p):
    q = 旧 / p
    if not q.exists(): q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(根 / p, q)
    return np.array(Image.open(q).convert('RGBA'))
def 写(p, a):
    now = np.array(Image.open(根 / p).convert('RGBA'))
    if now.shape != a.shape or not np.array_equal(now, a): Image.fromarray(a).save(根 / p)
    o = 存样(p); w = min(o.shape[1], a.shape[1]); print(p, int((o[:, :w] != a[:, :w]).any(-1).sum()), '格', '' if o.shape == a.shape else f'{o.shape[1]} 宽改成 {a.shape[1]}')

def 石头(a, x0, y0):
    a = a.copy(); o = a[..., :3].astype(float); g = lambda x, y: (y - y0, x - x0)
    def 点(x, y, c): a[g(x, y)][:3] = np.clip(np.round(c), 0, 255)
    脸 = {y: o[g(5486, y)].copy() for y in range(-1204, -1198)}; 脸[-1205] = np.array([64, 49, 37.])      # 浅石头每一行右端的颜色
    for y in range(-1207, -1198):                                              # 右端转过去：两格，越靠边越暗，上下角各让一格
        点(5486, y, o[g(5486, y)] * (.92 if y < -1204 else .88)); 点(5487, y, o[g(5487, y)] * (.80 if y < -1204 else .70))
    点(5485, -1200, o[g(5485, -1200)] * .9); 点(5486, -1199, o[g(5486, -1199)] * .72)
    缝 = {y: o[g(5502, y)] for y in range(-1205, -1198)}                       # 右边那条现成的缝，照着它的颜色
    for y in range(-1205, -1198): 点(5488, y, 缝[y])
    点(5488, -1207, [48, 33, 20]); 点(5488, -1206, [64, 48, 35]); 点(5487, -1199, 缝[-1199])
    for y in range(-1205, -1198):                                              # 右边两块：往浅石头那边靠几成，一块比一块少；块里斜着分两面
        斜 = (y + 1205) // 2
        for x in range(5489, 5525):
            if x == 5502: continue
            k = (.62 if x < 5497 - 斜 else .46) if x < 5502 else (.24 if x < 5514 - 斜 * 2 else .10)
            if x in (5501, 5524): k *= .6                                      # 挨着缝的那格收一点
            点(x, y, o[g(x, y)] + np.maximum(脸[y] - o[g(x, y)], 0) * k)
    return a

低 = [48] * 7 + [47, 47, 46, 44, 44, 42, 41]                                   # 低水在石头脚下往右铺到第几格，一行一行让回去（从图里第 5 行、石头脚的水线起）。前 7 行铺满，水面落的时候露不出底
def 满水(a, k):
    a = a.copy(); a[:12, :48] = 0                                              # 石头身上（世界 y -1205 到 -1199）不画高水
    for y in range(6, 12):
        for x, v in ((48, .55), (49, .78)): a[y, x, :3] = np.round(a[y, x, :3] * v)
    n = (2, 3, 4, 4, 3, 2, 2, 2)[k]; a[5, 48:48 + n, :3] = [38, 61, 39]         # 水面碰到石头，亮一小截，跟着水一伸一缩
    return a
def 闸前(a, 水):
    b = np.zeros((a.shape[0], 48, 4), np.uint8); b[:, :40] = a
    for i, r in enumerate(低): b[5 + i, 40:r] = 水[5 + i, 40:r]
    return b
def 漏(a):
    a = a.copy(); a[50:61, 5477 - 5260:5488 - 5260] = 0; return a              # 只去掉压在石头上的那一截高水

if __name__ == '__main__':
    写(游 + 'areas/sand_lg_an/main.png', 石头(存样(游 + 'areas/sand_lg_an/main.png'), 5440, -1431))
    写(原 + '水道/水道_8_脚下.png', 石头(存样(原 + '水道/水道_8_脚下.png'), 5440, 1984 - 3445))
    水 = 存样(游 + 'lianggou/水道_水面.png')
    满 = [满水(存样(f'{原}细缝/水道/水道_水面_满_{k}.png'), k) for k in range(8)]; 前 = [闸前(存样(f'{原}细缝/水道/水道_闸前_{k}.png'), 水[55 * k:55 * k + 55]) for k in range(8)]
    漏_ = [漏(存样(f'{闸稿}漏水_{k}.png')) for k in range(8)]
    for 名, 组, 稿 in (('lianggou/水道_水面_满', 满, 原 + '细缝/水道/水道_水面_满_{}.png'), ('lianggou/水道_闸前', 前, 原 + '细缝/水道/水道_闸前_{}.png'), ('anqu/漏水', 漏_, 闸稿 + '漏水_{}.png')):
        存样(f'{游}{名}.png'); [写(稿.format(k), a) for k, a in enumerate(组)]; 写(f'{游}{名}.png', np.vstack(组))
    p = 根 / 'planets/data/maps/sand_lg.json'; s = p.read_text(); i = s.index('水道_闸前.png'); t = s[:i] + re.sub(r'("size":\s*\[\s*)40(\s*,)', r'\g<1>48\2', s[i:i + 200], count=1) + s[i + 200:]
    if t != s: p.write_text(t)
    assert next(q for q in json.loads(t)['gou']['anim'] if q['n'] == '水道_闸前')['size'] == [48, 55]
