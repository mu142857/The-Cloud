extends RefCounted
## 一行从一盏存档灯到下一盏。坐标按各段起点算。s 迎面扫，d 猎犬，e 眼塔，c 母舰，
## p 双飞碟，b 桥下岔路，g 采石场绞盘，j 绊索。相邻搜查队之间留还原和起跑的距离。
const SPAN := 3060
const START := 190
const STAGES := [
	["坠机荒野", "Crash site", "Le crash", "s780 s1670 p2510"],
	["燃烧的残骸", "Burning wrecks", "Épaves en feu", "s570 j970 p1490 s2360"],
	["风蚀柱", "Wind pillars", "Piliers du vent", "d650 s1380 d2040 p2650"],
	["回声峡谷", "Echo canyon", "Gorge des échos", "e580 d1260 e1990 s2570"],
	["盐沟", "Salt ravine", "Ravin de sel", "b690 p1460 d2110 e2670"],
	["废矿口", "Mine entrance", "Entrée de la mine", "c790 j1410 s1950 d2580"],
	["采石场", "The quarry", "La carrière", "e530 g1180 d1800 p2520"],
	["运石道", "Haul road", "Chemin des carriers", "d530 b1230 c2130 j2700"],
	["吊车坟场", "Broken cranes", "Grues brisées", "p600 e1300 g1920 c2600"],
	["镇外哨卡", "Outer post", "Poste avancé", "e590 d1190 p1850 b2580"],
	["断桥", "Broken span", "Le pont brisé", "s540 c1330 j1860 d2210 e2670"],
	["最后一座桥", "Last crossing", "Le dernier pont", "p550 b1290 c2120"]
]
var end_x := START + SPAN * STAGES.size()
const TUNNEL := 80.0
const HEIGHTS := [0.6, 0.9, 1.35, 1.5, 1.0, 1.2, 0.6, 1.1, 1.0, 0.65]
var hazards: Array[Dictionary] = []
var tunnels: Array[float] = []
var lower := -1.0
var stage := 0

func _init() -> void:
	for i in STAGES.size():
		for token in STAGES[i][3].split(" "):
			var k: String = token.left(1)
			var x := float(START + SPAN * i + int(token.substr(1)))
			if k == "b": tunnels.append(x)
			hazards.append({"kind": k, "x": x, "stage": i, "time": -1.0, "clear": false,
				"noise": false, "track": 0.0, "lock": 0.0, "progress": 0.0, "hit": false})

func reset(index: int) -> void:
	stage = index
	lower = -1.0
	for q in hazards:
		q.time = -1.0
		q.clear = q.stage < index
		q.noise = false
		q.track = 0.0
		q.progress = 0.0
		q.hit = false
		q.lock = 0.0

func floor_at(x: float) -> float:
	var section := clampi(floori((x - START) / SPAN), 0, STAGES.size()-1)
	if section >= 10: return 204.0
	var blend := smoothstep(0.0, 180.0, x - (START + section * SPAN))
	var size := lerpf(HEIGHTS[maxi(0, section - 1)], HEIGHTS[section], blend)
	var t := smoothstep(0.0, 180.0, START + 10 * SPAN - x)
	return 204.0 + t * (3.0 + size * (sin(x / 196.0) * 10.0 + sin(x / 71.0) * 3.8) * smoothstep(0.0, 300.0, x - 200.0))

func depth(x: float) -> float:
	if lower < 0.0: return 0.0
	return TUNNEL * smoothstep(295.0, 108.0, absf(x - lower))

func ground(x: float) -> float:
	return floor_at(x) + depth(x)

func fork(x: float) -> float:
	for at in tunnels:
		if x >= at - 365 and x <= at - 282: return at
	return -1.0

func checkpoint() -> float:
	return float(START + stage * SPAN)

## 飞碟和猎犬按进入视野的时刻出发。显示和判定共用同一套灯位。
func patrol(q: Dictionary) -> Array:
	var t: float = q.time
	var out := []
	var group: String = q.kind
	if t < 0.0 or q.clear: return out
	if group == "e" or group == "b":
		var cycle := fposmod(t, 6.4)
		out.append(["eye", q.x, 0.0, 114.0, cycle < 3.35, cycle > 5.65])
	elif group == "d":
		# 听见奔跑声后追到最后一串脚印，回头再闻一次。
		var nose := 200.0 - 103.0 * t
		var way := -1
		if q.noise:
			# 循最后的落脚点越过她，再折返嗅一次。变身后要等它第二次走开。
			var turn: float = q.track - 94.0
			var dt := t - (200.0-turn)/103.0
			if dt > 0.0:
				nose = turn + minf(1.56,dt)*122.0 - maxf(0.0,dt-1.56)*140.0
				way = 1 if dt < 1.56 else -1
		out.append(["dog", q.x + nose, way, 95.0, true, false])
	elif group in ["s", "p", "c"]:
		var n := 3 if group == "c" else 2 if group == "p" else 1
		for i in n:
			var fly := t - i * (1.88 if group == "c" else 2.45)
			if fly < 0.0: continue
			var x := 164.0 - fly * (92.0 if n == 1 else 102.0)
			var high := 100.0 + 7.0 * sin(fly * 2.3) + (i % 2) * 33.0
			if group == "c":
				# 从移动的舰腹依次放下，离开舱口才打开探照灯。
				x = 146.0 - 28.0 * t + (1-i)*43 - maxf(0.0, fly-0.45)*69.0
				high = lerpf(163.0, 84.0, smoothstep(0.0,0.78,fly))
			out.append(["small" if group == "c" else "disc", q.x + x, high, 48.0 if group == "c" else 62.0, group != "c" or fly > 0.5, false])
	return out

func safe_to_leave(q: Dictionary) -> bool:
	if q.time < 0: return true
	match q.kind:
		"e","b": return fposmod(q.time,6.4) > 3.35 and fposmod(q.time,6.4) < 4.4
		"s","p","c": return q.time > (3.3 if q.kind == "s" else 5.4 if q.kind == "p" else 6.4)
		"d": return not q.noise or q.time > (294.0-q.track)/103.0 + 1.56
	return true

func exposed(lamp: Array, feet: Vector2) -> bool:
	if not lamp[4] or depth(feet.x) > 54: return false
	var dx: float = feet.x - lamp[1]
	var above := ground(feet.x) - feet.y
	match lamp[0]:
		"dog": return above < 38.0 and dx * lamp[2] > -15 and dx * lamp[2] < lamp[3]
		"eye": return absf(dx) < lamp[3] - above * 0.55
		_: return absf(dx) < lamp[3] - above * 0.25
