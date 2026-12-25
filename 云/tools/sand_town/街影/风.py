"""整颗星球那一阵风，照 cloud_steam/scripts/wind.gd 算，看图用。数读 cloud_steam/data/wind.json。在 cloud_steam 下 import；改了 wind.gd 这里也要改。
阵(秒,x,早) 草(秒,x,早) 布(u,一个来回几秒,big,早) 烟歪(秒,x,早) 沙快(秒,x,早)。x 是镇坐标，早 = 早上几成。接上(swing) 让 tools/swing.py 也用这一阵"""
import json, math; from pathlib import Path
数 = json.loads(Path('data/wind.json').read_text()); 快, 隔, 晚, 长 = (数[k] for k in ('快', '隔', '晚', '长')); 布_ = 数['布']; 沙_ = 数['沙']; 烟_ = 数['烟']; 今 = {'早': 0.}
def 怪(k): h = abs(math.sin(k * 78.233 + 1.3)) * 43758.5; return h - math.floor(h)
def 大小(k, 早): return (.55 + .45 * 怪(k)) * (1 if k % 2 == 0 else 数['小阵']) * (1 + (数['早上'] - 1) * 早)
def 阵(秒, x, 早=None):
    早 = 今['早'] if 早 is None else 早; u = 秒 - x / 快 + 50; k = math.floor(u / 隔); a = (u - k * 隔 - 怪(k) * 晚) / 长
    return math.sin(a * math.pi) ** 2 * 大小(k, 早) if 0 < a < 1 else 0.
def 草(秒, x, 早=None): u = 秒 - x / 快 + 50; return .13 * math.sin(u * 1.6 + x * .043) + .07 * math.sin(u * 2.9 + x * .11) + 阵(秒, x, 早) * (.85 + .2 * math.sin(u * 8 + x * .2))
def 沙快(秒, x, 早=None): return 沙_['平时'] + 沙_['阵'] * 阵(秒, x, 早)
def 烟歪(秒, x, 早=None): return 烟_['歪'] * 阵(秒 - 烟_['晚'], x, 早)
def _一阵(u, k, 期, 早):
    s = u - k * 隔 - 怪(k) * 晚
    if s <= 0: return 0.
    p = math.sin(s * math.pi / 长) ** 2 if s < 长 else 0.; r = min(s / .8, 1)
    return 大小(k, 早) * (布_['推'] * p + 布_['荡'] * r * r * (3 - 2 * r) * math.exp(-max(s - 2, 0) / 布_['停']) * math.sin(math.tau * s / 期))
def 布(u, 期, big=0, 早=None):
    早 = 今['早'] if 早 is None else 早; v = 布_['平时'] * math.sin(math.tau * u / (期 * 1.7))
    if big <= 0: return max(-1.1, min(1.1, v + _一阵(u, math.floor(u / 隔 / 2) * 2, 期, 早)))
    l = math.floor(u / 隔); v += sum(_一阵(u, k, 期, 早) * (1 + big if k % 2 == 0 else 1) for k in (l, l - 1)); m = 1.1 * (1 + big); return max(-m, min(m, v))
def 接上(swing): swing.wave = lambda u, p: 布(u, p); swing.big_wave = lambda u, p, b: 布(u, p, b)
