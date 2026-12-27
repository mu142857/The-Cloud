extends RefCounted
## 一间房（area.gd）、打通和存档（opens.gd、save.gd）、每间房的声音（room_sound.gd）的自测。town_selftest.gd 的 --towntest=view 叫它。
## 游戏里现在还没有堵着的路，所以把 sand.json 抄一份到 user://，临时加上几处堵的再测；存档也写在 user:// 的假档里，不碰真的。

const SAVE := preload("res://planets/scripts/save.gd")
const MAP := "user://view_test_map.json"
const DISK := "user://view_test_save.json"
var t: Node
var main: Node
var p: CharacterBody2D

func run(test: Node) -> void:
	t = test
	main = t.main
	p = main.player
	await _rooms()
	await _edges()
	await _falls()
	await _sound()
	await _opens()
	_disk()
	for f in [MAP, DISK, DISK + ".坏的", DISK + ".tmp"]: if FileAccess.file_exists(f): DirAccess.remove_absolute(f)

# ---------------------------------------------------------------- 真的几间房
func _rooms() -> void:
	var a: Node2D = main.area
	var home: Vector2 = a.book.home_at
	for q in [["sand_zhenxi/飞船", "陶瓦镇"], ["面铺门口", "陶瓦镇"], ["sand_yaopo/坡顶", "陶瓦镇"], ["sand_ganji/沟底", "赶集路"], ["sand_ji_s3/挂铺二右", "集市"], ["sand_qu_s1/上西口", "暗渠"], ["sand_qu_x3/歇脚井脚", "暗渠"]]:
		main.enter_at(q[0])
		main.snap_cam()
		await t.f(5)
		var r: Dictionary = a.room_at(p.position)
		t.ok(r.name == q[1], "%s 该算在 %s，算成了 %s" % [q[0], q[1], r.name])
		t.ok(r.frame.encloses(Rect2(main.cam_pos.round(), main.VIEW)), "%s 镜头 %s 出了框 %s" % [q[0], main.cam_pos, r.frame])
		t.ok(a.backdrop.visible == (main.newlook or q[1] == "陶瓦镇" or q[1] in ["赶集路", "集市"] and a.backdrop.a > 0.0), "%s 镇上的背景露不露不对" % q[0])      # 新画面里暗渠上头也看得见远处的天（sand_new.json 的 back）
	# 每个地方都在一间有名字的房里
	for n in a.nodes:
		var k: Dictionary = a.room_at(a.v(a.nodes[n]))
		if k.name == "": t.ok(false, "%s 不在哪间房里" % n)
	# 三个路口来回：真的走过去，镜头落在那一间的框里
	for g in a.gates:
		main.enter_at(g.at)
		main.snap_cam()
		await t.f(5)
		await main.travel(g)
		await t.f(5)
		t.ok(p.position.distance_to(g.to) < 12.0 and a.room_at(p.position).frame.encloses(Rect2(main.cam_pos.round(), main.VIEW)) and a.stream.stats.late == 0, "从 %s 过去不对：人 %s 镜头 %s" % [g.at, p.position - home, main.cam_pos - home])
	print("TOWN 房间 %d 间，路口 %d 个来回" % [a.book.rooms.size() - a.book.rings.size(), a.gates.size()])

