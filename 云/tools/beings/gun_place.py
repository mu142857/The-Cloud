"""滚叔推着大缸放进集市主街看（不开 Godot）：python3 -B gun_place.py；咚伯喝面在鼓楼顶：python3 -B gun_place.py 面"""
import sys; WH = (sys.argv[1:] or ['缸'])[0]; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as T, crowd_place, yu, liu, gun
from tou_place import *
if WH in ('缸', '拖'):
    KIT = 游 / 'art/newlook/cart'; J_ = J(KIT / '大缸.json'); W, H = J_['格']; fx, fy = J_['脚']; pic = I.open(KIT / '大缸.png').convert('RGBA'); wh = I.open(KIT / '轮.png').convert('RGBA'); C = tou.cells('gun'); A = tou.NAME['gun'][2]
    gy = lambda x: round(360-(x-6400)/6); cam = [6250, 180]; BG = {}
    for part in ('noon', 'evening'): _, clean, _ = shot(cam, part, crowd_new); BG[part] = I.fromarray(np.array(clean)).convert('RGBA')
    goose = np.array(I.open(游 / 'art/patrol/sand_goose/sand_goose.png').convert('RGBA')); gj = J(游 / 'art/patrol/sand_goose/sand_goose.json')
    def goo(i, f): c = gj['cols']; w, h = gj['frame']; q = goose[i//c*h:i//c*h+h, i % c*w:i % c*w+w]; return I.fromarray(q[:, ::-1] if f < 0 else q), (w-1-gj['anchor'][0] if f < 0 else gj['anchor'][0], gj['anchor'][1])
    def scene(x, i, way=-1, lean=0., part='noon', octo=None, bird=None, g=6440):
        im = BG[part].copy(); pt = lambda q, X, Y: I.fromarray(crowd_place.plain(np.array(q), X+cam[0], Y+cam[1], part)); fX, fY = x-cam[0]-fx, gy(x)-cam[1]-fy; col = round(lean*(J_['歪几列']-1)); put = lambda q, X, Y: im.alpha_composite(pt(q, X, Y), (X, Y))
        put(pic.crop((col*W, 0, col*W+W, H)), fX, fY); [put(wh.crop(((-(x//5) % 8)*14, 0, (-(x//5) % 8)*14+14, 14)), x-cam[0]+a, gy(x)-cam[1]+b) for a, b in J_['轮']['在']]
        mx = x-way*24; c = C[i][1]; c = c[:, ::-1] if way < 0 else c; put(I.fromarray(c), mx-cam[0]-(43 if way < 0 else 36), gy(mx)-cam[1]-63)
        if bird is not None: q, (ax, ay) = goo(gj['anims'][bird[0]]['frames'][bird[1] % len(gj['anims'][bird[0]]['frames'])], bird[2]); put(q, g-cam[0]-ax, gy(g)-cam[1]-ay)
        if octo:
            q = hero(); Kc = SUN['种类']['主角']; z = to_lab(q[..., :3]/255.); q[..., :3] = np.round(to_rgb((tone(z, Kc['晒'])+tone(z, Kc['影']))/2)*255); put(I.fromarray(q), octo-92-cam[0], gy(octo)-100-cam[1])
        put(pic.crop((col*W, H, col*W+W, H+H)), fX, fY); return im.convert('RGB')
    if WH == '拖':
        q = A['pull']['frames'][::-1]; F = [scene(6420, i, octo=6400) for i in A['idle']['frames'][:6]]+[scene(6420+5*k, q[k % 8], octo=6396+5*k) for k in range(32)]+[scene(6575, i, octo=6551) for i in A['idle']['frames'][:8]]; b = (110, 40, 440, 210); film([z.crop(b) for z in F], D / '动图_滚叔_往回拖.gif', sc=3)
        board([(f'拖 {k+1}', scene(6460, 29+k, octo=6440).crop((150, 40, 330, 210))) for k in range(8)], D / '滚叔_往回拖_4倍.png', cols=4); w = I.new('RGB', (960, 540)); [(w.paste(z, (480*k, 0)), w.paste(z.convert('L').convert('RGB'), (480*k, 270))) for k, z in enumerate((scene(6460, 6, octo=6440), scene(6460, 31, octo=6440)))]; w.save(D / '滚叔_往回拖_原大和去色.png'); sys.exit()
    P = [('站着喘', scene(6480, 0, octo=6470)), ('推', scene(6500, 6, octo=6488)), ('咳：颈圈撑开', scene(6480, 15, octo=6470)), ('第二声', scene(6480, 18, octo=6470)), ('探出去赶鹅', scene(6480, 24, lean=1, octo=6452, bird=('honk', 1, 1))), ('抖布', scene(6480, 27, lean=1, octo=6452, bird=('honk', 2, 1))), ('往回推', scene(6440, 9, way=1, octo=6440)), ('傍晚', scene(6480, 15, part='evening', octo=6470))]
    b = (110, 40, 350, 210); board([(t, q.crop(b)) for t, q in P], D / '滚叔_4倍.png', cols=4); w = I.new('RGB', (480*4, 540)); [(w.paste(q, (480*k, 0)), w.paste(q.convert('L').convert('RGB'), (480*k, 270))) for k, q in enumerate((P[0][1], P[2][1], P[4][1], P[7][1]))]; w.save(D / '滚叔_原大和去色.png')
    F = []; p = A['push']['frames']
    for k in range(20): F.append(scene(6580-5*k, p[k % 8], octo=6574-5*k, bird=('idle', k//2, 1)))
    for i in A['idle']['frames'][:8]: F.append(scene(6480, i, octo=6476, bird=('idle', 3, 1)))
    for i in A['cough']['frames']: F.append(scene(6480, i, octo=6476, bird=('idle', 3, 1)))
    for k, i in enumerate(A['shoo']['frames']): l = min(k/2.5, 1) if k < 27 else max(0, 1-(k-26)/3); F.append(scene(6480, i, lean=l, octo=round(6476-22*min(k/5, 1)), bird=('honk', k, 1)))
    for k in range(20): F.append(scene(6480-5*(k-8)*(k > 8), p[k % 8] if k > 8 else 0, octo=6454-5*(k-8)*(k > 8), bird=('walk', k, -1), g=max(6440-4*k, 6400)))
    film([q.crop((60, 40, 370, 210)) for q in F], D / '动图_滚叔.gif', sc=3); print('滚叔', len(F))
elif WH == '面':
    tou.NAME.update(liu.DO); C = tou.cells('dong'); A = tou.NAME['dong'][2]; W0 = J(游 / 'data/world.json')['planets']['sand']; BL = {b['id']: b['at'] for b in J(游 / 'data/maps/sand.json')['blocks']}; r_ = next(x for x in W0['residents'] if x['who'] == 'sand_drummer' and 'morning' in x['when']); T.WHERE = r_['area']
    X0, Y0 = BL[r_['area']][0]+r_['at'], BL[r_['area']][1]+round(r_['y']); cam = [X0-230, Y0-168]; draw, X, Y = stage(cam, 'sand_drummer', (X0-52, Y0), 'morning'); f = r_['facing']
    d = lambda i: draw([(np.zeros((68, 80, 4), np.uint8), f, 0)], [(lambda z: (z[0], int(z[1]), int(z[2])))(shine(C[i][0], X, Y-1, f < 0, cam, r_['area'], 0., None))]); bx = X-cam[0]; by = Y-cam[1]; box = (bx-110, by-84, bx+70, by+20)
    P = [(t, d(i)) for t, i in (('拎着槌等', 0), ('伸手接', 15), ('低头闻', 16), ('灌', 18), ('底朝天', 19), ('耳朵弹直', 21), ('咂嘴（温的）', 23), ('干粮掰两半', 25), ('揣一半', 27), ('嚼', 28))]
    board([(t, q.crop(box)) for t, q in P], D / '咚伯喝面_4倍.png', cols=5); w = I.new('RGB', (480*4, 540)); [(w.paste(P[k][1], (480*j, 0)), w.paste(P[k][1].convert('L').convert('RGB'), (480*j, 270))) for j, k in enumerate((1, 3, 5, 9))]; w.save(D / '咚伯喝面_原大和去色.png'); S_ = {}
    F = [S_.setdefault(i, d(i).crop(box)) if i not in S_ else S_[i] for a in ('noodle_hot', 'noodle_warm', 'ration') for i in [0]*6+A[a]['frames']]; film(F, D / '动图_咚伯喝面.gif', sc=4); print('咚伯', len(F))
