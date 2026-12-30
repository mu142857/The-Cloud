extends RefCounted
## 堵着的九处自测：--towntest=locks --newlook --locks --planet=sand
## 每一处：一开始走不过去；从堵着的那头按，东西晃一下、不通；从另一头按，人定住、动作放完才通；通了以后还在、不能再按；吊桥和沟底梯交还给 hang.gd；退出再进来还是通的。
## 坯垛搬一块又滑回去、塌土抽错两根、短井不等吼就放、深井盖着没有光，也在这里。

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
	var west: Dictionary = a.action_near(p.position)
	if x.flag == "top_bridge":
		# 西头现在能打结、叫葱爷放绳，优先于旧的反推交互。
		t.ok(west.get("boss") == x and (west.spec.has("tie") or west.spec.has("call")), n + " 桥头没有打结或叫放绳的交互")
	else:
		t.ok(west == x, n + " 走到另一头没有交互")
	t.ok(not a.opens.press(x) and x.reel.state == "no" and not p.frozen, n + " 从堵着的那头按没反应，或者打开了")
	await t.f(int(x.reel.long("no") * 60.0) + 10)
	t.ok(x.reel.state == "shut" and not main.flag(n), n + " 晃完没回到原样")
	_stand(a, x.pos)
	await t.f(20)
	await t.until(func(): return a.opens.peek().z == 0.0 and main.cam_pos.distance_to(main._cam_target()) < 0.5, 1.5)
	var cam: Vector2 = main.cam_pos
	if x.spec.has("need"): main.flags[str(x.spec.need)] = true      # 葱爷要先打了结才肯放，这儿当成打过了
	for y in a.opens.list: if y.spec.get("of", "") == n and not y.spec.has("tie") and not y.spec.has("call"): await _wrong(a, x, y)
	if x.spec.has("light"): t.ok(a.opens.lit(n) == 0.0, n + " 还盖着，底下就有光了")
	if x.spec.get("wait", "") == "roar":
		for i in 900: if main.people.law.roaring(): await t.f(1)
		t.ok(not a.opens.press(x) and x.reel.state == x.spec.early and not p.frozen, n + " 没等它吼也放下来了")
		await t.f(54)
		t.ok((p.position - a.origin).y > 90.0, n + " 试拉时镜头丢下了人")
		await t.f(int(x.reel.long(x.spec.early) * 60.0) - 44)
		t.ok(x.reel.state == "shut" and not main.flag(n), n + " 叫了一声以后没弹回去")
		# 临近吼声再试，回弹尚未结束也应该能抓住下一拍。
		for i in 900: if main.people.law.roaring(): await t.f(1)
		t.ok(x.vane.wind == 0.0, n + " 安静时布条还在飞")
		for i in 900:
			if main.people.law.roaring(): break
			if x.reel.state == "shut": a.opens.press(x)
			await t.f(1)
		await t.f(2)
		t.ok(x.vane.wind > 0.0, n + " 吼声没有带起布条")
		t.ok(main.people.law.roaring(), n + " 等了十五秒它也没吼")
	if n == "goods_stairs":
		var top: Vector2 = a.v(a.nodes[x.at])
		for dx in range(-5, 19):
			t.ok(a.action_near(top + Vector2(dx, 0)) == x, "大台阶顶偏 %d 格够不到绳子" % dx)
		# 从右边走到顶上停住，按游戏里的交互键，不能绕过附近机关的选择。
		p.sim = {"left": true}
		await t.f(13)
		p.sim = {}
		await t.f(42)
		cam = main.cam_pos
		t.ok(absf(p.position.x - top.x) < 5.0 and main._act_here() == x, "走到台阶顶没选中绳子")
		p.sim_on = false
		Input.action_press("interact")
		await t.f(2)
		Input.action_release("interact")
		p.sim_on = true
	else:
		t.ok(a.action_near(p.position) == x and a.opens.press(x), n + " 按了没反应")
	t.ok(p.frozen and not a.opens.press(x), n + " 没锁住人，或者能连按")
	var far := 0.0
	for i in int(x.reel.long("go") * 60.0) - 20:
		await t.f(1)
		far = maxf(far, main.cam_pos.distance_to(cam))
	t.ok(not main.flag(n) and p.frozen, n + " 没放完就通了")
	if x.spec.has("look"): t.ok(far > 20.0, n + " 镜头没过去看")
	await t.f(60)
	t.ok(main.flag(n) and not p.frozen and _open(a, n) and x.reel.state == "open", n + " 放完了没通")
	if x.spec.has("hang"): t.ok(_hung(a, x), n + " 没交还给 hang.gd")
	if x.spec.has("light"): t.ok(a.opens.lit(n) == 1.0, n + " 推开了底下还是黑的")
	await t.f(80)
	t.ok(main.cam_pos.distance_to(cam) < 3.0, n + " 镜头没回来，差 %.0f" % main.cam_pos.distance_to(cam))
	t.ok(a.action_near(p.position) != x, n + " 打通了还能再按")

## 旁边那几处能按的：按了有动静，路不通
func _wrong(a: Node2D, x: Dictionary, y: Dictionary) -> void:
	_stand(a, y.pos)
	await t.f(20)
	var n := "%s 旁边的「%s」" % [x.flag, y.kind]
	t.ok(a.action_near(p.position) == y, n + " 站在跟前按不到")
	t.ok(not a.opens.press(y) and not p.frozen, n + " 按一下就打通了")
	if y.spec.has("try"):
		t.ok(x.reel.state == y.spec["try"], n + " 没动静")
		await t.f(int(x.reel.long(y.spec["try"]) * 60.0) + 28)      # 晚 0.3 秒才动，等她先够到
	else:
		await t.f(78)
		t.ok(x.reel._side[y.spec.take].s == "gone" and a.action_near(p.position) != y, n + " 抽出来了还能再抽")
	t.ok(x.reel.state == "shut" and not main.flag(x.flag), n + " 弄完以后不是原样")
	_stand(a, x.pos)
	await t.f(20)
