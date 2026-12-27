"""把 黑道亮/（和审过的 重复的/）换进镜头，不写 云/planets。拍(镇x, 镇y, 晚)"""
import 看打散 as K, 打散 as D, numpy as np, json; from PIL import Image
import shutil, tempfile; from pathlib import Path
新夹 = D.SRC / '黑道亮'; 审过 = D.OUT; 合 = Path(tempfile.gettempdir()) / '凉沟_合'
def 合起来():
    """审过的 重复的/ 上头压 剩下的/，看图用"""
    shutil.rmtree(合, ignore_errors=True)
    for d in (审过, D.SRC / '剩下的'):
        for f in d.rglob('*.png'): q = f.relative_to(d); '看' in q.parts or ((合 / q).parent.mkdir(parents=True, exist_ok=True), shutil.copy(f, 合 / q))
    D.OUT = 合
def 倒影(o, G, R):
    """倒影5 两组：游戏里是八格竖着摞的一张，照旧图对出位置再换"""
    for 组, 尾 in (('open', ''), ('shut', '_满')):
        q = next(q for q in G['water'][组] if '倒影5' in q['pic']); p = q['pic']; w, h = q['size']; S = Image.open(R / p.removeprefix('res://planets/')).convert('RGBA'); F = [Image.open(合 / f'沟底/倒影5{尾}_{k}.png').convert('RGBA') for k in range(8)]; x, y = q['at'][0] - 940, q['at'][1] - (2234 - (7 if 尾 else 0)); assert S.height == h * 8, (S.size, q)
        for k, f in enumerate(F): S.paste(f.crop((x, y, x + w, y + h)), (0, k * h))
        o[p] = S
def 备(夹=新夹):
    合起来(); o = K.新图(); R = K.R; 取 = lambda p: Image.open(next(f for f in (夹 / p, D.OUT / p, D.源(p)) if f.exists())).convert('RGBA'); G = json.loads((R / 'data/maps/sand_lg.json').read_text())['gou']
    k = 'res://planets/art/newlook/areas/sand_lg_an/cliff.png'; g = o[k].copy(); W = Image.new('RGBA', g.size); at = (0, 1500)
    for p, (x, y) in (('黑道/5_洞壁.png', (-20, 1670)), ('洞口/2_洞口石壁.png', (-10, 1670)), ('黑道/8_脚下.png', (-20, 1670))): t = Image.new('RGBA', g.size); t.paste(取(p), (x - at[0], y - at[1])); W = Image.alpha_composite(W, t)
    a, b = np.array(g), np.array(W); a[170:514] = np.where(b[170:514, :, 3:] > 0, b[170:514], a[170:514]); a[:170, :, :3] = np.array(取('黑道/5_洞壁.png'))[0, 0, :3]; o[k] = Image.fromarray(a)
    for n in ('1_崖柱厚边_外', '4_东口厚边', '5_崖柱厚边_里'): im = 取(f'洞口/{n}.png'); o[f'res://planets/art/newlook/lianggou/{n}.png'] = im.crop(im.getbbox())
    im = 取('黑道/10_前景远.png'); o['res://planets/art/newlook/lianggou/黑道_10_前景远.png'] = im.crop(im.getbbox())
    for n in ('洞里的土块', '洞里的烂筐', '洞里的湿石头'): o[f'res://planets/art/newlook/areas/sand_lg_an/props/{n}.png'] = 取(f'黑道/件/{n}.png')
    倒影(o, G, R); K._新 = o
def 拍(x, y, 晚=False, 新=True, **k):
    if K._新 is None: 备()
    if x - 5440 < 940 and y < -1300: k['多'] = ('--掀', '0')                        # 人在洞里的时候：眼睛习惯了黑，东头那层压暗不开
    return K.拍(x, y, 晚=晚, 新=新, **k)
