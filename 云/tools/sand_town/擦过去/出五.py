"""身子擦过去会动的第五批（sand-touch，12-25）：凉沟岩缝那线光照着的三片蕨叶（sand-land 画的，爬上爬下/岩缝_蕨.png）。她踩上那层台子、从跟前走过，三片各晃各的
  python3 -B 出五.py       出 云/art/sand_town/擦过去五/
  python3 -B 出五.py 装    再拷进游戏。排在 出四.py 装 后头；area.gd 的 _build_hang 那一行要加上「擦过去五」。件.json 里的「岩缝_蕨」不要再装成大图，不然画两份
怎么抠、怎么收都在 出.py、出二.py。同一批里别的几件（细根、筐、铅坠、扶手绳）是跨块大图，归 swing.py 的 HANG。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
_五 = Path(__file__).resolve().parent; exec(compile((_五 / '出二.py').read_text().split('# ---- 沟底：')[0].replace("__file__", "str(_五 / '出二.py')"), str(_五 / '出二.py'), 'exec'))
O = C / '云/art/sand_town/擦过去五'
蕨 = 读(C / '云/art/sand_town/爬上爬下/岩缝_蕨.png'); _y, _x = np.mgrid[0:蕨.shape[0], 0:蕨.shape[1]]
左 = (_y > 14) & (_x < np.interp(_y, [15, 20, 24], [16, 17, 19])); 右 = (_y > 10) & (_x > np.interp(_y, [11, 20, 24, 33], [27, 27, 23, 22])); 片 = [(左, .62, 2.2, .17, .35), (右, .7, 2.6, .16, .35), (~左 & ~右, .8, 3.2, .15, .5)]      # 竖着的那片最高，晃得最开
加('rooted', '岩缝的蕨', 'main', '', '', [扎(np.where(m[..., None], 蕨, 0).astype(np.uint8), 6655, -828, *数) for m, *数 in 片], foot=-828 + 蕨.shape[0])
if __name__ == '__main__': 收('擦过去五')
