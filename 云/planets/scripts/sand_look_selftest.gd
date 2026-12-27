extends Node
## 定调试走的自测：tools/gt_headless.sh 90 日志 -- 之类的 headless 跑法，脚本参数 --script res://planets/test/lighting.gd，后面加 -- --looktest
## 查：街上三屏来回走、进出棚子来回走、节点不增加、每层都盖满屏幕、镜头和人不抖、章鱼进出树影和船影、影子跟着走。

var main: Node2D
var bad := 0
var checks := 0

func check(ok: bool, why: String) -> void:
	checks += 1
	if ok: return
	bad += 1
	if bad < 30: print("FAIL ", why)

func _ready() -> void:
	main = get_parent()
	main.walker.sim_on = true
	run.call_deferred()

func frames(n: int, each := Callable()) -> void:
	for i in n:
		await get_tree().physics_frame
		covered()
		if each.is_valid(): each.call()

## 不露边：每一层取的那 480 列都在图里（沙尘是循环的，不用查）
func covered() -> void:
	for l in main.layers[main.way]:
		if l.kind == "沙尘": continue
		var s: int = l.mat.get_shader_parameter("scroll")
		check(s >= 0 and s + 480 <= l.w, "%s 露边：从 %d 取，图宽 %d" % [l.q["文件"], s, l.w])

func nodes() -> int:
	return int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))

## 一直往一边走，走到换了地方、又亮起来为止
func cross(dir: int, to: String, fast := false) -> void:
	main.walker.sim = {"right" if dir > 0 else "left": true, "run": fast}
	var most := 0.0
	var last: float = main.fade
	var full := false
	for i in 900:
		var was: String = main.way
		await get_tree().physics_frame
		covered()
		if main.way != was: full = main.fade > 0.95
		most = maxf(most, absf(main.fade - last))
		last = main.fade
		if main.way == to and main.fade <= 0.0: break
	main.walker.sim = {}
	check(main.way == to and main.fade <= 0.0, "没走进 " + to)
	check(full, "去%s的时候还没全黑就换了" % to)
	check(most < 0.1, "去%s一格变了 %.2f" % [to, most])
	for k in main._groups: check(main._groups[k].visible == (k == to), "%s 该不该看得见弄反了" % k)
	await frames(40)
	check(main.way == to and main.next == "", "刚进%s又被送回去了" % to)

## 走到 x，一路上看：人在屏幕上的位置一格最多挪一列，镜头不来回抖
func walk(x: float, fast := false) -> void:
	var dir := signf(x - main.walker.at.x)
	var seen := {"cam": main.cam, "f": main._cam_f, "sx": main.walker.position.x, "turn": 0, "far": 0.0}
	main.walker.sim = {"right" if dir > 0 else "left": true, "run": fast}
	for i in 900:
		await get_tree().physics_frame
		covered()
		var step: int = main.cam - int(seen.cam)
		if step * (main._cam_f - float(seen.f)) < 0.0: seen.turn += 1          # 该往东挪却往西缩了
		seen.far = maxf(seen.far, absf(step))
		check(absf(main.walker.position.x - seen.sx) <= 6.0, "人在屏幕上跳了 %.0f 列" % (main.walker.position.x - seen.sx))
		seen.cam = main.cam
		seen.f = main._cam_f
		seen.sx = main.walker.position.x
		if (main.walker.at.x - x) * dir >= 0.0 or main.walker.velocity.x == 0.0 and i > 5: break
	main.walker.sim = {}
	check(seen.turn == 0, "%s 走着的时候镜头往回缩了 %d 次" % [main.way, seen.turn])
	check(seen.far <= 5.0, "镜头一格挪了 %.0f 像素" % seen.far)
	check(absf(main.walker.at.x - x) < 12.0, "没走到 %.0f，停在 %.0f" % [x, main.walker.at.x])

