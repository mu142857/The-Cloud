"""矮烟囱脚的门洞补矮 12 格，西边那只歪罐落回去刚好盖满。不画新东西：拱顶和烟黑原样往下挪，上半截空出来，露的是 lower.png 里原来的砖墙。
python3 -B 门洞补矮.py（一秒）。原图是 沙漠房子/没人叫你去.py 出的；那边要是重出了，这个也要再跑一遍。"""
from pathlib import Path; from PIL import Image
R=Path(__file__).resolve().parents[3]/'art/sand_town'
a=Image.open(R/'沙漠房子/待审/没人叫你去/矮烟囱脚_门洞.png').convert('RGBA'); 矮=12
顶=a.crop((12,9,33,29)); o=a.copy(); o.paste((0,0,0,0),(12,9,33,9+20+矮)); o.paste(顶,(12,9+矮)); o.save(R/'烟囱上的飞碟/矮烟囱脚_门洞.png')
