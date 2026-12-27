"""远处的活气：淡烟、船上的帆角、拆开的远集市旗和烟，和一张轮值表。先跑 谷中.py、前景/远镇.py，再跑它。
python3 -B 活气.py 出 → art/sand_town/远景层次/{户烟,村烟,帆角,远集市_旗,远集市_烟}.png、活气.json
轮值：每件一个 when = [第几秒起, 走多长, 多久一圈]（秒）。它自己的钟只在这一段里走，别的时候停着（停在哪一格就是哪一格）；停住也接着上回的走，不会跳回去。
  puff = 几秒：开头这么久慢慢显出来，末尾这么久慢慢散掉，停着的时候看不见。烟和扬起来的沙用它，烟不许定在半空。
同一段路上看得见的排在同一张表里，两样之间至少隔一秒，不会一齐起步。一直在动的（鸟、风筝、几缕淡烟）不排，一屏最多一样。"""
import sys, json, numpy as np; from PIL import Image; from pathlib import Path; from collections import Counter
H = Path(__file__).resolve().parent; 云 = H.parents[2]; D = 云 / 'art/sand_town/远景层次'; sys.path[:0] = [str(H.parent / '前景')]; import 远镇 as 镇
def 淡烟(名, 层, x, y, 长, 宽, 种, 地, k, ms):
    """x y = 烟从哪冒出来（层坐标，和 things 的 at 一样）；地 = 那儿后头什么颜色，k = 往那个颜色靠几成"""
    o, (左, 上), w, h = 镇.冒(x, y, 长, 宽, 种); m = o[..., 3] > 0; o[m, :3] = np.round(o[m, :3] * (1 - k) + np.array(地) * k); Image.fromarray(o).save(D / f'{名}.png', optimize=True)
    return dict(layer=层, pic=f'res://planets/art/jing/远新/{名}.png', w=w, h=h, cells=16, ms=ms, start=0, flip=False, at=[左, 上])
def 帆角():
    """大船长桁低的那头，帆没捆住的一只角，垂着，来一阵风晃两下"""
    摆 = (0, 0, 1, 2, 3, 2, 1, 0, 0, -1, -1, 0, 1, 2, 1, 0); o = np.zeros((9, 12 * len(摆), 4), np.uint8)
    for i, v in enumerate(摆):
        for j in range(7):
            u = j / 6; x = 4 + round(v * u ** 1.6); o[j, i * 12 + x] = (*镇.影, 255); j < 6 and o[j].__setitem__(i * 12 + x + 1, (*镇.体, 255)); j < 3 and o[j].__setitem__(i * 12 + x + 2, (*镇.体, 255))
    Image.fromarray(o).save(D / '帆角.png', optimize=True); return dict(layer='远镇', pic='res://planets/art/jing/远新/帆角.png', w=12, h=9, cells=len(摆), ms=200, start=0, flip=False, at=[2335 + 551, 66 + 41])
def 拆集市():
    """旗和烟原来是一张。烟只有两个颜色，挑出来；烟盖住的那几格绳子照别的格补上"""
    a = np.array(Image.open(云 / 'art/sand_town/背景/逆光/远集市_旗和烟.png').convert('RGBA')); n = 12; w = a.shape[1] // n; f = np.stack([a[:, i * w:i * w + w] for i in range(n)]); 烟 = (f[..., 3] > 0) & ((f[..., :3] == (222, 189, 165)).all(-1) | (f[..., :3] == (205, 164, 139)).all(-1)); 旗, 气 = f.copy(), f.copy(); 气[~烟] = 0; 旗[烟] = 0
    for i, y, x in zip(*np.nonzero(烟)):
        别 = [tuple(int(v) for v in f[j, y, x]) for j in range(n) if not 烟[j, y, x]]
        if 别: c, k = Counter(别).most_common(1)[0]; 旗[i, y, x] = c if k * 2 > len(别) else 0
    for 名, g in (('远集市_旗', 旗), ('远集市_烟', 气)): Image.fromarray(np.concatenate(list(g), 1)).save(D / f'{名}.png', optimize=True)
    return [dict(layer='沙尘', pic=f'res://planets/art/jing/远新/{名}.png', w=w, h=a.shape[0], cells=n, ms=130, start=0, flip=False, fades=True, at=[1282, 119]) for 名 in ('远集市_旗', '远集市_烟')]
