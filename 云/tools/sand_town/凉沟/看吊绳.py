"""转轮上头那根吊绳，改前改后换进镜头。存到 凉沟/吊绳/看/： python3 -W ignore -B 看吊绳.py"""
import sys; A_ = sys.argv[1:]; sys.argv = ['x']; import json, 看黑道 as K, 打散 as D; from PIL import Image
夹 = D.SRC / '吊绳'; R = K.K.R; 看 = 夹 / '看'; 看.mkdir(exist_ok=True); 点 = (5416, -1208)
def 换():
    o = dict(K.K._新 or {}); o['res://planets/art/newlook/lianggou/绞盘架.png'] = Image.open(夹 / '水道/水道_9_绞盘架.png').convert('RGBA')
    for 尾 in ('', '_满'):                                                                   # 游戏里八格摞成一张：只搬变了的格子
        p = f'res://planets/art/newlook/lianggou/水道_水面{尾}.png'; S = Image.open(R / p.removeprefix('res://planets/')).convert('RGBA'); 老, 新 = ([Image.open(d / f'水道/水道_水面{尾}_{k}.png').convert('RGBA') for k in range(8)] for d in (D.SRC, 夹)); w, h = 老[0].size
        横 = S.width == w * 8; assert 横 or S.size == (w, h * 8), (S.size, w, h); 坏 = 0
        for k in range(8): at = (k * w, 0) if 横 else (0, k * h); 坏 += S.crop((*at, at[0] + w, at[1] + h)).tobytes() != 老[k].tobytes(); S.paste(新[k], at)
        o[p] = S; print(p, '游戏里跟原稿不一样的格', 坏)
    K.K._新 = o
if __name__ == '__main__':
    旧 = [K.拍(*点, 晚=e, 净=True) for e in (0, 1)]; 换(); 新 = [K.拍(*点, 晚=e, 净=True) for e in (0, 1)]
    框 = (225, 0, 480, 270); W = Image.new('RGB', (255 * 8 + 18, 540 + 6 + 75 * 6), (120, 120, 120))
    for i, im in enumerate((旧[0], 新[0], 旧[1], 新[1])): W.paste(im.convert('RGB').crop(框).resize((510, 540), 0), (i * 516, 0)); W.paste(im.convert('RGB').crop((315, 30, 400, 105)).resize((510, 450), 0), (i * 516, 546))
    新[0].convert('RGB').crop((325, 135, 385, 260)).resize((900, 1875), 0).save(A_[0]) if A_ else None; W.save(看 / '吊绳_改前改后.png'); print(W.size)
