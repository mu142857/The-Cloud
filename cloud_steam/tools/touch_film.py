#!/usr/bin/env python3
"""tools/touch_film.py：不开窗口看场景互动动起来的样子。先录：
  tools/gt_headless.sh 50 日志 -- --planet=sand --entry=sand_yaopo/坡顶 --touchtest=film=1085,1,330,0:,20:right,110:right+run,230:
（章鱼照游戏里现在的画法；要拍新画法，录的那条最后加 --newocto）
（film=从哪个 x,离地多高,录几帧,第几帧:按什么键+键…）
再拼：python3 tools/touch_film.py 出.gif [放大几倍] [只要 a-b 张]
背景用 云/tools/sand_town/land/标杆看.py 的那几层现拼，和游戏里的层一样挪。"""
import json, sys, subprocess, tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "云/tools/sand_town/land"))
import 标杆看 as K                                                    # noqa: E402

USER = Path.home() / "Library/Application Support/Godot/app_userdata/云 Steam"
AT = (1440, -270)                                                     # sand_yaopo 这一块的左上角，在 sand-land 的本地坐标里
MAP = json.loads((ROOT / "data/maps/touch_suiwapo.json").read_text())
SHEET = Image.open(ROOT / "art/touch/suiwapo/图.png").convert("RGBA")


def base():
    """整张不动的地。会动的罐子从小物件里拿掉，不然叠两份"""
    mine = {t["prop"] for t in MAP["things"] if "prop" in t}
    for v in vars(K.T.PI).values():
        if isinstance(v, dict) and "props" in v:
            v["props"] = [p for p in v["props"] if (p.get("id") or p.get("name") or "").split("/")[-1] not in mine]
    return K.NEW()


def main():
    out = Path(sys.argv[1]); k = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    film = json.loads((USER / "film.json").read_text())
    a, b = (int(v) for v in sys.argv[3].split("-")) if len(sys.argv) > 3 else (0, len(film))
    land, ls = base(), {n: K.layer(n) for n in (*K.SPEED, "脚边")}
    tmp = Path(tempfile.mkdtemp())
    for i, f in enumerate(film[a:b]):
        ox, oy = round(f["cam"][0]), round(f["cam"][1])               # 镜头左上角，这一块自己的坐标
        cx, cy = ox + AT[0], oy + AT[1]
        s = K.T.back(cx, cy)
        for n in K.ORDER_B: K.put_layer(s, ls.get(n), n, cx, cy)

        def draw(d, dx=0):
            if d[0] == "dot":
                x, y, w, h = (round(v) for v in d[1])
                s.alpha_composite(Image.new("RGBA", (max(w, 1), max(h, 1)), "#" + d[2]), (x - ox, y - oy)) if 0 <= x - ox < 478 and 0 <= y - oy < 268 else None
                return
            x, y, w, h = (int(v) for v in d[1])
            g = SHEET.crop((x, y, x + w, y + h))
            if d[3]: g = g.transpose(Image.FLIP_LEFT_RIGHT)
            K.put_(s, g, round(d[2][0]) + round(dx) - ox, round(d[2][1]) - oy)
        for d in f["draws"][:f["deep"]]: draw(d, f["deep_x"])
        s.alpha_composite(land.crop((cx + K.T.X0, cy + K.T.Y0, cx + K.T.X0 + 480, cy + K.T.Y0 + 270)))
        rest = f["draws"][f["deep"]:]
        for d in rest:
            if not d[4]: draw(d)
        for c, at in f["props"]:
            x, y, w, h = (int(v) for v in c)
            K.put_(s, SHEET.crop((x, y, x + w, y + h)), round(at[0]) - ox, round(at[1]) - oy)
        her = USER / f"film_{a + i:03d}.png"
        if her.exists():
            g = Image.open(her).convert("RGBA")
            K.put_(s, g, round(f["her"][0]) - ox - (g.width // 2 if f.get("mid") else 0), round(f["her"][1]) - oy - (g.height // 2 if f.get("mid") else 0))
        K.put_layer(s, ls.get("脚边"), "脚边", cx, cy)
        for d in rest:
            if d[4]: draw(d)
        K.put_layer(s, ls.get("最前"), "最前", cx, cy)
        s.convert("RGB").resize((480 * k, 270 * k), Image.NEAREST).save(tmp / f"{i:04d}.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "20", "-i", str(tmp / "%04d.png"), "-filter_complex",
                    "split[a][b];[a]palettegen=max_colors=200:stats_mode=full[p];[b][p]paletteuse=dither=none", str(out)], check=True)
    print(out, b - a, "张", out.stat().st_size // 1024, "KB", tmp)


main()