def 长(秒, 格, ms, 整=1): u = 格 * ms / 1000 * 整; return round(max(1, round(秒 / u)) * u, 3)      # 走满几个来回，停的时候脚收得拢
def 轮值():
    """{图名: [when 和 puff]}。同名的有几件（沙、赶路的牛车），按先后各一条。同一段路上的用同一个圈长，对得上"""
    镇西 = 96; 路 = 104; 谷 = 60; 车 = 长(14.4, 4, 240)      # 两辆车一前一后，前头的先走，后头的再跟上；扬的沙和自己那辆车同走同停
    r = {'牛车_沙': [dict(when=[0, 车, 镇西], puff=1.2), dict(when=[17, 车, 镇西], puff=1.2)], '牛车一': [dict(when=[0, 车, 镇西])], '牛车三': [dict(when=[17, 车, 镇西])], '窑烟': [dict(when=[34, 28, 镇西], puff=4)], '窑烟_小': [dict(when=[65, 28, 镇西], puff=4)],
         '赶路_牛车': [dict(when=[0, 长(8, 4, 280), 路]), dict(when=[62, 长(8, 4, 300), 路])], '石头_旗': [dict(when=[10, 长(4, 12, 110), 路])], '赶路_袍子': [dict(when=[16, 长(7, 4, 240), 路])], '赶路_牵驴': [dict(when=[25, 长(8, 4, 300), 路])], '远集市_旗': [dict(when=[35, 长(4.6, 12, 130), 路])],
         '赶路_挑担': [dict(when=[42, 长(7, 4, 260), 路])], '赶路_背筐': [dict(when=[52, 长(7.6, 4, 320), 路])], '远集市_烟': [dict(when=[73, 28, 路], puff=4)]}
    for n, t in dict(西一=0, 东一=5, 西三=10, 西二=24, 东三=29, 西四=41, 东二=46, 西五=51).items(): r[f'羊_{n}'] = [dict(when=[t, 2.24, 谷])]
    r['吊杆井'] = [dict(when=[14, 6.72, 谷])]; r['帆角'] = [dict(when=[34, 3.2, 谷])]
    for n, t, d in (('户烟', 3, 38), ('村烟', 43, 38), ('远镇_烟2', 82.5, 37)): r[n] = [dict(when=[t, d, 谷 * 2], puff=4)]      # 三户人家的烟轮着冒，一户歇了下一户才起
    return r
def 沟外():
    """凉沟码头往外看，远坡那张图上直接画着八只鸟，钉在天上不动。抹掉，换五只慢慢兜圈的（竖着排的长图，lianggou.gd 的画法）"""
    from scipy.ndimage import label
    a = np.array(Image.open(云 / 'art/sand_town/凉沟/沟底/外_远坡.png').convert('RGBA')); 鸟 = (a[..., 3] > 0) & (a[..., :3] == (84, 45, 44)).all(-1); L, n = label(鸟, np.ones((3, 3))); assert n in (0, 8), n
    from scipy.ndimage import distance_transform_edt as 近
    背 = (a[..., 3] > 0) & ~鸟; _, 在 = 近(~背, return_indices=True); 边 = np.zeros_like(鸟)
    for k in range(1, n + 1):
        y, x = np.nonzero(L == k); 框 = np.s_[y.min() - 1:y.max() + 2, x.min() - 1:x.max() + 2]; 里 = 背[框].sum() * 2 > (~鸟[框]).sum(); m = L == k; a[m] = a[在[0][m], 在[1][m]] if 里 else 0      # 后头是石柱就补石柱的颜色，后头是天就挖空
    Image.fromarray(a).save(D / '沟外_远坡.png', optimize=True)
    样 = np.array(Image.open(云.parent / '云/planets/art/jing/远新/远鸟.png').convert('RGBA')); N, w, h = 96, 78, 34; o = np.zeros((h * N, w, 4), np.uint8); 群 = ((0, 24, 8, 0), (.09, 27, 10, 2), (.17, 22, 7, 4), (.52, 30, 9, 1), (.63, 26, 11, 3))
    for i in range(N):
        for 起, rx, ry, 拍 in 群:
            k = 2 * np.pi * (起 + i / N); x = int(w / 2 + rx * np.cos(k)) - 3; y = int(h / 2 + ry * np.sin(k)) - 2; f = (i // 1 + 拍) % 24; f = f % 6 if f < 12 else 2      # 扇几下，滑一段
            g = 样[:, f * 7:f * 7 + 7]; g = g[:, ::-1] if np.sin(k) > 0 else g; m = g[..., 3] > 0; o[i * h + y:i * h + y + 4, x:x + 7][m] = (84, 45, 44, 255)
    Image.fromarray(o).save(D / '沟外_鸟.png', optimize=True); return dict(n='外_鸟', size=[w, h], cells=N, ms=230, at=[-20 + 806 - w // 2, 247 + 108 - h // 2], speed=[.42, .12], heat=0)
if __name__ == '__main__':
    加 = [淡烟('户烟', '谷中', 1802 + 1181, 54 + 183, 24, 2.2, 5, (214, 168, 140), .45, 220), 淡烟('村烟', '谷东', 1802 + 1520, 54 + 102, 26, 2, 7, (240, 206, 172), .35, 220), 帆角(), *拆集市()]
    (D / '活气.json').write_text(json.dumps(dict(加=加, 去=['远集市_旗和烟', '远镇_烟1', '远镇_烟3'], 轮值=轮值(), 沟外_鸟=沟外()), ensure_ascii=False, indent=1))
