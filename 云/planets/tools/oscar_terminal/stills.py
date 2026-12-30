"""六层各一张定好的画面，1 倍和 4 倍。  python -B -m oscar_terminal.stills"""
from .halls import *
from .whole import MOUT
if __name__ == "__main__":
    for f in LAY:
        s = hall(f); x = s.pick + 240 if getattr(s, "pick", None) is not None else s.w // 2
        cam = min(s.w - 480, max(0, s.pick)); h = HE.stand(cam + 240, FL, LAY[f]["side"] < 0, lambda _: FL)
        im = view(f, cam, h).convert("RGB"); n = f"{f}层_{LAY[f]['name']}"; im.save(MOUT / f"{n}_1倍.png"); im.resize((1920, 1080), 0).save(MOUT / f"{n}_4倍.png"); print(n, im.size, "镜头", cam)
