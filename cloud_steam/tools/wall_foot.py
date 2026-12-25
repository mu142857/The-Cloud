"""墙脚的水印、药渣、谷壳、沙子（sand-houses 的 待审/墙根/<块>/<屋>/贴片.png）贴到游戏里的前墙上。大小和前墙一样，只有改过的格子不透明。
「屋顶窗口」是同一个办法，屋身.png、前墙.png 各一张；「里外三」贴在 室内.png 上，写成 wall_foot.py 室内，要在出光柱之前跑。
要在 door_walls.py 后头跑：茶馆、药铺、写信的把墙补到台面，多的那两行会让它照旧轮廓切掉。重跑多少遍都一样。"""
import sys
from pathlib import Path
from PIL import Image
import moved

HERE = Path(__file__).resolve().parent.parent
SRC = moved.ART / "沙漠房子/待审"
# 审过的才写进来
OK = {"墙根": ("sand_ji_x4/cha", "sand_ji_x3/yao", "sand_ji_x2/xin", "sand_ji_s2/bu", "sand_ji_s3/zhan", "sand_ji_s4/liang2", "sand_ji_s3/gu", "sand_ji_s4/cai", "sand_ji_x3/bie", "sand_qu_s3/xie"),
      "墙根二": ("sand_huaishu/mian", "sand_huaishu/gang", "sand_zhenxi/che", "sand_ji_s2/tang", "sand_ji_s3/guan"),
      "蓝灰布贴片": ("sand_qu_x2/tao",)}      # 淘渠人家的墙整张用门那边存的，门前晾的布换了色进不来，单给一张
ROOF = ("sand_huaishu/bank", "sand_huaishu/gang", "sand_huaishu/piao", "sand_ji_s2/tang", "sand_ji_s3/gu", "sand_ji_s3/zhan", "sand_ji_s4/liang2", "sand_ji_x2/xin", "sand_qu_s3/xie", "sand_qu_x2/tao", "sand_zhenxi/che")      # 屋顶和窗口（sand-houses）
INSIDE = {"xie": "sand_qu_s3/xie", "tao": "sand_qu_x2/tao"}      # 里外三：屋里补的窗。淘渠人家的灯要先让到 (107,58)（屋里的灯.py）
walls = [(q, k, "前墙") for d, ks in OK.items() for k in ks for q in (SRC / d / k / "贴片.png", SRC / d / k / "探到地面.png") if q.exists()]
for k in ROOF: walls += [(q, k, t) for t in ("屋身", "前墙") if (q := SRC / f"屋顶窗口/areas/{k.replace('/', '/houses/')}/贴片_{t}.png").exists()]
NEAR = ("sand_huaishu/yan", "sand_huaishu/bank", "sand_huaishu/shu", "sand_huaishu/piao", "sand_huaishu/pi", "sand_ji_s3/zhan", "sand_ji_x4/cha", "sand_qu_s2/gang")      # 墙面近看（sand-houses），贴在最后
for k in NEAR:
    q = [(p, k, t) for t in ("屋身", "前墙") if (p := SRC / f"墙面/areas/{k.replace('/', '/houses/')}/贴片_{t}.png").exists()]; assert q, k; walls += q
if "室内" in sys.argv: walls = [(SRC / f"里外三/{h}/贴片.png", k, "室内") for h, k in INSIDE.items()]
for p, k, part in walls:      # 探到地面 = 土往地面上摊的一两行，跟墙一起淡，要叠在贴片后头
    b, h = k.split("/"); to = HERE / f"art/newlook/areas/{b}/houses/{h}/{part}.png"
    a, w = Image.open(moved.held(p)).convert("RGBA"), Image.open(to).convert("RGBA")
    assert a.size == w.size, (b, h, a.size, w.size); assert set(a.getchannel("A").tobytes()) <= {0, 255}, f"{p} 有半透明的像素"
    new = w.copy(); new.alpha_composite(a); n = sum(x != y for x, y in zip(new.get_flattened_data(), w.get_flattened_data()))
    if n: new.save(to)
    print(f"{b}/{h} {part} {p.stem}：{n} 格")
