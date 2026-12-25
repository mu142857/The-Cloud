"""凉沟下水道洞顶上嵌的几块大石头（水道_5_崖身，沟 x 280～880、y 1990～2110）。沟土.py 画的是光溜溜的大圆疙瘩，沟48 那块像个光头。
换成有棱面、有裂、半截埋在土里的（埋石.py 的崩石）。旧石头底下的土层拿 沟土.py 不画石头再出一遍补上。在 沟土、沟口崖、顶接缝 之后跑，从 地面_新/打磨前/顶石/ 的原样重画。"""
from 埋物 import *; import shutil, 埋石; from 地底 import lab_; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/凉沟/水道/水道_5_崖身.png'; O = CL / '云/art/sand_town/地面_新/打磨前/顶石/水道/水道_5_崖身.png'
def main():
    if not O.exists(): O.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(F, O)
    只 = (r"沟底\(\); 水道\(\); 尽头\(\)", '水道()'); A = np.array(Image.open(O).convert('RGBA')); 有, 无 = (埋石.重出('沟土', 换, F.name)[F.name] for 换 in ((只,), (只, (r"for x, yb, w, h_, sd in \(\(436, 2084.*?\)\):", "for x, yb, w, h_, sd in ():"))))
    e = (有 != 无).any(-1); 留 = e & (A != 有).any(-1); e &= ~留; h, w = 160, 1000; B = Board(0, 1984, w, h); 原 = A[:h, :w].copy(); B.a[...] = 原; B.a[e[:h, :w]] = 无[:h, :w][e[:h, :w]]; ok = B.a[..., 3] > 0; X, Y = B.X, B.Y; lab = lab_(B); m = ok & (Y < 2128) & (lab[..., 1] > .006)
    for t in ((424, 2052, 84, 38, 9041, -.12), (474, 2070, 36, 20, 9051, .22), (836, 2070, 56, 30, 9061, .10), (868, 2084, 19, 11, 9071, -.3), (305, 2098, 40, 18, 9081, -.2), (282, 2104, 11, 7, 9091, .3)):
        z = m & (np.abs(X - t[0]) < t[2] * .35) & (np.abs(Y - t[1]) < t[3] * .35); l, a, b = (float(np.median(lab[..., i][z])) for i in range(3)); 埋石.崩石(B, m, *t, l=max(l, .235) + .030, 埋=.26, 色=(a, b + .004), 裂=t[2] > 20)
    assert (B.a[..., 3] == 原[..., 3]).all(); A[:h, :w] = B.a; Image.fromarray(A).save(F); print('顶石', int(e.sum()), '后来改过没动', int(留.sum()))
if __name__ == '__main__': main()
