"""稻草人的布跟着风动、鸟停在帽子上又飞走，出一张动图。鸟怎么飞的数都在 飞() 里，写脚本照抄。
python3 -B 看飞.py 底图.png 镜头x 镜头y 出.gif   底图是没有稻草人的那一屏"""
import sys, json, math; from pathlib import Path; sys.dont_write_bytecode = True
根 = Path(__file__).resolve().parents[4]; sys.path[:0] = [str(根 / 'cloud_steam/tools')]; 夹 = 根 / '云/art/sand_town/主次再看/稻草人'
import numpy as np; from PIL import Image; import swing
件 = json.load(open(夹 / '件.json'))[0]; 零 = Image.open(夹 / '晒场_稻草人_动.png'); 鸟 = Image.open(夹 / '帽子上的鸟.png').convert('RGBA'); 帽 = (1951, -79)      # 鸟脚踩的地方：帽顶偏右（镇坐标）
def 飞(t):
    """t = 她走到 70 格以内以后几秒。返回 (第几格, 往右几格, 往下几格)。先扭头 .3 秒，蹲 .2 秒，蹬出去：一开始往上快、往右慢，越飞越平越快"""
    if t < 0: return (0 if t % 3.4 < 2.6 else 1), 0, 0
    if t < .3: return 2, 0, 0
    if t < .5: return 3, 0, 0
    u = t - .5; return 4 + int(u * 10) % 4, 34 * u + 46 * u * u, -92 * u + 24 * u * u - 6 * min(u * 6, 1)
if __name__ == '__main__':
    底 = Image.open(sys.argv[1]).convert('RGB'); cx, cy = int(sys.argv[2]), int(sys.argv[3]); 帧 = []; x, y = 件['at'][0] - cx, 件['at'][1] - cy
    头 = 件['hang']['bits'][-1]; assert 头['at'][0] > 0
    for i in range(52):
        t = i * .1 - 2.4; f, dx, dy = 飞(t); o = 底.copy(); H = json.loads(json.dumps(件['hang'])); 沉 = 1 if .3 <= t < .5 else -1 if .5 <= t < .6 else 0      # 蹲的时候帽子和罐子压低一格，蹬出去弹一下
        for b in H['bits'][-1:]: b['at'][1] += 沉
        a = swing.pose(零, 件['size'], H, clock=20 + i * .1, x=件['at'][0]); o.paste(a, (x, y), a); q = 鸟.crop((24 * f, 0, 24 * f + 24, 20)); 脚 = (12, 18) if f < 4 else (12, 14)
        o.paste(q, (round(帽[0] - cx + dx) - 脚[0], round(帽[1] - cy + dy) - 脚[1] + (沉 if f < 4 else 0)), q); 帧.append(o)
    帧[0].save(sys.argv[4], save_all=True, append_images=帧[1:], duration=100, loop=0); W = Image.new('RGB', (5 * 300, 2 * 390))
    for k, i in enumerate((2, 12, 25, 27, 28, 29, 31, 33, 36, 40)): W.paste(帧[i].crop((380, 20, 480, 150)).resize((300, 390), 0), (k % 5 * 300, k // 5 * 390))
    W.save(sys.argv[4].replace('.gif', '_十格.png'))
