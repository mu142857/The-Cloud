extends SceneTree
## 折跃站去别的星球，每颗真的走一趟：过去、落稳、走两步、折跃点退得回来、再真的回来。
## 一次跑一颗，都要换 HOME，不然写到作者的档上：
##   HOME=/tmp/far_home planets/tools/gt_headless.sh 90 /tmp/far_forest.log --script res://planets/test/far_trip.gd -- --planet=forest
## --planet= 后面写 forest river cloud snow fungal reed canyon；写 odd 是查去不了的和半路换场景的。
const FAR := "res://planets/scripts/oscar_terminal/far.gd"
const STATION := "res://planets/scenes/oscar_terminal.tscn"
const ENTRY := &"oscar_terminal_entry"
const SAND_BACK := &"sand_from_oscar"
var far_gd: GDScript
var fails := 0
var checks := 0
var heard := ""                       # 折跃站进树那一刻，标记写的是什么


func ok(good: bool, what: String) -> void:
	checks += 1
	if not good:
		fails += 1
	print(("对  " if good else "错  FAR FAIL ") + what)


func _initialize() -> void:
	var home := OS.get_user_data_dir()
	if not home.begins_with("/tmp/") and not home.begins_with("/private/tmp/"):
		printerr("FAR FAIL 存档没隔开：" + home)
		quit(1)
		return
	node_added.connect(func(n: Node) -> void:
		if n.scene_file_path == STATION:
			heard = str(get_meta(ENTRY, "")))
	run.call_deferred()


func f(n := 1) -> void:
	for i in n:
		await process_frame


func until(what: Callable, secs: float) -> bool:
	for i in int(secs * 60.0):
		if what.call():
			return true
		await f()
	return bool(what.call())


func here() -> String:
	return current_scene.scene_file_path if current_scene else ""


func far() -> Node:
	return root.get_node_or_null(NodePath(far_gd.NODE))


func extra() -> Array:
	return root.get_children().filter(func(n: Node) -> bool: return n != current_scene and n.name != &"DevWarp").map(func(n: Node) -> String: return str(n.name))


func disk() -> Array:
	return Array(DirAccess.get_files_at("user://"))


func key(code: Key, down := true) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = down
	Input.parse_input_event(e)


func tap(code: Key) -> void:
	key(code)
	await f(3)
	key(code, false)
	await f()


## 站着、踩着：脚底在地面那一行上，六条触手至少四条扒着地。
func stands(chen: Node2D) -> String:
	var line: float = roundf(chen.ground_fn.call(chen.position.x)) + 1.0
	if absf(chen.position.y - line) > 0.5:
		return "脚底 %.1f，地面 %.1f" % [chen.position.y, line]
	if chen.hero.carried:
		return "章鱼悬着"
	var held := 0
	for leg in chen.hero.legs:
		if absf(leg.tip.y - roundf(chen.ground_fn.call(leg.tip.x))) <= 3.0:
			held += 1
	return "" if held >= 4 else "只有 %d 条触手着地" % held


func run() -> void:
	far_gd = load(FAR)
	var planet := "forest"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--planet="):
			planet = arg.trim_prefix("--planet=")
	change_scene_to_file(STATION)
	ok(await until(func() -> bool: return here() == STATION, 20.0), "站里打得开")
	await f(60)
	match planet:
		"odd": await odd()
		"canyon": await canyon()
		_: await trip(planet)
	print("FAR 完 %s 查了 %d 处 错 %d" % [planet, checks, fails])
	quit(1 if fails else 0)


