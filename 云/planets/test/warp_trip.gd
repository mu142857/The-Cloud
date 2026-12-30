extends SceneTree
## 真的走一趟：晒场的折跃机按 E 去折跃站、回来、再去一次。跑法（一定要换 HOME，不然写到作者的档上）：
##   HOME=/tmp/warp_home tools/gt_headless.sh 400 /tmp/warp_trip.log --script res://planets/test/warp_trip.gd
const TOWN := "res://planets/scenes/sand_town.tscn"
const SAVE := preload("res://planets/scripts/save.gd")
var fails := 0

func ok(good: bool, what: String) -> void:
	if not good: fails += 1
	print(("对  " if good else "错  WARP FAIL ") + what)

func _initialize() -> void:
	if not OS.get_user_data_dir().begins_with("/tmp/") and not OS.get_user_data_dir().begins_with("/private/tmp/"):
		printerr("WARP FAIL 存档没隔开：" + OS.get_user_data_dir())
		quit(1)
		return
	run.call_deferred()

func f(n := 1) -> void:
	for i in n: await physics_frame

func until(what: Callable, secs: float) -> bool:
	for i in int(secs * 60.0):
		if what.call(): return true
		await f()
	return bool(what.call())

func here() -> String:
	return current_scene.scene_file_path if current_scene else ""

func machine() -> Node:
	return current_scene.area.get_node_or_null("折跃机") if here() == TOWN and current_scene.area else null

func stand(m: Node, dx: float) -> void:
	var p: CharacterBody2D = current_scene.player
	p.place(m._at + Vector2(dx, -1))
	current_scene.snap_cam()
	p.sim_on = true
	p.sim = {}
	await f(30)

func press(key: String) -> void:
	current_scene.player.sim = {key: true}
	await f(3)
	if here() == TOWN: current_scene.player.sim = {}

## 站到跟前按 E，等换到折跃站。返回走之前的包和钱
func go(tag: String) -> Dictionary:
	var main: Node = current_scene
	var m := machine()
	await stand(m, 12.0)
	ok(m.near() and m.hints().size() == 1, tag + "：站到跟前有提示 " + str(m.hints()))
	var was: Dictionary = JSON.parse_string(JSON.stringify(main.eco.to_save()))
	await press("interact")
	ok(main.busy and main.player.frozen, tag + "：按 E 开始走进去")
	var got: bool = await until(func(): return here() == "res://planets/scenes/oscar_terminal.tscn", 12.0)
	ok(got, tag + "：到了折跃站 " + here())
	await f(30)
	ok(not has_meta(&"oscar_terminal_entry"), tag + "：那头读过标记了")
	var disk := SAVE.read()
	ok(disk.get("economy") == was, tag + "：存档里的包和钱就是走之前的")
	return disk

func back(tag: String, disk: Dictionary) -> void:
	await f(60)
	set_meta(&"sand_from_oscar", true)
	change_scene_to_file(TOWN)
	ok(await until(func(): return machine() != null, 20.0), tag + "：回到砂岩星")
	var main: Node = current_scene
	var m := machine()
	ok(not has_meta(&"sand_from_oscar"), tag + "：标记删了")
	await f(2)
	ok(main.busy and not main.player.visible, tag + "：人还在光里")
	ok(await until(func(): return m.state == "", 8.0), tag + "：走出来了")
	await f(20)
	var p: CharacterBody2D = main.player
	var off: Vector2 = p.feet() - m._at
	ok(off.x > 10.0 and off.x < 30.0 and absf(off.y) < 4.0 and p.state == "ground", tag + "：落在机器前 %s %s" % [off, p.state])
	ok(p.visible and not p.frozen and not main.busy and p.lead == 0 and main.fade.modulate.a == 0.0, tag + "：手还给玩家了")
	ok(JSON.parse_string(JSON.stringify(main.eco.to_save())) == disk.economy, tag + "：包和钱没变")
	ok(int(main.memory.day) == int(disk.get("day", -1)) and int(main.memory.slept) == int(disk.get("slept", 0)), tag + "：时段照存档 %s" % main.light_part())

func run() -> void:
	# 平常开局：没有标记，落在飞船边
	change_scene_to_file(TOWN)
	ok(await until(func(): return machine() != null, 30.0), "晒场有折跃机")
	await f(30)
	var main: Node = current_scene
	var m := machine()
	ok(m.state == "" and main.player.position.distance_to(m._at) > 400.0, "平常开局不在折跃机这儿 %s" % main.player.position)
	print("机器在 ", m._at, " 地面 ", main.area.floor_y(m._at.x, m._at.y - 20.0, 60.0))
	ok(absf(main.area.floor_y(m._at.x, m._at.y - 20.0, 60.0) - m._at.y) <= 1.0, "底座在地面上")
	# 端着面、变着身、站远了：没有提示，按 E 没事
	await stand(m, 40.0)
	ok(not m.near(), "站远了不出提示")
	await stand(m, 5.0)
	var bowl: Node = main.area.get_node("一碗热面")
	bowl.mem["sec"] = 0.0
	await f(3)
	ok(main.player.brim and not m.near(), "端着面不出提示")
	await press("interact")
	ok(m.state == "" and main.player.brim and bowl.holding(), "端着面按 E 没反应，面还在")
	bowl.mem.erase("sec")
	await f(3)
	var guards: Array = main.patrols.filter(func(o): return is_instance_valid(o))
	print("这一带的看守、警察 ", guards.size())
	ok(m.near(), "没人追的时候有提示")
	if not guards.is_empty():
		var was_state: int = guards[0].state
		guards[0].state = guards[0].CHASING
		ok(not m.near(), "有人在追不出提示")
		guards[0].state = was_state
	main.busy = true
	ok(not m.near(), "忙着的时候不出提示")
	main.busy = false
	main.player.carried = true
	ok(not m.near(), "被拎着不出提示")
	main.player.carried = false
	main.player.place(m._at + Vector2(5, -1))
	await f(20)
	# 那边打不开：退回来，人原样
	m.there = "res://planets/scenes/没有这张.tscn"
	var was: Vector2 = main.player.position
	await press("interact")
	ok(m.state != "", "打不开的那次也起动了")
	ok(await until(func(): return m.state == "", 10.0), "打不开就退回来")
	ok(here() == TOWN and main.player.visible and not main.busy and not main.player.frozen and main.player.position.distance_to(was) < 20.0 and not has_meta(&"oscar_terminal_entry"), "人留在原地，标记没写")
	m.there = m.THERE
	# 换一份有包、有钱、睡过一觉、傍晚的档，重开一次再走
	main.eco.new_game("canyon", {"coin": 3, "clay_bowl": 1})
	main.memory["slept"] = 1
	main.memory["day"] = 3
	main.save_game()
	change_scene_to_file(TOWN)
	await f(5)
	await until(func(): return machine() != null, 20.0)
	await f(30)
	ok(current_scene.light_part() == "evening" and current_scene.eco.count("clay_bowl") == 1, "这份档是傍晚，包里有东西")
	ok(machine()._pic["灯"].visible, "傍晚壁灯亮着")
	var disk: Dictionary = await go("第一趟")
	await back("第一趟回来", disk)
	disk = await go("第二趟")
	await back("第二趟回来", disk)
	print("WARP 完 错 %d" % fails)
	quit(1 if fails else 0)
