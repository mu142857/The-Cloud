extends SceneTree
## 法务街西头和法院里头，从头走一遍，无窗口：
## 东口出来往西走到最西头 → 看镜头抬放 → 上台阶、量每一级脚踩的高度 → 进门 → 长廊走到头、开关灯 → 法庭走到头、陆龟缩头 → 原路出来 → 下台阶 → 事务所、两个地铁口还在、还能上车。
## zsh planets/tools/gt_headless.sh 500 日志 -s res://planets/tools/oscar_court_check.gd -- --board_test
## 最后一行「COURT 完，出错 0」，SCRIPT ERROR 是 0 才算过。
const LAW := "res://planets/scenes/oscar_law.tscn"
const HALL := "res://planets/scenes/oscar_court.tscn"
const OFFICE := "res://planets/scenes/oscar_office.tscn"
const TRAIN := "res://planets/scenes/oscar_metro.tscn"

var bad := 0
var fare: GDScript


func _initialize() -> void:
	_all.call_deferred()


func _ok(yes: bool, words: String) -> void:
	if not yes:
		bad += 1
	print("COURT ", "好  " if yes else "不对  ", words)


func _frames(n: int) -> void:
	for i in n:
		await process_frame


## 等到 yes() 是真的，最多等 seconds 秒。
func _till(yes: Callable, seconds: float) -> bool:
	while seconds > 0.0:
		if yes.call():
			return true
		await process_frame
		seconds -= root.get_process_delta_time()
	return yes.call()


func _is(path: String) -> bool:
	return current_scene != null and current_scene.is_node_ready() and current_scene.scene_file_path == path


## 按住一个方向走到 x，一路上每帧叫一次 watch。走不到就算错。
func _go(s: Node, x: float, watch := Callable()) -> bool:
	var way := signf(x - s.hero.position.x)
	var key := "ui_right" if way > 0.0 else "ui_left"
	Input.action_press(key)
	var left := 60.0
	while left > 0.0 and (x - s.hero.position.x) * way > 0.0:
		if watch.is_valid():
			watch.call()
		await process_frame
		left -= root.get_process_delta_time()
	Input.action_release(key)
	await _frames(10)
	return left > 0.0


func _all() -> void:
	await process_frame
	fare = load("res://planets/scripts/oscar_metro/fare.gd")
	await _street()
	await _inside()
	await _back()
	for one: String in ["office", "west", "east"]:
		await _old(one)
	print("COURT 完，出错 %d" % bad)
	quit(1 if bad > 0 else 0)


# ---------------------------------------------------------------- 街上

