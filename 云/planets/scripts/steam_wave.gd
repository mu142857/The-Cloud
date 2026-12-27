extends Node
## 头一天进面铺：蒸姨停下来看她一眼，举着漏勺摇两下，还没好，接着捞。睡过一觉她才卖面（noodle.gd），那以后这里什么都不做。
## 走近一回摇一回，走开了再来才有下一回。不出字，不要按键。只用捞面那几格图。main.gd 的 load_area() 里建，没有面铺的地图自己走掉。

const WHO := "sand_zhengyi"
const HOUSE := "sand_huaishu/mian"
const NEAR := 72.0                        # 从门口就算：晌午她离门 66
const SHAKE := [[7, 4], [8, 1], [9, 1], [8, 1], [7, 2], [8, 1], [9, 1], [8, 1], [7, 3]]      # [图里第几格, 停几拍]，一拍 0.1 秒：漏勺举着，停一下，摇两下

var area: Node2D
var main: Node
var _done := false                        # 这一回进来摇过了
var _turned: Node2D                       # 为了看她转过身，摇完转回去

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.stream == null or area.town == null or not area.town.houses.has(HOUSE):
		queue_free()
		return
	name = "蒸姨摆手"

func _physics_process(_dt: float) -> void:
	if is_instance_valid(_turned) and _turned._jolt.is_empty():
		if not _turned.is_queued_for_deletion(): _turned.facing = int(_turned.spec.get("facing", 1))
		_turned = null
	if not area.town.inside(HOUSE):
		_done = false
		return
	if _done or int(main.memory.get("slept", 0)) > 0 or main.busy or main.player.look.disguised(): return
	if main.air != null and float(main.air.hush) >= 0.6: return
	for n: Variant in main.residents:                          # 里头可能有刚收走的，先看活不活
		if not is_instance_valid(n) or n.is_queued_for_deletion() or str(n.spec.who) != WHO or str(n.spec.get("house", "")) == "": continue
		var d: Vector2 = main.player.feet() - n.position
		if absf(d.x) > NEAR or absf(d.y) > 16.0 or not n.led.is_empty() or not n._jolt.is_empty() or n.ducking(): return
		_done = true
		if d.x * n.facing < 0.0 and absf(d.x) > 6.0:
			n.facing = -n.facing
			_turned = n
		n.startle(SHAKE, 0.0)
		return
