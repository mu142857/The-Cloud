extends Node2D
## 星际地图的试玩（2026-12-25）：scenes/star_map_test.tscn，编辑器里打开按 F6。
## 方向键 / WASD 或鼠标挑星球，E / 空格 / 回车 / 点一下出发。到了以后进那颗星球的场景（data/star_map.json 的 land）。
## 1 / 2 / 3 = 把光标那颗星球换成 原样 / 变好 / 变坏 的样子（看「玩家的选择改变星球」那套状态）；F 把燃料加满；L 换语言；- / = 窗口大小；Esc 退出。
## 命令行（-- 后面）：
##   --lang=zh|en|fr     语言
##   --at=forest         飞船一开始停在哪颗（不给 = data 里的 start）
##   --state=home:worse,forest:better   开场就把这些星球换成这种样子
##   --fuel=60           开场的燃料（不给 = data 里 fuel.start）
##   --stay              到了以后不进场景，留在星图上接着挑（连着飞几颗）
##   --tour=forest,cloud,cat,river   自动按顺序挑（不能降落的那颗只会闷响一声），配 --stay 用
##   --film=目录 --secs=20   每 0.05 秒存一张图，录样片用；到时间退出
##   --check             自测：数据、图、每颗星球的状态都对得上就打印 STAR_MAP_OK 退出

const STAR_MAP := preload("res://scripts/star_map.gd")
const UI := preload("res://scripts/star_map_ui.gd")

var _ui: Control
var _stay := false
var _tour: Array = []
var _film := ""
var _secs := 20.0
var _t := 0.0
var _shot := 0
var _scale := 3
var _layer: CanvasLayer


func _ready() -> void:
	var check := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--lang="):
			I18n.lang = a.trim_prefix("--lang=")
		elif a.begins_with("--at="):
			StoryState.set_prop("star_at", a.trim_prefix("--at="))
		elif a.begins_with("--state="):
			for s in a.trim_prefix("--state=").split(","):
				STAR_MAP.set_state(s.get_slice(":", 0), s.get_slice(":", 1))
		elif a.begins_with("--fuel="):
			STAR_MAP.set_fuel(int(a.trim_prefix("--fuel=")))
		elif a == "--stay":
			_stay = true
		elif a.begins_with("--tour="):
			_tour = Array(a.trim_prefix("--tour=").split(","))
		elif a.begins_with("--film="):
			_film = a.trim_prefix("--film=")
		elif a.begins_with("--secs="):
			_secs = float(a.trim_prefix("--secs="))
		elif a == "--check":
			check = true
	if check:
		_check()
		return
	_layer = CanvasLayer.new()
	add_child(_layer)
	_open()


func _open() -> void:
	_ui = UI.new()
	_layer.add_child(_ui)
	_run()


func _run() -> void:
	while true:
		var opts := {"stay": _stay}
		if not _tour.is_empty():
			var next := str(_tour.pop_front())
			opts["auto"] = next
			if STAR_MAP.land_scene(next) == "" or not STAR_MAP.can_afford(STAR_MAP.at(), next):   # 巡回里夹一颗不能降落 / 燃料不够的：看它闷响一声，接着下一颗
				_ui.play(opts)
				await get_tree().create_timer(3.2).timeout
				_ui._auto = ""
				continue
		var id: String = await _ui.play(opts)
		print("STAR_MAP_PICK %s" % id)
		if not _stay:
			var scene := STAR_MAP.land_scene(id)
			if scene != "" and ResourceLoader.exists(scene):
				get_tree().change_scene_to_file(scene)
			return


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed and not event.echo) or _ui == null:
		return
	match event.keycode:
		KEY_1, KEY_2, KEY_3:
			var id: String = _ui._planets[_ui._sel]["id"]
			STAR_MAP.set_state(id, ["default", "better", "worse"][event.keycode - KEY_1])
			_ui._retext()
		KEY_F:
			STAR_MAP.set_fuel(STAR_MAP.fuel_max())
			_ui._retext()
		KEY_L:
			I18n.lang = I18n.LANGS[(I18n.LANGS.find(I18n.lang) + 1) % I18n.LANGS.size()]
			_ui._retext()
		KEY_MINUS, KEY_EQUAL:
			_scale = clampi(_scale + (1 if event.keycode == KEY_EQUAL else -1), 1, 6)
			get_window().size = Vector2i(480, 270) * _scale
		KEY_ESCAPE:
			get_tree().quit()


