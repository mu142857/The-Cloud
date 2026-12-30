"""出图：python -B -m oscar_terminal.make 1 2 3（在 planets/tools 下）。写到 docs/奥斯卡折跃站/定调/"""
import sys, importlib
from .kit import ROOT, RAMP, RAMP_B
OUT = ROOT / "docs/奥斯卡折跃站/定调"
NAME = {"1": "一_接收机大厅", "2": "二_候车和长队", "3": "三_出发口"}
def save(im, n): im = im.convert("RGB"); im.save(OUT / f"{n}.png"); im.resize((1920, 1080), 0).save(OUT / f"{n}_4倍.png")
if __name__ == "__main__":
    for k in sys.argv[1:]:
        m = importlib.import_module(f".shot{k[0]}", "oscar_terminal"); b = k.endswith("b"); save(m.draw(RAMP_B if b else RAMP), NAME[k[0]] + ("_乙" if b else ""))
