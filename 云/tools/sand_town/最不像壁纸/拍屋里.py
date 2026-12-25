"""每间屋她站在门里，拍一整屏（480×270），光借 沙漠房子/门里门外.py，是真的那个时辰。不开 Godot。
python3 -W ignore -B 拍屋里.py 出夹 中午|傍晚 [块/屋 …]     存 屋NN_午.png / 屋NN.png，另写 屋单.json。不写屋名 = 全部；写 数字-数字 = 第几间到第几间"""
import sys, json; from pathlib import Path; A = sys.argv[1:]; 出 = Path(A[0]).resolve(); 出.mkdir(parents=True, exist_ok=True); 晚 = A[1] == '傍晚'; H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent / '沙漠房子')]; sys.argv = ['x', str(出)] + (['--傍晚'] if 晚 else []); import 门里门外 as F; L, D = F.L, F.D
K = list(L.BOOK['houses']); 单 = [dict(号=f'屋{i + 1:02d}', 屋=k, 名=L.house(k, 0)['name']) for i, k in enumerate(K)]; (出 / '屋单.json').write_text(json.dumps(单, ensure_ascii=False))
段 = [a.split('-') for a in A[2:] if '-' in a and '/' not in a]; 要 = [q for i, q in enumerate(单) if (any(int(a) <= i < int(b) for a, b in 段) if 段 else not A[2:] or q['屋'] in A[2:])]
for q in 要:
    h = L.house(q['屋'], 0); F.备(h); go = L.Go(h, wait=1.6, out=.2); s = L.at(go, 1.58); im, cam = D.格(h, s); im.convert('RGB').save(出 / f"{q['号']}{'' if 晚 else '_午'}.png"); print(q['号'], q['名'], q['屋'], im.size, cam, flush=True)