func _process(dt: float) -> void:
	if _film == "":
		return
	_t += dt
	if _t >= _shot * 0.05:
		get_viewport().get_texture().get_image().save_png("%s/%04d.png" % [_film, _shot])
		_shot += 1
	if _t >= _secs:
		get_tree().quit()


func _check() -> void:
	var bad := 0
	var d := STAR_MAP.data()
	if not STAR_MAP.has_planet(str(d.get("start", ""))):
		print("STAR_MAP_BAD start「%s」不是星球" % d.get("start", ""))
		bad += 1
	for p in STAR_MAP.planets():
		var id := str(p["id"])
		var tex_path := "res://art/star_map/planet_%s.png" % id
		if not ResourceLoader.exists(tex_path):
			print("STAR_MAP_BAD %s 没有图" % id)
			bad += 1
			continue
		var tex: Texture2D = load(tex_path)
		for s in (p.get("states", {}) as Dictionary):
			var r := int(p["states"][s].get("row", 0))
			if (r + 1) * 64 > tex.get_height():
				print("STAR_MAP_BAD %s 的样子 %s 要第 %d 行，图只有 %d 行" % [id, s, r, tex.get_height() / 64])
				bad += 1
			var land := str(p["states"][s].get("land", p.get("land", "")))
			if land != "" and not ResourceLoader.exists(land):
				print("STAR_MAP_BAD %s 降落的场景不存在：%s" % [id, land])
				bad += 1
		for lg in I18n.LANGS:
			if str((p.get("name", {}) as Dictionary).get(lg, "")) == "":
				print("STAR_MAP_BAD %s 没有 %s 的名字" % [id, lg])
				bad += 1
		var pos := STAR_MAP.pos(id)
		if pos.x < 20 or pos.x > 460 or pos.y < 16 or pos.y > 222:
			print("STAR_MAP_BAD %s 摆到画面外面了：%s" % [id, pos])
			bad += 1
	# 状态存取：换样子、到达、存档来回一遍
	StoryState.reset()
	var first := str(STAR_MAP.planets()[0]["id"])
	STAR_MAP.set_state(first, "worse")
	STAR_MAP.arrive(first)
	var saved := StoryState.to_dict()
	StoryState.reset()
	StoryState.from_dict(saved)
	if STAR_MAP.state(first) != "worse" or STAR_MAP.at() != first or not STAR_MAP.seen(first):
		print("STAR_MAP_BAD 状态存不回来")
		bad += 1
	# 燃料：飞一趟的消耗两个方向一样、是 step 的整倍数、从出发的星球至少去得了一颗
	var start := str(d.get("start", ""))
	var fc: Dictionary = d.get("fuel", {})
	var reach := 0
	for p in STAR_MAP.planets():
		var id2 := str(p["id"])
		if id2 == start:
			continue
		var c: int = STAR_MAP.cost(start, id2)
		if c != STAR_MAP.cost(id2, start) or c <= 0 or c % int(fc.get("step", 5)) != 0:
			print("STAR_MAP_BAD %s → %s 的燃料算得不对：%d" % [start, id2, c])
			bad += 1
		if c <= int(fc.get("start", 0)) and STAR_MAP.land_scene(id2) != "":
			reach += 1
	if reach == 0:
		print("STAR_MAP_BAD 一开始的燃料哪儿都去不了")
		bad += 1
	STAR_MAP.set_fuel(40)
	if STAR_MAP.fuel() != 40:
		print("STAR_MAP_BAD 燃料存不进去")
		bad += 1
	if STAR_MAP.set_state(first, "没有这种"):
		print("STAR_MAP_BAD 不存在的样子也设上了")
		bad += 1
	print("STAR_MAP_OK %d 颗" % STAR_MAP.planets().size() if bad == 0 else "STAR_MAP_FAIL %d" % bad)
	get_tree().quit(0 if bad == 0 else 1)