# ---------------------------------------------------------------- 交界：临时放三间，两间左右挨着、框差很多，一间叠在上面
func _edges() -> void:
	var a: Node2D = main.area
	var was: Array = a.book.rooms
	var home: Vector2 = a.book.home_at
	var make := func(n: String, r: Rect2, fr: Rect2) -> Dictionary:
		var d: Dictionary = was[0].duplicate()
		d.merge({"name": n, "rect": Rect2(r.position + home, r.size), "frame": Rect2(fr.position + home, fr.size)}, true)
		return d
	a.book.rooms = [was[0], make.call("左", Rect2(0, 0, 1000, 700), Rect2(0, 0, 1000, 700)), make.call("右", Rect2(1000, 0, 1000, 700), Rect2(800, 300, 1200, 400)), make.call("上", Rect2(0, -800, 2000, 800), Rect2(0, -800, 2000, 800))]
	var most := 0.0
	var tall := 0.0
	for y in [40.0, 250.0, 650.0, -30.0]:
		var last := Vector2.INF
		for x in range(300, 1700):
			var c: Vector2 = a.cam_at(home + Vector2(x, y), main.FOOT_X, main.VIEW)
			if last != Vector2.INF: most = maxf(most, (c - last).length())
			last = c
	for x in [200.0, 990.0, 1010.0, 1700.0]:
		var last := Vector2.INF
		for y in range(-400, 500):
			var c: Vector2 = a.cam_at(home + Vector2(x, y), main.FOOT_X, main.VIEW)
			if last != Vector2.INF: tall = maxf(tall, (c - last).length())
			last = c
	t.ok(most <= 5.0 and tall <= 9.0, "人挪 1 像素，镜头横着最多挪了 %.1f，竖着 %.1f" % [most, tall])
	for q in [[Vector2(300, 400), "左"], [Vector2(1700, 400), "右"], [Vector2(900, -500), "上"]]:
		var got: Array = a.rooms_at(home + q[0])
		t.ok(got.size() == 1 and got[0][0].name == q[1] and is_equal_approx(got[0][1], 1.0), "%s 该全在「%s」里，是 %s" % [q[0], q[1], got.map(func(g): return [g[0].name, g[1]])])
	var half: Array = a.rooms_at(home + Vector2(1000, 400))
	t.ok(half.size() == 2 and absf(half[0][1] - 0.5) < 0.01, "踩在交界上该一半一半")
	a.book.rooms = was
	print("TOWN 换房：人挪 1 像素，镜头横着最多挪 %.2f，竖着 %.2f" % [most, tall])

# ---------------------------------------------------------------- 掉出去：按这一间算，不会从暗渠掉进镇子
func _falls() -> void:
	var a: Node2D = main.area
	for n in ["sand_qu_x3/歇脚井脚", "面铺门口", "sand_ji_s3/挂铺二右"]:
		main.enter_at(n)
		main.snap_cam()
		await t.f(40)
		var at: Vector2 = p.position
		var r: Dictionary = a.room_at(at)
		var low: float = minf(r.frame.end.y, r.rect.end.y)
		p.position = Vector2(at.x, low + 60.0)
		await t.f(1)
		t.ok(p.position.y > low, "%s 还没掉到底就被拉回来了" % n)
		var back: bool = await t.until(func(): return p.position.distance_to(at) < 6.0, 1.5)
		t.ok(back, "从 %s 掉出去没回来，在 %s" % [n, p.position - a.book.home_at])
		await t.f(10)
	# 暗渠叠在镇子上面：脚下没地的地方，不能把老远底下的街面当成接得住的地
	var under := 0
	for i in a.floor_paths.size():
		var q: Dictionary = a.floor_paths[i]
		var m: Vector2 = (q.points[0] + q.points[1]) / 2.0
		if a.room_at(m).name != "暗渠": continue
		var own: Array = a.floors_at(m.x).filter(func(y): return y > m.y + 14.0 and y < a.room_at(m).rect.end.y)
		under += int(own.is_empty())
		t.ok(a.floor_below(m) == not own.is_empty(), "%s~%s 脚下有没有地认错了" % [q.a, q.b])
	t.ok(under > 5, "暗渠里没有脚下是空的地方，这条白测了")

