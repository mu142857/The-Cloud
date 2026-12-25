#!/usr/bin/env python3
"""把 云/docs/砂岩星球/打通路/第一段.json 抄成 data/drone.json（飞碟、大秤、水嘴、闸绳、后门的坐标和秒数）。设计改了就再跑一次：python3 tools/drone_data.py
长相和压迫感的数不在这里，在 data/drone_look.json，那份手改。"""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
d = json.loads((R.parent / "云/docs/砂岩星球/打通路/第一段.json").read_text())
d["_说明"] = "tools/drone_data.py 抄的，别手改。原件是 云/docs/砂岩星球/打通路/第一段.json。坐标全是镇坐标（槐树下左上角 0,0）。"
(R / "data/drone.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
print("data/drone.json")
