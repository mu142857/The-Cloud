"""出看图到 凉沟/黑道亮/看/： python3 -B 看黑道_出.py 黑道|剩下|去色|检查"""
import sys; 命 = sys.argv[1:]; sys.argv = ['x']; import 看黑道 as K, 打散 as D, numpy as np; from PIL import Image
看 = K.新夹 / '看'; 看.mkdir(parents=True, exist_ok=True)
洞 = [(5560, -1530), (5700, -1521), (5900, -1500), (6100, -1518), (6260, -1540)]; 四 = [(6740, -1210), (6880, -617), (7400, -895), (7720, -1025)]
def 排(行, 名, 倍=2):
    h, w = 270 * 倍, 480 * 倍; W = Image.new('RGB', (len(行[0]) * (w + 6) - 6, len(行) * (h + 6) - 6), (120, 120, 120))
    for j, r in enumerate(行): [W.paste(im.convert('RGB').resize((w, h), 0), (i * (w + 6), j * (h + 6))) for i, im in enumerate(r)]
    W.save(看 / 名); print(名, W.size)
灰 = lambda im: im.convert('L').resize((120, 67), Image.BOX).resize((480, 268), 0).resize((480, 270), 0)
if '黑道' in 命: 排([[K.拍(*p, 晚=e, 新=n) for e in (0, 1) for n in (0, 1)] for p in 洞], '黑道_改前改后.png')
if '剩下' in 命: 排([[K.拍(*p, 晚=e, 新=n, 净=p[1] in (-617, -1025)) for e in (0, 1) for n in (0, 1)] for p in 四], '剩下四样_改前改后.png')
if '去色' in 命: 排([[灰(K.拍(*p, 晚=e, 新=n)) for e in (0, 1) for n in (0, 1)] for p in 洞 + 四], '去色缩小_改前改后.png', 1)
if '检查' in 命:
    for d in (K.新夹, D.SRC / '剩下的'):
        for f in sorted(d.rglob('*.png')):
            q = str(f.relative_to(d))
            if q.startswith('看'): continue
            前 = K.审过 / q if (K.审过 / q).exists() else D.源(q); a, b = Image.open(前).convert('RGBA'), Image.open(f).convert('RGBA'); A, B = np.array(a), np.array(b); z = (A != B).any(-1) & (B[..., 3] > 0) if A.shape == B.shape else B[..., 3] > 0; 有 = set(map(tuple, A[A[..., 3] > 0][:, :3])); v = B[z][:, :3].astype(int)
            if '倒影' in q and not q.endswith('_0.png'): 坏 = a.size != b.size or a.getbbox() != b.getbbox() or ((B[..., 3] > 0) & (B[..., 3] < 255)).any(); 坏 and print('坏', q); continue
            print(q, a.size == b.size, '外框', a.getbbox() == b.getbbox(), '半透明', int(((B[..., 3] > 0) & (B[..., 3] < 255)).sum()), '新颜色', sum(tuple(t) not in 有 for t in np.unique(v, axis=0)) if len(v) else 0, '偏蓝', int((v[:, 2] > v[:, 0] + 4).sum()) if d == K.新夹 else '-')
