extends SceneTree
## 各站台真上一次车，无窗口：从车门左边、右边最远还能按 E 的地方各上一回，看人是不是走到门正中、迈进车里，画面才暗。
## zsh planets/tools/gt_headless.sh 200 日志 -s res://planets/tools/oscar_board_check.gd -- --board_test
## 最后一行「BOARD 完，出错 0」，SCRIPT ERROR 是 0 才算过。
const TRAIN := "res://planets/scenes/oscar_metro.tscn"
## 站名 → [场景, 车门在哪, 去哪]。trial 是试坐的小站台。
const STOPS := {
	"visit": ["res://planets/scenes/oscar_visit.tscn", 312.0, "law"],
	"central": ["res://planets/scenes/oscar_central.tscn", 592.0, "visit"],
	"terminal": ["res://planets/scenes/oscar_terminal_platform.tscn", 592.0, "visit"],
	"trial": [TRAIN, 312.0, "visit"],
}

var fare: GDScript
var bad := 0


func _initialize() -> void:
	_all.call_deferred()


func _ok(yes: bool, words: String) -> void:
	if not yes:
		bad += 1
	print("BOARD ", "好  " if yes else "不对  ", words)


func _all() -> void:
	await process_frame
	fare = load("res://planets/scripts/oscar_metro/fare.gd")
	for id: String in STOPS:
		for side: int in [-1, 1]:
			await _one(id, side)
	print("BOARD 完，出错 %d" % bad)
	quit(1 if bad > 0 else 0)


func _one(id: String, side: int) -> void:
	var stop: Array = STOPS[id]
	fare.trip = {}
	change_scene_to_file(stop[0])
	for i in 8:
		await process_frame
	var here: Node = current_scene
	if id == "trial":
		for one: Node in here.get_children():
			if one.get_script() != null and one.get_script().resource_path.ends_with("trial.gd"):
				here = one
	var from: String = "central" if id == "trial" else id
	fare.ticket = {"from": from, "to": stop[2], "price": 0, "owed": false}
	var spot := func() -> String: return here._nearest(here.hero.position.x) if here.has_method("_nearest") else here._spot()
	var off := 70.0                                            # 从最远能按 E 的地方开始
	while off > 0.0:
		here.hero.stand(stop[1] + off * side, 218.0)
		if spot.call() == "train":
			break
		off -= 1.0
	for i in 20:
		await process_frame
	var begun: float = here.hero.position.x - stop[1]
	if here.has_method("_act"):
		here._act("train")
	else:
		here._interact("train")
	var wide := 0.0                                            # 脚抬起来以后，离门正中最远多少
	var last := 218.0
	var dark := 218.0                                          # 画面开始暗的时候脚在哪一行
	var layer := false
	var left := 12.0
	while left > 0.0 and is_instance_valid(here) and here.is_inside_tree() and fare.trip.is_empty():
		var hero: Node2D = here.hero
		last = hero.ground                                     # 脚踩的那一行。position.y 是身子，走路时上下起伏一格
		if last < 217.5:
			wide = maxf(wide, absf(hero.position.x - stop[1]))
		if here.veil.modulate.a > 0.02 and dark == 218.0:
			dark = last
		var car: Node = here._train if id == "terminal" else here.train
		layer = hero.get_index() == car.get_index() + 1
		await process_frame
		left -= root.get_process_delta_time()
	_ok(not fare.trip.is_empty(), "%s 从 %+.0f 格上车，走成了" % [id, begun])
	_ok(wide <= 2.0, "迈步的时候离门正中 %.0f 格" % wide)
	_ok(last == 198.0, "脚停在 %.0f 行（门槛 198）" % last)
	_ok(dark <= 206.0, "画面开始暗的时候脚在 %.0f 行" % dark)
	_ok(layer, "人排在车前面、站台上的人后面")
	for i in 6:
		await process_frame
	_ok(current_scene != null and current_scene.scene_file_path == TRAIN and current_scene.get("_riding") == true, "进了车厢")