func run() -> void:
	await frames(40)
	check(main.way == "外" and main.cam == 0 and main.walker.position.x == float(main.sets["外"]["站"]), "开头不是定调那一屏：cam %d 人 %.0f" % [main.cam, main.walker.position.x])
	var start := nodes()
	for lap in 3:
		await walk(-458.0, lap == 1)
		check(main.cam == -480, "走到最西，镜头没到头：%d" % main.cam)
		await walk(880.0, lap == 1)
		check(main.cam >= 478, "走到最东，镜头没到头：%d" % main.cam)
		await cross(1, "里", lap == 1)
		check(main.octo_mat.get_shader_parameter("inside") == true, "进了棚子还是外面的光")
		await walk(465.0)
		check(main.cam == 40, "棚子里走到头，镜头没到头：%d" % main.cam)
		await cross(-1, "外", lap == 1)
		check(main.octo_mat.get_shader_parameter("inside") == false, "出了棚子还是里面的光")
	# 跳一下：离地 40 多像素，落回原来的高度
	await walk(440.0)
	var hi := [0.0]
	var g: float = main._ground(main.walker.at.x)
	main.walker.sim = {"jump": true}
	await frames(60, func(): hi[0] = maxf(hi[0], g - main.walker.at.y))
	main.walker.sim = {}
	await frames(10)
	check(hi[0] > 40.0 and hi[0] < 56.0 and main.walker.state == "ground", "跳了 %.0f 像素" % hi[0])
	# 从东往西走过枯树和飞船：在空地晒着，到了后头有东西的地方暗下去，慢慢变
	var seen := {"tree": 0.0, "gap": 1.0, "ship": 0.0, "jump": 0.0, "last": main.dim}
	main.walker.sim = {"left": true}
	for i in 400:
		await get_tree().physics_frame
		var x: float = main.walker.at.x
		if x > 370.0 and x < 410.0: seen.tree = maxf(seen.tree, main.dim)
		if x > 290.0 and x < 330.0: seen.gap = minf(seen.gap, main.dim)
		if x > 130.0 and x < 230.0: seen.ship = maxf(seen.ship, main.dim)
		seen.jump = maxf(seen.jump, absf(main.dim - seen.last))
		seen.last = main.dim
		if x < 120.0: break
	main.walker.sim = {}
	print("LOOK 被挡住几成：树后 %.2f，空地 %.2f，船后 %.2f，一格最多变 %.3f" % [seen.tree, seen.gap, seen.ship, seen.jump])
	check(seen.tree > 0.25 and seen.gap < 0.1 and seen.ship > 0.4, "进出影子没变暗、变亮")
	check(seen.jump <= 0.06, "章鱼一下子变暗了 %.2f" % seen.jump)
	# 太阳几乎不动，天和太阳一起挪
	for l in main.layers["外"]:
		if l.q["文件"] == "sky.png": check(roundi(main.sun().x) + int(l.mat.get_shader_parameter("scroll")) == int(main.sets["外"]["光"]["太阳"][0]) + roundi(480 * float(l.q["速度"])), "太阳和天错开了")
	# 人从太阳底下走过去，影子尖从一侧转到另一侧，一格一格连着走（算法和 sand_look_ground.gdshader 同一条）
	var lean: Array = main.sets["外"]["光"]["影斜"]
	var tip := func() -> float:
		var rel: float = main.walker.position.x - main.sun().x
		return main.walker.position.x + 28.0 * float(lean[0]) * rel / (absf(rel) + float(lean[1]))
	for dir in [1, -1]:
		await walk(-200.0 if dir > 0 else 912.0 - 20.0)
		var track := {"last": INF, "most": 0.0, "lo": INF, "hi": -INF}
		main.walker.sim = {"right" if dir > 0 else "left": true}
		for i in 700:
			await get_tree().physics_frame
			if main.way != "外": break
			var t: float = tip.call()
			if track.last != INF: track.most = maxf(track.most, absf(t - track.last))
			track.last = t
			track.lo = minf(track.lo, main.walker.position.x - main.sun().x)
			track.hi = maxf(track.hi, main.walker.position.x - main.sun().x)
			if (dir > 0 and main.walker.at.x > 895.0) or (dir < 0 and main.walker.at.x < -300.0): break
		main.walker.sim = {}
		print("LOOK 走过太阳：人在太阳左 %.0f 到右 %.0f，影子尖一格最多挪 %.1f 像素" % [-track.lo, track.hi, track.most])
		check(track.lo < -60.0 and track.hi > 60.0, "没有从太阳一边走到另一边")
		check(track.most < 12.0, "影子跳了 %.1f 像素" % track.most)
	# 影子跟着人：地面收到的就是人现在的位置
	for l in main.layers["外"]:
		if l.kind == "地": check(l.mat.get_shader_parameter("octo_feet") == main.walker.position, "地上的影子没跟着人")
	var spots := {}
	for x in range(-60, 470, 4): spots[main.spot(x)] = true
	check(spots.size() == 3, "棚子里应该有光柱里、暗处、棚外三种")
	check(nodes() <= start, "节点多了：%d → %d" % [start, nodes()])
	print("LOOK 节点 %d → %d，外 %d 层，里 %d 层，一次只画一边" % [start, nodes(), main.layers["外"].size(), main.layers["里"].size()])
	print("SELFTEST %s checks=%d fails=%d" % ["PASS" if bad == 0 else "FAIL", checks, bad])
	get_tree().quit(0 if bad == 0 else 1)