func trip(planet: String) -> void:
	var files := disk()
	var story := str(StoryState.to_dict()) + str(Inventory.owned)
	ok(far_gd.open(planet), "能去")
	ok(far_gd.go(self, planet), "go 成了")
	ok(await until(func() -> bool: return here() == far_gd.PLACES[planet].scene, 20.0), "换到 " + here())
	var one := far()
	ok(one != null, "折跃点挂上了")
	ok(await until(func() -> bool: return one.scene != null, 3.0) and one.state == "come" and one.veil.modulate.a > 0.9, "从白里亮出来")
	var chen: Node2D = current_scene.get_node("Chen")
	ok(await until(func() -> bool: return one.state == "", 4.0), "落稳了")
	await f(30)
	var bad := stands(chen)
	ok(bad == "", "主角站在地上 x=%d y=%d %s" % [chen.position.x, chen.position.y, bad])
	ok(chen.visible and chen.input_enabled and one.veil.modulate.a == 0.0, "手还给玩家了")
	var cam: Camera2D = current_scene.get_node("Camera")
	var seen: Vector2 = chen.position - cam.get_screen_center_position() + Vector2(240, 135)
	var gate: float = one._door.x - cam.get_screen_center_position().x + 240.0
	ok(seen.x > 40.0 and seen.x < 440.0 and seen.y > 150.0 and seen.y < 262.0, "主角在屏幕 %s" % seen)
	ok(gate > 40.0 and gate < 440.0, "折跃点在屏幕第 %d 列" % gate)
	ok(chen.position.distance_to(Vector2(one._door.x, chen.position.y)) > far_gd.NEAR and not one.tag.visible, "落地的地方不出提示")
	ok(not has_meta(ENTRY) and not has_meta(SAND_BACK), "过去以后没有留下标记")
	# 往右走两步，再走回来
	var from := chen.position.x
	Input.action_press("ui_right")
	var float_row := 0.0
	for i in 60:
		await f()
		float_row = maxf(float_row, absf(chen.position.y - roundf(chen.ground_fn.call(chen.position.x)) - 1.0))
	Input.action_release("ui_right")
	await f(40)
	ok(chen.position.x > from + 60.0 and float_row <= 4.0 and stands(chen) == "", "走了 %d 格，离地最多 %.0f 格 %s" % [chen.position.x - from, float_row, stands(chen)])
	await tap(KEY_E)
	ok(one.state == "", "站远了按 E 没反应")
	Input.action_press("ui_left")
	ok(await until(func() -> bool: return absf(chen.position.x - one._door.x) < 14.0, 5.0), "走回折跃点")
	Input.action_release("ui_left")
	await f(30)
	ok(one.near() and one.tag.visible, "走近出提示，离门洞 %d 格" % (chen.position.x - one._door.x))
	var was := I18n.lang
	for lang in ["en", "zh", "fr"]:
		I18n.lang = lang
		await f(2)
		var box: Rect2 = one.tag.get_rect()
		ok(box.position.x >= 0.0 and box.end.x <= 480.0 and box.end.y <= 270.0 and box.position.y > 200.0, "%s 提示「%s」%s" % [lang, one.tag.text, box])
	I18n.lang = was
	# 场景一圈一圈重来的：走出去两圈，机器跟过来
	if far_gd.PLACES[planet].has("loop"):
		var back := chen.position
		chen.position.x += 1920.0
		chen._snap()
		await f(3)
		ok(absf(one._door.x - chen.position.x) < 30.0, "走出去两圈，折跃点还在旁边")
		chen.position = back
		await f(3)
	else:
		Input.action_press("ui_left")
		chen.position.x = 40.0
		await f(90)
		Input.action_release("ui_left")
		await f(40)
		ok(chen.position.x >= 24.0 and stands(chen) == "", "左边走不出去 x=%d %s" % [chen.position.x, stands(chen)])
		chen.position.x = one._door.x + 10.0
		chen._snap()
		await f(40)
	# 站里打不开：退回来
	one.there = "res://planets/scenes/没有这张.tscn"
	await tap(KEY_E)
	ok(one.state == "walk" or one.state == "melt", "按 E 动起来了")
	ok(await until(func() -> bool: return one.state == "", 6.0), "打不开就退回来")
	await f(20)
	ok(chen.visible and chen.input_enabled and not has_meta(ENTRY) and stands(chen) == "" and one.veil.modulate.a == 0.0, "人留在门洞里，标记没写 " + stands(chen))
	one.there = STATION
	# 散着的时候按空格，人不许被带走
	heard = ""
	await tap(KEY_E)
	await until(func() -> bool: return one.state == "melt", 3.0)
	var spot := chen.position
	Input.action_press("ui_accept")
	await f(10)
	Input.action_release("ui_accept")
	ok(chen.position == spot and absf(spot.x - one._door.x) < 1.0, "站在门洞正中散，不被带走")
	ok(await until(func() -> bool: return here() == STATION, 12.0), "回到折跃站")
	ok(heard == "back:" + planet, "标记写的是「%s」" % heard)
	await f(30)
	ok(far() == null and extra().is_empty(), "挂的东西收干净了 %s" % [extra()])
	ok(not has_meta(SAND_BACK), "没有多余的标记")
	print("折跃站读过标记了没有：", not has_meta(ENTRY))
	ok(disk() == files, "没往存档文件夹写东西 %s" % [disk()])
	ok(str(StoryState.to_dict()) + str(Inventory.owned) == story, "正篇的进度、背包没动")


