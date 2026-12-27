"""凉沟三件老前景重画表面，左旧右新：nice -n 15 python3 -W ignore -B 看老前景.py 出.png 早上|中午|傍晚 [x,y …]（镇坐标）。要在 云/planets 里跑。只读 云/planets，不开 Godot"""
import sys; 二轮 = sys.argv[-1] == '二'; 命老 = [v for v in sys.argv[1:] if v != '二']; sys.argv = ['x']; import 看前景 as Q; from PIL import Image, ImageDraw; import numpy as np
换老 = {'沟底_10_前景远_坎三': '10_前景远_坎三', '沟底_12_前景近_坎一': '12_前景近_坎一', '沟底_12_前景近_沟底': '12_前景近_沟底'}; 根 = Q.D.SRC.parent / '前景/老前景近看/凉沟/沟底'; 裁 = Q.R / 'art/newlook/lianggou'
def 摆老(G):
    for q in G['front']:
        if 二轮:                                          # 第 2 轮的两组树：命令最后加「二」
            if q['n'] in ('沟口_10_前景远', '半腰_10_前景远'): q['pic'] = 'res://planets/../art/sand_town/前景/老前景近看/第2轮/凉沟/' + q['n'][:2] + '/10_前景远.png'
            continue
        if q['n'] in 换老: a = Image.open(根 / (换老[q['n']] + '.png')); a = a.crop(a.getbbox()) if '沟底.png' not in 换老[q['n']] + '.png' else a; assert list(a.size) == q['size'], (q['n'], a.size, q['size']); (根.parent / '裁').mkdir(exist_ok=True); a.save(根.parent / '裁' / (q['n'] + '.png')); q['pic'] = 'res://planets/../art/sand_town/前景/老前景近看/凉沟/裁/' + q['n'] + '.png'
Q.摆 = 摆老
_落 = Q.S.K.M.snap; 梯子 = {(7581, -1006), (6716, -742)}      # 爬梯子的半路上：照原数，不画她
Q.S.K.M.snap = lambda P, x, y: round(y) if (x, y) in 梯子 else _落(P, x, y); _悬 = lambda p: p in 梯子
if __name__ == '__main__':
    点 = [tuple(int(v) for v in p.split(',')) for p in 命老[2:]]; W = Image.new('RGB', (970, 288 * len(点)), (24, 22, 20)); d = ImageDraw.Draw(W)
    for i, p in enumerate(点):
        I = [Q.拍(*p, 晚=命老[1] == '傍晚', 新=v, 净=_悬(p), **({'多': ('--时段', 'morning')} if 命老[1] == '早上' else {})).convert('RGB') for v in (False, True)]; print(p, '变了', int((np.array(I[0]) != np.array(I[1])).any(-1).sum())); [W.paste(m, (j * 490, i * 288 + 18)) for j, m in enumerate(I)]; d.text((4, i * 288 + 1), f'{p} {命老[1]} 旧 | 新', font=Q.字(13), fill='white')
    W.save(命老[0])
