extends RefCounted
## 堵着的九处自测：--towntest=locks --newlook --locks --planet=sand
## 每一处：一开始走不过去；从堵着的那头按，东西晃一下、不通；从另一头按，人定住、动作放完才通；通了以后还在、不能再按；吊桥和沟底梯交还给 hang.gd；退出再进来还是通的。

const DISK := "user://locks_test_save.json"
var t: Node
var main: Node
var p: CharacterBody2D

func run(test: Node) -> void:
	t = test
	main = t.main
	p = main.player
	t.ok(main.newlook and "--locks" in OS.get_cmdline_user_args(), "这一份要加 --newlook --locks")
	if FileAccess.file_exists(DISK): DirAccess.remove_absolute(DISK)
	main.save_to = DISK
	var a: Node2D = main.area
	var all: Array = a.opens.list.filter(func(x): return x.reel != null)
	t.ok(all.size() == 9, "堵着的该有九处，是 %d 处" % all.size())
	for x in all: await _one(a, x)
	# 退出再进来：只从存档读
	main.flags.clear()
	main.memory.opened = []
	main.load_save()
	main.load_area("sand", "面铺门口")
	a = main.area
	t.town = a.town
	await t.f(30)
	for x in a.opens.list:
		if x.reel == null: continue
		t.ok(main.flag(x.flag), "%s 存档里没有" % x.flag)
		_stand(a, x.pos)
		await t.f(20)
		t.ok(x.reel.ready() and x.reel.state == "open" and _open(a, x.flag), "%s 再进来又堵上了" % x.flag)
	main.save_to = ""
	DirAccess.remove_absolute(DISK)

func _stand(a: Node2D, at: Vector2) -> void:
	p.sim = {}
	p.place(at + Vector2(0, -1))
	main.snap_cam()

func _open(a: Node2D, flag: String) -> bool:
	return a.book.paths.any(func(q): return str(q.get("requires", "")) == flag) and main.allowed(flag)

func _hung(a: Node2D, x: Dictionary) -> bool:
	return a.gou.hang.things.any(func(h): return str(h.d.name) == str(x.spec.hang))

func _one(a: Node2D, x: Dictionary) -> void:
	var n: String = x.flag
	t.ok(not _open(a, n), n + " 一开始就是通的")
	_stand(a, x.other)
	await t.f(20)
	t.ok(x.reel.ready(), n + " 图没读进来")
	if not x.reel.ready(): return
	if x.spec.has("hang"): t.ok(not _hung(a, x), n + " 堵着的时候 hang.gd 还画着它")
	t.ok(a.action_near(p.position) == x and not a.opens.press(x) and x.reel.state == "no" and not p.frozen, n + " 从堵着的那头按没反应，或者打开了")
	await t.f(int(x.reel.long("no") * 60.0) + 10)
	t.ok(x.reel.state == "shut" and not main.flag(n), n + " 晃完没回到原样")
	_stand(a, x.pos)
	await t.f(20)
	var cam: Vector2 = main.cam_pos
	t.ok(a.action_near(p.position) == x and a.opens.press(x) and p.frozen and not a.opens.press(x), n + " 按了没反应，或者能连按")
	var far := 0.0
	for i in int(x.reel.long("go") * 60.0) - 20:
		await t.f(1)
		far = maxf(far, main.cam_pos.distance_to(cam))
	t.ok(not main.flag(n) and p.frozen, n + " 没放完就通了")
	if x.spec.has("look"): t.ok(far > 20.0, n + " 镜头没过去看")
	await t.f(60)
	t.ok(main.flag(n) and not p.frozen and _open(a, n) and x.reel.state == "open", n + " 放完了没通")
	if x.spec.has("hang"): t.ok(_hung(a, x), n + " 没交还给 hang.gd")
	await t.f(80)
	t.ok(main.cam_pos.distance_to(cam) < 3.0, n + " 镜头没回来，差 %.0f" % main.cam_pos.distance_to(cam))
	t.ok(a.action_near(p.position) != x, n + " 打通了还能再按")