func _street() -> void:
	change_scene_to_file(LAW)
	await _till(_is.bind(LAW), 10.0)
	var s := current_scene
	await _till(func() -> bool: return not s.boarding, 10.0)
	print("COURT ", "从 x=%.0f 出发" % s.hero.position.x)
	var seen := {"low": 999.0, "high": -999.0, "jump": 0.0, "cam": NAN, "speed": 0.0, "kink": 0.0, "top": 999.0, "west": 999.0, "flat": 0.0, "last": NAN}
	var watch := func() -> void:
		var y: float = s.hero.position.y
		seen.low = minf(seen.low, y)
		seen.high = maxf(seen.high, y)
		seen.west = minf(seen.west, s.cam.position.x)
		var c: float = s.cam.position.y
		if not is_nan(seen.last):
			var v: float = (c - seen.last) / maxf(root.get_process_delta_time(), 0.001)
			seen.jump = maxf(seen.jump, absf(c - seen.last))
			seen.kink = maxf(seen.kink, absf(v - seen.speed))
			seen.speed = v
		seen.last = c
		var x: float = s.hero.position.x
		if absf(x + 104.0) < 6.0:
			seen.top = minf(seen.top, c - 135.0)
		if x > 60.0:
			seen.flat = maxf(seen.flat, absf(c - 175.0))
	_ok(await _go(s, -104.0, watch), "从东走到雕像跟前")
	_ok(seen.flat < 0.1, "旧街那段镜头没有抬，最多差 %.2f" % seen.flat)
	await _frames(90)
	watch.call()
	_ok(absf(seen.top - 14.0) < 1.0, "雕像跟前镜头上沿在 %.1f（要 14，抬满 26）" % seen.top)
	s._prompt()
	_ok(s.focus == "statue", "雕像跟前的牌子是「%s」" % s.label.text)
	s._read_statue()
	await _frames(20)
	_ok(s.notice.visible and s.notice.text.count("\n") == 2, "石座的字：%s" % s.notice.text.replace("\n", " / "))
	_ok(await _go(s, -300.0, watch), "从雕像往西走")
	await _frames(60)
	_ok(absf(s.cam.position.y - 175.0) < 2.0, "离开以后镜头放回 %.1f" % (s.cam.position.y - 135.0))
	_ok(await _go(s, -915.0, watch), "走到最西头 x=%.0f" % s.hero.position.x)
	_ok(seen.low >= 220.0 and seen.high <= 231.0, "一路脚在 %.0f 到 %.0f 行" % [seen.low, seen.high])
	_ok(seen.west >= -721.0, "镜头最西停在 %.0f" % seen.west)
	_ok(seen.jump < 4.0, "镜头一帧最多挪 %.2f 格" % seen.jump)
	s._prompt()
	await _go(s, -787.0)
	s._prompt()
	_ok(s.focus == "side", "侧门的牌子是「%s」" % s.label.text)
	await _go(s, -490.0)
	s._prompt()
	_ok(s.focus == "steps", "台阶底下的牌子是「%s」" % s.label.text)
	# 按着上，一级一级看脚
	var want: Array = s.court.treads
	var hit := {}
	Input.action_press("ui_up")
	var left := 12.0
	var off := 0.0
	seen.last = NAN
	seen.jump = 0.0
	while left > 0.0 and not (s.tread == 7 and not s.climbing):
		await process_frame
		left -= root.get_process_delta_time()
		watch.call()
		if s.tread >= 0:
			hit[s.tread] = true
			for leg: Object in s.hero.legs:
				if leg.st == s.hero.GRIP:                       # 扒住的那几条要踩在某一级的踏口上，或者还在平地
					var near := absf(leg.tip.y - 228.0)
					for t: float in want:
						near = minf(near, absf(leg.tip.y - (t - 1.0)))
					off = maxf(off, near)
	Input.action_release("ui_up")
	_ok(hit.size() == 8, "八级都踩过：%d" % hit.size())
	_ok(off <= 1.0, "触手离踏口最多 %.1f 格" % off)
	await _frames(40)
	_ok(absf(s.hero.position.y - 169.0) <= 2.0, "站在平台上，脚在 %.0f 行（平台 169）" % s.hero.position.y)
	_ok(absf(s.cam.position.y - 123.0) < 1.5, "平台上镜头上沿 %.1f（要 -12）" % (s.cam.position.y - 135.0))
	_ok(seen.jump < 4.0, "上台阶时镜头一帧最多挪 %.2f 格" % seen.jump)
	s._prompt()
	_ok(s.focus == "court", "门口的牌子是「%s」" % s.label.text)
	s._enter_court()
	_ok(await _till(_is.bind(HALL), 12.0), "进了法院")


# ---------------------------------------------------------------- 里头