# ---------------------------------------------------------------- 声音：旧的淡出、新的淡入，叠着走
func _sound() -> void:
	var a: Node2D = main.area
	var s: Node = main.get_children().filter(func(c): return c.get_script() == main.ROOM_SOUND)[0]
	t.ok(s.voices.is_empty(), "没写声音的房间在响")
	var one := "res://planets/audio/sfx/pat.wav"
	var two := "res://planets/audio/sfx/small_click.wav"
	for r in a.book.rooms:
		if r.name == "陶瓦镇": r["sound"] = one
		if r.name == "暗渠": r["sound"] = two
	main.enter_at("面铺门口")
	await t.f(60)
	t.ok(s.voices.has(one) and s.voices[one].level > 0.2 and s.voices[one].level < 0.9, "一秒的时候该响到一半")
	await t.f(90)
	t.ok(s.voices[one].level == 1.0, "两秒多还没全响")
	main.enter_at("sand_qu_s1/上西口")
	await t.f(60)
	t.ok(s.voices.has(one) and s.voices.has(two) and absf(s.voices[one].level + s.voices[two].level - 1.0) < 0.1, "换房时两边没有叠着")
	t.ok(absf(db_to_linear(s.voices[one].node.volume_db) - sin(s.voices[one].level * PI / 2.0)) < 0.01, "音量没跟着走")
	await t.f(90)
	t.ok(not s.voices.has(one) and s.voices[two].level == 1.0 and s.get_child_count() == 1, "旧的没停干净")
	for r in a.book.rooms: r.erase("sound")
	await t.f(150)
	t.ok(s.voices.is_empty() and s.get_child_count() == 0, "声音拿掉以后还在响")

