"""路人脸上留一处全身最亮的地方（12-25，全员一排第 2 轮）。轮廓、格数、动作一个像素都不动，只把脸那一小块提亮；身上不加。
  python3 -B lian.py 量                每位脸上最亮处和身上最亮处差多少
  python3 -B lian.py 看 图.png [谁…]    1 倍、去色、4 倍，旧的在上
  python3 -B lian.py 出                写到 art/characters/_新设计/正式/重画/"""
import sys, json, os, numpy as np; from PIL import Image; from scipy import ndimage as ndi
G = '../../../cloud_steam/art/patrol/'; D = '../../art/characters/_新设计/正式/重画/'; PUP = (0x1f, 0x14, 0x16)
WHO = ['02', '03', '04', '06', '09', '13', '14', '15', '16', '17', '18']
def lum(a): return a[..., :3].astype(float) @ [.299, .587, .114]
def load(w, d=G):
    a = np.array(Image.open(f'{d}{w}/{w}.png').convert('RGBA')); j = json.load(open(f'{d}{w}/{w}.json')); c = j['cols']; return j, [a[i//c*68:i//c*68+68, i % c*80:i % c*80+80].copy() for i in range(j['count'])]
def eyes(a, c=PUP):
    """瞳仁那几块：(x, y)，一格里可能有两只"""
    m = (a[..., 3] > 0) & (np.abs(a[..., :3].astype(int)-c).sum(2) < 6); L, n = ndi.label(m, np.ones((3, 3))); return [(x, y, int((L == i+1).sum())) for i, (y, x) in enumerate(ndi.center_of_mass(m, L, range(1, n+1)))] if n else []
SOFT = {'04': .18, '15': .19, '17': .19, '05': .2, '12': .2}; OFF = {'04': (0, 8.4)}                       # 慢伯的眼睛长在柄上，脸在柄底下
def face(n, a):
    """脸在哪：最靠上的那对瞳仁（不算鼻头、怀里的小鸟、头顶的田鼠）。回来 (中心 x, y, 半宽)"""
    E = [e for e in eyes(a) if e[2] >= 2 and e[1] > 21]
    E = E or [e for e in eyes(a, (0x3e, 0x26, 0x24)) if e[2] >= 2 and e[1] > 21 and n in ('05', '12')]      # 新画的几位闭眼用另一种深色
    if not E: return None
    m = min(E, key=lambda e: e[1]); E = [e for e in E if abs(e[0]-m[0]) < 11 and e[1]-m[1] < 1.8]; xs = [e[0] for e in E]; dx, dy = OFF.get(n, (0, 0)); return (min(xs)+max(xs))/2+dx, float(np.mean([e[1] for e in E]))+dy, (max(xs)-min(xs))/2
def light(n, a, f=None):
    """脸上提亮：眼睛一圈连着脑门、腮，里头一档、外头半档，亮的往暖里走；暗线、瞳仁、眼白不碰，轮廓不动"""
    f = f or face(n, a)
    if f is None: return a
    X, Y, w = f; b = a.copy(); y, x = np.mgrid[0:68, 0:80]; l = lum(a); ok = (a[..., 3] > 0) & (l > 74) & (l < 172); d = np.hypot((x-X)/(w+3.6), (y-Y+.6)/4.2)
    for m, k in ((ok & (d < 1.5) & (d >= 1), .13), (ok & (d < 1), SOFT.get(n, .30))): c = b[m][:, :3].astype(float); b[m, :3] = np.clip(c*(1+k)+np.array([5, 2, -2])*(k > .15), 0, 226).astype(np.uint8)
    return b
COVER = {'14': (21,), '16': (22,)}         # 眼睛被壳斗盖住、缩进去的那格：脸还在外头，照站着那格的位置提亮
def FIX(n, L): return [light(n, a, face(n, L[0]) if i in COVER.get(n, ()) else None) for i, a in enumerate(L)]
def body_face(n, a):
    f = face(n, a); y, x = np.mgrid[0:68, 0:80]; m = a[..., 3] > 0; l = lum(a); eye = (np.abs(a[..., :3].astype(int)-(0xc8, 0xab, 0x88)).sum(2) < 60); d = np.hypot((x-f[0])/(f[2]+3.6), (y-f[1]+.6)/4.2) < 1; return np.percentile(l[m & d & ~eye], 85), np.percentile(l[m & ~d], 97)
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == '量':
        for n in WHO: a = load('sand_crowd_'+n)[1][0]; print(n, '脸 %.0f 身上 %.0f' % body_face(n, a), ' 改后 脸 %.0f 身上 %.0f' % body_face(n, light(n, a)))
    if A[0] == '看':
        N = A[2:] or WHO; o = Image.new('RGB', (80*len(N)*3, 68*2+136*2+68*3*2), '#b98f73')
        for k, n in enumerate(N):
            L = load('sand_crowd_'+n)[1]
            for h, a in enumerate((L[0], light(n, L[0]))): q = Image.fromarray(a); o.paste(q, (k*80, h*68), q); q = q.resize((240, 204), 0); o.paste(q, (k*240, 408+h*204), q)
        g = o.crop((0, 0, 80*len(N), 136)).convert('L').convert('RGB').resize((160*len(N), 272), 0); o.paste(g, (80*len(N), 0)); o.save(A[1])
    if A[0] == '出':
        for n in A[1:] or WHO:
            w = 'sand_crowd_'+n; j, L = load(w); c = j['cols']; os.makedirs(D+w, exist_ok=True); o = Image.new('RGBA', (c*80, 68*-(-len(L)//c))); [o.paste(Image.fromarray(a), (i % c*80, i//c*68)) for i, a in enumerate(FIX(n, L))]; assert o.size == Image.open(f'{G}{w}/{w}.png').size; o.save(f'{D}{w}/{w}.png'); json.dump(j, open(f'{D}{w}/{w}.json', 'w'), ensure_ascii=False, indent=1); print('写了', w, '没找着眼睛的格', [i for i, a in enumerate(L) if face(n, a) is None])
