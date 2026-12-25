"""岸边石头换了轮廓，水里的倒影跟着换（泉边的青苔石 → 沟底/倒影5；闸边的石头 → 水道/水道_水面）。不用中间文件，岸上那层拿成品图拼回来。
  python3 -B 换倒影.py 查          只算不写：旧石头换成新石头以后哪几格会变，那几格旧的算得对不对
  python3 -B 换倒影.py 出 [夹子]   照 单独的石头/ 里的新图重出，只写变了的那几格；写了夹子就写到那儿，不动原图"""
import sys; A_ = sys.argv[1:]; sys.argv = ['x']; from 看水道 import *; import 水道 as S2, 沟底 as G_; from pathlib import Path
C = ROOT / 'art/sand_town/凉沟'; 新 = ROOT / 'art/sand_town/单独的石头'; 旧 = ROOT / 'art/sand_town/地面_新/打磨前/单独的石头'; 开 = lambda f: np.array(Image.open(f).convert('RGBA'))
泉 = dict(名='sand_lg_di/泉边的青苔石.png', at=(1223, 2213)); 闸石 = dict(名='sand_lg_an/闸边的石头.png', at=(182, 2217))
def 叠(底, a, x, y):
    h, w = a.shape[:2]; H_, W_ = 底.shape[:2]; x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, W_), min(y + h, H_); s = a[y0 - y:y1 - y, x0 - x:x1 - x]; k = s[..., 3] > 127; 底[y0:y1, x0:x1][k] = s[k]
def 换石(图, 左上, q, 夹):
    """合图里把旧石头抠掉，贴上 夹 里那块。返回新合图。"""
    图 = 图.copy(); o = 开(旧 / q['名']); x, y = q['at'][0] - 左上[0], q['at'][1] - 左上[1]; s = 图[y:y + o.shape[0], x:x + o.shape[1]]; k = o[:s.shape[0], :s.shape[1], 3] > 127; print(q['名'], '合图里跟旧石头不一样的像素', int((s[k][:, :3] != o[:s.shape[0], :s.shape[1]][k][:, :3]).any(-1).sum()), '/', int(k.sum())); s[k] = 0; 叠(图, 开(夹 / q['名']), x, y); return 图
def 算(夹):
    """{图名: (整张, 从第几行起对上那张图)}"""
    o, L, J, R = {}, [], {q['名']: q for q in json.loads((C / '水道/水道_层.json').read_text())['从后往前']}, {}
    for n in ('4b_湿沿', '5_崖身', '6_后排', '7b_叶', '8_脚下', '8b_小东西'):                                  # 泉边：倒影5 = 岸上这几层倒过来
        l = type('l', (), {})(); a = 开(C / f'沟底/{n}.png'); a = 换石(a, (1000, 2080), 泉, 夹) if n == '8b_小东西' else a
        z = np.zeros((1620, 1820, 4), np.uint8); z[220:220 + a.shape[0], 60:60 + a.shape[1]] = a; l.n, l.a, l.x0, l.y0 = n, z, 940, 1860; L.append(l)
    for 高 in (0, 7): o |= {f"沟底/倒影5{'_满' if 高 else ''}_{f}.png": (a, 0) for f, a in enumerate(W_.近影(L, 高)[0])}
    for n in ('5_崖身', '7b_叶', '8_脚下', '8b_小东西', '9_绞盘架'):                                            # 闸边：画在水面里
        l = 层(n, 1, 1, AX, AY, AW, AH); a = 开(C / f'水道/水道_{n}.png'); x, y = J[n]['左上']; a = 换石(a, (x, y), 闸石, 夹) if n == '8b_小东西' else a; 叠(l.a, a, x - AX, y - AY); R[n] = l
    for 高, 名 in ((0, '水道_水面'), (7, '水道_水面_满')): o |= {f'水道/{名}_{f}.png': (a, J['水面']['左上'][1] - W0) for f, a in enumerate(S2.水面二(R, 高))}
    return o
if __name__ == '__main__':
    甲, 乙 = 算(旧), 算(新); OUT = Path(A_[1]) if len(A_) > 1 else None; 计 = {}
    for n, (a, dy) in 甲.items():
        b = 开(C / n); h, w = b.shape[:2]; a = a[dy:dy + h, :w]; c = 乙[n][0][dy:dy + h, :w]; 变 = (a != c).any(-1); 对 = (a == b).all(-1) | (a[..., 3] + b[..., 3] == 0); yy, xx = np.nonzero(变)
        计.setdefault(n.rsplit('_', 1)[0], []).append((int(变.sum()), int((变 & ~对).sum()), int(xx.min()), int(xx.max()), int(yy.max())))
        if A_[0] == '出': b[变] = c[变]; Image.fromarray(b).save(OUT / Path(n).name if OUT else C / n, optimize=True)
    for n, v in 计.items(): print(n, '（换掉几格、其中跟旧图对不上的、左、右、最下）', v)