# ---------------------------------------------------------------- 堵着的路
func _opens() -> void:
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(main.world.planets.sand.map))
	var strip := "res://planets/art/jing/远新/牛车_沙.png"
	map["locks"] = [{"a": "sand_ganji/沟东沿", "b": "sand_ganji/路东头", "requires": "test_door"}, {"a": "sand_qu_s2/缸腰板梯顶", "b": "sand_qu_s2/缸边梯脚", "requires": "test_ladder"}]
	map["actions"] = [{"at": "sand_ganji/沟东沿", "flag": "test_door", "kind": "推开", "other": "sand_ganji/路东头", "pic": {"pic": strip, "cells": 8, "ms": 100, "at": [4850, 330]}},
		{"at": "sand_qu_s2/缸腰板梯顶", "flag": "test_ladder", "kind": "放下来"}]
	var f := FileAccess.open(MAP, FileAccess.WRITE)
	f.store_string(JSON.stringify(map))
	f.close()
	if FileAccess.file_exists(DISK): DirAccess.remove_absolute(DISK)
	main.save_to = DISK
	main.world.planets.sand.map = MAP
	main.load_area("sand", "sand_ganji/沟东沿")
	var a: Node2D = main.area
	t.town = a.town
	await t.f(60)
	var door: Dictionary = a.action_near(p.position)
	t.ok(door.get("flag", "") == "test_door" and door.node != null and door.node.frame == 0, "门口认不出这扇门，或者堵着的图没画")
	# 没打通：往右撞墙，走不过去，跳也跳不过去
	var x0: float = a.v(a.nodes["sand_ganji/沟东沿"]).x
	for jump in [false, true]:
		p.sim = {"right": true, "run": true}
		if jump: p.sim["jump"] = true
		await t.f(90)
		p.sim = {}
		await t.f(20)
		t.ok(p.position.x < x0 + 12.0, "门没开，人过去了，在 %+.0f" % (p.position.x - x0))
	# 站在那一边按不动
	main.enter_at("sand_ganji/路东头")
	await t.f(20)
	t.ok(a.action_near(p.position) == door and a.opens.why_not(door, p.position) == "side" and not a.opens.press(door) and not main.flag("test_door"), "站错了边也打得开")
	main._update_prompt()
	t.ok(main.prompt.visible and main.prompt.text == main.word("wrong_side"), "站错了边没说打不开，写的是 %s" % main.prompt.text)
	# 站对了边：有动作、放完才通、只能按一次
	p.place(Vector2(x0 - 8.0, a.v(a.nodes["sand_ganji/沟东沿"]).y - 3.0))
	await t.f(20)
	main._update_prompt()
	t.ok(main.prompt.text == "E  " + main.word("推开"), "提示不对：%s" % main.prompt.text)
	t.ok(a.opens.press(door) and p.frozen and not a.opens.press(door), "按了没反应，或者能连按")
	await t.f(25)
	t.ok(door.node.frame in [3, 4] and not main.flag("test_door"), "动作放到第 %d 格，或者还没放完就通了" % door.node.frame)
	await t.f(30)
	t.ok(main.flag("test_door") and not p.frozen and door.node.frame == 7, "放完了没通")
	t.ok(a.action_near(p.position).is_empty(), "打通了还能再按")
	p.sim = {"right": true, "run": true}
	var past: bool = await t.until(func(): return p.position.x > x0 + 200.0, 4.0)
	p.sim = {}
	t.ok(past, "打通了还走不过去")
	# 没图的：梯子放下来
	main.enter_at("sand_qu_s2/缸腰板梯顶")
	main.snap_cam()
	await t.f(20)
	t.ok(a.ladder_at(p.position, 1).is_empty(), "梯子没放下来就能爬")
	t.ok(a.opens.press(a.action_near(p.position)), "梯子放不下来")
	await t.f(3)
	t.ok(main.flag("test_ladder") and not a.ladder_at(p.position, 1).is_empty(), "放下来了还是不能爬")
	# 退出游戏再进来：什么都清掉，只从存档读
	t.ok(SAVE.read(DISK).get("opened", []) == ["test_door", "test_ladder"], "存档里是 %s" % [SAVE.read(DISK)])
	main.flags.clear()
	main.memory.opened = []
	main.load_save()
	main.load_area("sand", "sand_ganji/沟东沿")
	a = main.area
	t.town = a.town
	await t.f(60)
	t.ok(a.opens.list[0].node != null and a.opens.list[0].node.frame == 7 and a.action_near(p.position).is_empty(), "再进来门是关着的")
	p.sim = {"right": true, "run": true}
	past = await t.until(func(): return p.position.x > x0 + 200.0, 4.0)
	p.sim = {}
	t.ok(past, "再进来走不过去")
	# 按到一半换了地方：人不能卡住
	main.flags.erase("test_door")
	a.refresh_gates()
	p.place(Vector2(x0 - 8.0, a.v(a.nodes["sand_ganji/沟东沿"]).y - 3.0))
	await t.f(20)
	t.ok(a.opens.press(a.opens.list[0]) and p.frozen, "又按不动了")
	await t.f(5)
	main.load_area("sand", "面铺门口")
	await t.f(5)
	t.ok(not p.frozen and not main.flag("test_door"), "换地方以后人动不了")

# ---------------------------------------------------------------- 存档文件
func _disk() -> void:
	var put := func(s: String) -> void:
		var f := FileAccess.open(DISK, FileAccess.WRITE)
		f.store_string(s)
		f.close()
	put.call('{"version": 1, "opened": ["a"], "以后的": {"钱": 5}}')
	t.ok(SAVE.write({"opened": ["a", "b"]}, DISK) and SAVE.read(DISK).opened == ["a", "b"] and SAVE.read(DISK)["以后的"]["钱"] == 5, "存的时候把别的东西弄丢了")
	put.call('{"version": 9, "opened": ["a"]}')
	t.ok(SAVE.read(DISK).is_empty() and not SAVE.write({"opened": []}, DISK) and FileAccess.get_file_as_string(DISK).contains("9"), "新版本的档被旧版本盖掉了")
	put.call('{"version": 1, "open')
	t.ok(SAVE.read(DISK).is_empty() and SAVE.write({"opened": ["c"]}, DISK) and SAVE.read(DISK).opened == ["c"] and FileAccess.file_exists(DISK + ".坏的"), "坏档没处理好")