func canyon() -> void:
	ok(far_gd.open("canyon") and far_gd.go(self, "canyon"), "go 成了")
	ok(far() == null, "砂岩星不挂折跃点")
	ok(await until(func() -> bool: return here() == far_gd.PLACES.canyon.scene and current_scene.area != null, 40.0), "换到 " + here())
	var m: Node = current_scene.area.get_node_or_null("折跃机")
	ok(m != null and m.state != "", "从晒场折跃机里出来")
	ok(not has_meta(SAND_BACK), "标记被它读走了")
	ok(await until(func() -> bool: return m.state == "", 8.0), "走出来了")
	await f(20)
	var p: CharacterBody2D = current_scene.player
	var off: Vector2 = p.feet() - m._at
	ok(p.state == "ground" and off.x > 10.0 and off.x < 30.0 and absf(off.y) < 4.0 and p.visible and not p.frozen, "站在机器前 %s %s" % [off, p.state])
	ok(extra().is_empty(), "根节点上没留东西 %s" % [extra()])


func odd() -> void:
	for id in ["cat", "home", "", "没有这颗"]:
		ok(not far_gd.open(id) and not far_gd.go(self, id), "「%s」去不了" % id)
	await f(5)
	ok(here() == STATION and extra().is_empty() and not has_meta(ENTRY) and not has_meta(SAND_BACK), "去不了的什么都没留下")
	# 场景还没开好，又换去别处
	ok(far_gd.go(self, "forest"), "去森林")
	change_scene_to_file(STATION)
	ok(await until(func() -> bool: return here() == STATION, 20.0), "半路换回站里")
	await f(5)
	ok(far() == null and extra().is_empty(), "半路换走，挂的东西自己收了 %s" % [extra()])
	# 到了那边，从开发地图跳去别处
	ok(far_gd.go(self, "river"), "去河岸")
	await until(func() -> bool: return far() != null and far().state == "", 10.0)
	change_scene_to_file("res://scenes/snowfield_test.tscn")
	await until(func() -> bool: return here().ends_with("snowfield_test.tscn"), 10.0)
	await f(5)
	ok(far() == null and extra().is_empty(), "从那边跳走，也收了 %s" % [extra()])
	ok(current_scene.get_node_or_null("折跃机") == null, "直接进的场景里没有折跃点")
	ok(current_scene.get_node("Chen").position.x == 204.0, "直接进的还站在原来的地方")
	# 散到一半跳走
	ok(far_gd.go(self, "snow"), "去雪原")
	await until(func() -> bool: return far() != null and far().state == "", 10.0)
	var one := far()
	one.chen.position.x = one._door.x + 8.0
	one.chen._snap()
	await f(5)
	await tap(KEY_E)
	await until(func() -> bool: return one.state == "melt", 3.0)
	await f(20)
	change_scene_to_file("res://scenes/cloud_test.tscn")
	await until(func() -> bool: return here().ends_with("cloud_test.tscn"), 10.0)
	await f(5)
	ok(far() == null and extra().is_empty() and not has_meta(ENTRY), "散到一半跳走，标记没写，东西收了")
