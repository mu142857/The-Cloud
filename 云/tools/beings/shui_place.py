"""睡沉、量布放进西街看（不开 Godot）：python3 -B shui_place.py 鼾|尺 输出文件夹"""
import sys; K_, OUT = sys.argv[1:3]; sys.argv = ['x', '无']; sys.dont_write_bytecode = True
import tou_place as TP, shui; from tou_place import *
n = {'鼾': 'han', '尺': 'chi'}[K_]; who = shui.W[n]; j, _, C, A_, b = shui.new(n)
r = next(x for x in J(游 / 'data/world.json')['planets']['sand']['residents'] if x['who'] == who)
if n == 'han':
    jr = tou.jar()[0]; cam = [6670+int(r['at'])-250, 110]; draw, X, Y = stage(cam, who, (6670+int(r['at'])+84, 312)); bx, by = X-cam[0], Y-cam[1]; box = (bx-60, by-72, bx+100, by+18)
    def tie(q):
        q = q.convert('RGBA'); q.alpha_composite(I.fromarray(jr), (bx+21-10, by-17)); a, z = np.array([13, -17.]), np.array([21, -17.])
        for i in range(13): k = i/12; u = a+(z-a)*k+[0, 3*np.sin(k*np.pi)]; q.putpixel((bx+round(u[0]), by+round(u[1])), (226, 200, 160, 255))
        return q.convert('RGB')
    d = lambda i: draw([(C[i], 1, 0)]); L = [d(0), d(2), d(b), d(b+3), tie(d(1)), tie(d(b)), tie(d(b+3)), tie(d(b+4))]
    F = [d(i).crop(box) for i, f, a in seq(j, [('idle', 2.4, 1), ('sleep_in', .6, 1), ('sleep', 5.6, 1), ('sleep_out', .6, 1), ('idle', 1.2, 1)])]
    o = I.new('RGB', (640*4, 360*2+270+140)); [o.paste(q.crop(box).resize((640, 360), 0), (i % 4*640, i//4*360)) for i, q in enumerate(L)]; [o.paste(q, (i*480, 720)) for i, q in enumerate((L[0], L[1], L[3], L[6]))]; [o.paste(q.crop(box).convert('L').convert('RGB'), (i*170, 1000)) for i, q in enumerate(L)]
    o.save(OUT+'/街上_睡沉.png'); film(F, OUT+'/动图_睡沉.gif')
if n == 'chi':
    cam = [6670+int(r['at'])-240, 110]; draw, X, Y = stage(cam, who, (6670+int(r['at'])+84, 312)); bx, by = X-cam[0], Y-cam[1]; box = (bx-80, by-72, bx+80, by+18); d = lambda i, f=-1: draw([(C[i], f, 0)])
    L = [d(1, 1), d(b), d(b+2), d(b+4), d(b+5), d(b+6), d(b+7), d(b+9)]
    F = [d(i, f).crop(box) for i, f, a in seq(j, [('idle', 2.4, 1), ('measure_in', .4, -1), ('measure', 3.2, -1), ('measure_out', .7, -1), ('idle', 2, 1), ('measure_short', 1.6, -1), ('idle', 1, 1)])]
    o = I.new('RGB', (640*4, 360*2+270+140)); [o.paste(q.crop(box).resize((640, 360), 0), (i % 4*640, i//4*360)) for i, q in enumerate(L)]; [o.paste(q, (i*480, 720)) for i, q in enumerate((L[0], L[2], L[4], L[7]))]; [o.paste(q.crop(box).convert('L').convert('RGB'), (i*170, 1000)) for i, q in enumerate(L)]
    o.save(OUT+'/街上_量布.png'); film(F, OUT+'/动图_量布.gif')
