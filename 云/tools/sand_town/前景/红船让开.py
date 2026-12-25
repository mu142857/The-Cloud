"""西街布摊前头那条红船（补船_动）往西挪，让开量布的尺叔。人站在偷布的地方（7290）、镜头照 law.gd 开口时那样滑到两人中间，拼早中晚，上旧下新。只读 cloud_steam。
  python3 -W ignore -B 红船让开.py 图.png [往西几格] [时段 …]"""
import sys; from pathlib import Path; 令 = sys.argv[1:]; sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.argv = ['x']; import 看镇上 as K; from PIL import Image, ImageDraw
西 = int(令[1]) if len(令) > 1 else 22; 时 = 令[2:] or ['morning', 'noon', 'evening']
def 摆(J):
    for q in J['wide']:
        if q.get('pic', '').endswith('/补船_动.png'): q['at'] = [q['at'][0] - 西, q['at'][1]]
K.摆 = 摆
sys.path.insert(0, str(K.L.R / 'tools')); import crowd_spots as C
_J, 尾 = C.J, [1934]
def J(p):      # 西半条街那段不站路人的空地往东加长到 尾[0]，船头后面那位就站到船头东边去
    d = _J(p)
    if str(p).endswith('sand_ji.json'):
        import copy; d = copy.deepcopy(d)
        for f in d['flow']:
            if f['id'] == '西半条街': f['clear'] = [[a, 尾[0]] if [a, b] == [1800, 1934] else [a, b] for a, b in f['clear']]
            if f['id'] == '西半条街' and 尾[0] > 1934: f['empty'] = {'noon': [1962]}      # 中午那位矮，站过去给尺叔挡掉半张脸，不要了
    return d
C.J = J
_开 = Image.open
def 开(p, *a, **k):      # 尺叔换成背过身量布那一格（睡沉量布 第 40 格），装上以后就是这个样子
    im = _开(p, *a, **k)
    if not str(p).endswith('/sand_clothseller/sand_clothseller.png'): return im
    量 = _开(K.H.parents[2] / 'art/characters/_新设计/正式/睡沉量布/sand_clothseller/sand_clothseller.png').convert('RGBA').crop((0, 8 * 68, 80, 9 * 68)); o = Image.new('RGBA', im.size)
    for y in range(0, im.height, 68):
        for x in range(0, im.width, 80): o.paste(量, (x, y))
    return o
Image.open = 开
if __name__ == '__main__':
    W = Image.new('RGB', (len(时) * 726, 822), (20, 16, 14)); d = ImageDraw.Draw(W); 字 = K.字(13); 名 = dict(morning='早', noon='中午', afternoon='下午', evening='傍晚')
    for i, t in enumerate(时):
        for j in (0, 1): 尾[0] = (1934, 1960)[j]; r = K.屏((7290, 296), t, bool(j), (7027, 91)); W.paste(r['全'].resize((720, 405), Image.NEAREST), (i * 726, j * 411)); d.text((i * 726 + 6, j * 411 + 4), 名[t] + (f'　新，往西挪 {西} 格' if j else '　旧'), fill=(60, 26, 20), font=字); print(t, j, K.量(r)[1])
    W.save(令[0])
