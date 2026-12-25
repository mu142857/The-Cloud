"""葡萄桥上头那根粗绳从近前景里拆出来，自己一层、横速 1，跟地面一起走（滑子和绳上的疙瘩就不会在绳上滑了）。绑在绳上的葫芦那一丛跟着绳走。
近、远两档的八根藤原来挂在绳上或者半空齐头断着，都往上接到 y 556：镜头在桥上时上沿不低于这儿，在老吊桥上时下沿到不了这儿，头永远看不见。
python3 -B 绳单走.py       → art/sand_town/前景/重画/绳单走/{12_前景近,10_前景远,12_粗绳}.png、绳单走.json（粗绳每一列上沿在第几行，给 data/slider.json）
读的是 绳单走/原图/ 里那两张（重画凉沟.py 出的）。重跑了 重画凉沟.py 出，就把新的两张拷进 原图/ 再跑这个，出来的三张拷回 重画/凉沟/沟口/。过了以后怎么装写在 绳单走.json 的 _装。"""
import json, sys; import numpy as np; from pathlib import Path; from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '凉沟')); from 前景 import *
云 = Path(__file__).resolve().parents[3]; 源 = 云 / 'art/sand_town/前景/重画/绳单走/原图'; 出处 = 云 / 'art/sand_town/前景/重画/绳单走'
X0, 顶, 高_ = -60, 556, 1040; 旧绳 = ((-60, 690), (2590, 696), 26); 新绳 = ((930, 690), (2780, 696), 26); 葫芦 = (2262, 2500); 挪 = 268      # 葫芦在图里 2262～2500，镜头最东（2280）时在屏幕 214～452；挪完在世界 2530～2768
def 量(a, x, y):      # 藤在这一行的正中和粗细
    q = a[y, x - 22 - X0:x + 22 - X0].astype(int); r = np.nonzero((q[:, 3] > 0) & (q[:, 0] >= q[:, 1]))[0]      # 藤身是褐的，绿叶不算
    段 = np.split(r, np.nonzero(np.diff(r) > 2)[0] + 1); r = min(段, key=lambda s: abs(s.mean() - 22)); return (r[0] + r[-1]) / 2 + x - 22, min(len(r), 7 if x in (812,) else 5)
def 接(a, v, 藤们, sd):
    L = 层('接', v, 1, X0, 0, a.shape[1], 高_)
    for i, (x, y) in enumerate(藤们):
        (c, w), (c2, _) = 量(a, x, y), 量(a, x, y + 14); k = float(np.clip((c - c2) / 14, -.3, .3)); n = y - 顶; r = np.random.default_rng(sd + i); ph = r.uniform(0, 6)
        根(L, [(c + k * 26 * (1 - np.exp(-t / 26)) + 5 * np.sin(t / 38 + ph) * min(1, t / 60), y + 3 - t, 1 + .25 * t / n) for t in np.linspace(0, n + 3, 9)], w / 2, sd + i * 5, 褐[v], 1)
    o = a.copy(); m = a[..., 3] == 0; o[m] = L.a[m]; return o
近 = np.array(Image.open(源 / '12_前景近.png').convert('RGBA')); 远_ = np.array(Image.open(源 / '10_前景远.png').convert('RGBA')); H, W = 近.shape[:2]
L = 层('绳', 1.6, 1, X0, 0, W, H); 前绳(L, *旧绳, 4, 106, 1, (.33,), ()); 是绳 = (L.a[..., 3] > 0)
g = slice(葫芦[0] - X0, 葫芦[1] - X0); 丛 = 近[:, g].copy(); 丛[是绳[:, g]] = 0
xs, ys = zip(*弧(*旧绳, 60)); 旧高 = lambda x: float(np.interp(x, xs, ys)); 近[是绳] = 0; 近[:, g] = 0
藤 = ((606, 0), (812, 0), (1604, 0), (1652, 0)); 头 = []
for x, _ in 藤: y = int(旧高(x)) + 5; 近[:y, x - 26 - X0:x + 26 - X0] = 0; 头.append((x, y))
近 = 接(近, 1.6, 头, 301)
for x in (828, 856): 远_[:716, x - 16 - X0:x + 16 - X0][远_[:716, x - 16 - X0:x + 16 - X0, 1].astype(int) <= 远_[:716, x - 16 - X0:x + 16 - X0, 0]] = 0      # 褐色的那两个圈去掉，绿叶留着
头 = []
for x in (828, 856, 1436, 1474):
    c = np.nonzero((远_[..., 3] > 0) & (远_[..., 0] >= 远_[..., 1]))      # 藤身是褐的
    k = np.abs(c[1] + X0 - x) < 14; y = int(c[0][k].min()) + 3; 远_[:y, x - 14 - X0:x + 14 - X0][远_[:y, x - 14 - X0:x + 14 - X0, 1].astype(int) <= 远_[:y, x - 14 - X0:x + 14 - X0, 0]] = 0; 头.append((x, y))
远_ = 接(远_, 1.25, 头, 331)
宽 = 新绳[1][0] - 新绳[0][0]; R = 层('粗绳', 1.6, 1, 新绳[0][0], 0, 宽, H); 前绳(R, *新绳, 4, 106, 1, (), ()); 绳a = R.a.copy()
nx, ny = zip(*弧(*新绳, 60)); d = round(float(np.interp(sum(葫芦) / 2 + 挪, nx, ny)) - 旧高(sum(葫芦) / 2)); x = 葫芦[0] + 挪 - 新绳[0][0]; w = min(丛.shape[1], 宽 - x); 丛 = np.roll(丛, d, 0)[:, :w]; q = R.a[:, x:x + w]; m = 丛[..., 3] > 0; q[m] = 丛[m]
顶行 = [int(np.nonzero(绳a[:, i, 3])[0][0]) if 绳a[:, i, 3].any() else 0 for i in range(宽)]; b = np.nonzero(R.a[..., 3].any(1))[0][0]; 线 = []
for i, y in enumerate(顶行):
    if not 线 or 线[-1][1] != y - b: 线.append([i, int(y - b)])
if __name__ == '__main__':
    出处.mkdir(exist_ok=True); [Image.fromarray(a).save(出处 / f'{n}.png', optimize=True) for n, a in (('12_前景近', 近), ('10_前景远', 远_), ('12_粗绳', R.a))]
    (出处 / '绳单走.json').write_text(json.dumps(dict(_装='三张拷进 重画/凉沟/沟口/；凉沟/沟口/层.json 在 12_前景近 前面加一条 层；lianggou_make.py 收前景那行的名单加 12_粗绳；data/slider.json 的 vine.rope 换成 rope；lianggou.gd _dress 和 lianggou_look.py 的 FRONT 要把粗绳也算前景（横速 1 现在不算）', 层={'图': '沟口/12_粗绳.png', '横速': 1, '竖速': 1, '左上': [新绳[0][0], 0], '宽高': [宽, H]}, rope=dict(pic='沟口_12_粗绳', line=线)), ensure_ascii=False)); print(头, d, w, len(线), max(顶行), R.a[..., 3].any(1).nonzero()[0][[0, -1]])