func _inside() -> void:
	if not _is(HALL):
		change_scene_to_file(HALL)
		await _till(_is.bind(HALL), 10.0)
	var s := current_scene
	_ok(await _till(func() -> bool: return not s.busy, 8.0), "从正门走进长廊")
	var low := {"a": 999.0, "b": -999.0}
	var watch := func() -> void:
		low.a = minf(low.a, s.hero.position.y - s._floor(s.hero.position.x))
		low.b = maxf(low.b, s.hero.position.y - s._floor(s.hero.position.x))
	_ok(await _go(s, 624.0, watch), "长廊往西走")
	s._prompt()
	_ok(s.focus == "lamp3", "投币表的牌子是「%s」" % s.label.text)
	var r: float = s.hero._lamps[3].r
	s._act("lamp3")
	await _frames(60)
	_ok(s.lamps[3].on and absf(s.lamps[3].k - 1.0) < 0.01 and s.hero._lamps[3].r > r, "灯亮了")
	s._act("lamp3")
	await _frames(40)
	_ok(not s.lamps[3].on and s.lamps[3].k < 0.01, "灯灭了")
	_ok(await _go(s, 32.0, watch), "长廊走到最西头")
	_ok(await _go(s, 66.0, watch), "回到法庭小门")
	_ok(low.a > -9.0 and low.b < 1.5, "长廊里脚离地 %.0f 到 %.0f" % [low.a, low.b])
	s._prompt()
	_ok(s.focus == "small", "小门的牌子是「%s」" % s.label.text)
	s._act("small")
	_ok(await _till(func() -> bool: return s.part == 1 and not s.busy, 8.0), "进了法庭，x=%.0f" % s.hero.position.x)
	low.a = 999.0
	low.b = -999.0
	_ok(s.judge.frame < 4, "陆龟伸着头，第 %d 格" % s.judge.frame)
	_ok(await _go(s, 396.0, watch), "走到木台后面")
	_ok(await _till(func() -> bool: return s.judge.frame >= 10, 5.0), "陆龟缩进去了，第 %d 格" % s.judge.frame)
	_ok(absf(s.hero.position.y - 237.0) <= 7.0, "坑里脚在 %.0f 行（坑底 237）" % s.hero.position.y)
	_ok(await _go(s, 30.0, watch), "法庭走到最西头")
	_ok(await _till(func() -> bool: return s.judge.frame < 4, 5.0), "陆龟又伸出来了")
	_ok(low.a > -14.0 and low.b < 9.0, "法庭里脚离地 %.0f 到 %.0f" % [low.a, low.b])
	_ok(await _go(s, 612.0, watch), "走回小门")
	s._act("back")
	_ok(await _till(func() -> bool: return s.part == 0 and not s.busy, 8.0), "回到长廊，x=%.0f" % s.hero.position.x)
	_ok(await _go(s, 905.0), "走回正门")
	s._prompt()
	_ok(s.focus == "gate", "正门的牌子是「%s」" % s.label.text)
	s._act("gate")
	_ok(await _till(_is.bind(LAW), 10.0), "出了法院")


func _back() -> void:
	if not _is(LAW):
		return
	var s := current_scene
	_ok(await _till(func() -> bool: return not s.boarding, 8.0), "门在身后合上")
	_ok(s.up and s.tread == 7 and absf(s.hero.position.x + 490.0) < 4.0, "站在法院门口 x=%.0f y=%.0f" % [s.hero.position.x, s.hero.position.y])
	_ok(s.court.door.frame == 0, "门关着")
	s._climb(-1, true)
	_ok(await _till(func() -> bool: return not s.climbing and not s.up, 12.0), "下到街上，脚在 %.0f 行" % s.hero.position.y)
	await _frames(60)
	_ok(absf(s.hero.position.y - 228.0) <= 2.0 and not s.hero.puppet, "站在街上，自己走")
	_ok(await _go(s, 100.0), "走回旧街")


# ---------------------------------------------------------------- 原来就有的

func _old(what: String) -> void:
	fare.trip = {}
	change_scene_to_file(LAW)
	await _frames(4)
	await _till(_is.bind(LAW), 10.0)
	var s := current_scene
	await _till(func() -> bool: return not s.boarding, 10.0)
	if what == "office":
		s.office_open = true
		s.hero.place(Vector2(458, 228))
		await _frames(20)
		s._prompt()
		_ok(s.focus == "office", "事务所门口的牌子是「%s」" % s.label.text)
		s._enter_office()
		_ok(await _till(_is.bind(OFFICE), 12.0), "进了事务所")
		return
	var x := 92.0 if what == "west" else 1370.0
	fare.ticket = {"from": "law", "to": "visit", "price": 0, "owed": false}
	s.hero.place(Vector2(x, 228))
	await _frames(20)
	s._prompt()
	_ok(s.focus == "gate", "%s口的牌子是「%s」" % ["西" if what == "west" else "东", s.label.text])
	var seen := {"cam": INF}
	s._board()
	var left := 15.0
	while left > 0.0 and is_instance_valid(s) and s.is_inside_tree():
		seen.cam = minf(seen.cam, s.cam.position.x)
		await process_frame
		left -= root.get_process_delta_time()
	_ok(not fare.trip.is_empty(), "%s口上了车" % ("西" if what == "west" else "东"))
	print("COURT ", "上车时镜头最西在 %.0f" % seen.cam)
	await _till(_is.bind(TRAIN), 6.0)
	_ok(_is(TRAIN), "到了车厢里")
