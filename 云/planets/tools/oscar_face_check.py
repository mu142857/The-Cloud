"""金融街石面的检查：同一格石头，在哪张画布上算都得是同一档。不一样就是拼缝。
用法：python oscar_face_check.py。先按整座城算一遍，再按每张画布自己的位置和大小算一遍，逐格比；再把一面墙随便切成几块分开画，和一次画完的比"""
import numpy as np
from oscar_look import plane as PL, parts as PA
from oscar_mall import layout as L
SIZE = {"skyway": (2430, 572), "vault_hall": (1360, 480), "service": (1826, 670), "street": (2980, 234), "offices": (600, 1300), "gallery": (1000, 552), "gold_street": (1360, 440), "viaduct": (540, 420), "plaza": (1740, 402), "roofs": (600, 510), "passage": (1560, 228), "arcade": (1860, 236), "under": (1394, 274), "under_w": (1500, 96), "under_e": (1798, 260), "dock": (480, 246), "gap": (182, 236), "old_street": (730, 572), "stairs_east": (1500, 830), "head_w": (120, 552), "head_e": (120, 346), "hall": (1500, 270)}
bad = 0
for kind in PL.FACE:
    PL.HERE[:] = 0, 0; c = PA.room(L.W, L.H); full = PL.field(c, kind).copy(); PL._C.clear()
    for n, (w, h) in SIZE.items():
        PL.here(n); x, y = PL.HERE; c = PA.room(w, h); f = PL.field(c, kind); h, w = min(h, L.H - y), min(w, L.W - x); d = int((np.abs(f[:h, :w] - full[y:y + h, x:x + w]) > 1e-9).sum()); bad += d; print(f"{kind} {n:12s} {w}×{h}  不一样的格子 {d}") if d else None
    PL._C.clear()
a = []
for cut in ((), (37, 90, 141), (12, 64, 65, 170)):
    PL.here("gap"); c = PA.room(182, 236); e = [0, *cut, 182]; [PL.masonry(c, c.box(p, 0, q, 236), 3 + i * .3, ("big", "old", "tread")[i % 3], i * 31) for i, (p, q) in enumerate(zip(e, e[1:]))]; a.append(c.l.copy())
d = sum(int((q != a[0]).sum()) for q in a[1:]); print(f"{len(SIZE)} 张画布 × {len(PL.FACE)} 种石面，不一样的格子 {bad}；同一面墙切成几块分开画，不一样的格子 {d}"); raise SystemExit(bool(bad + d))
