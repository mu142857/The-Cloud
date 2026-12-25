extends RefCounted
## 星际地图的数据和状态（2026-12-25）。不用 class_name（编辑器没重新扫描时 headless 认不出新类名）：
##   const STAR_MAP := preload("res://scripts/star_map.gd")
## 作者 12-25：「应该是一个星际地图……选择行星，在行星上面完成主线剧情，但是同时自身的选择会完全影响星球的未来，乃至于游戏的结局，
##   但是初始星球应该是固定的」。
## 数据在 data/star_map.json：有哪几颗星球、在哪条轨道上、降落进哪个场景、每颗能变成哪几种样子；start = 出发的星球。
## 状态全放在 StoryState.props 里（跟着存档和换章走，不另开一份）：
##   star_at            现在飞船停在哪颗星球旁边（没有 = data 里的 start）
##   planet_<id>        这颗星球现在是哪种样子（没有 = "default"）
##   StoryState 的 flag star_seen_<id>：去过这颗星球
##   fuel               燃料，和驾驶舱燃料表是同一个数（StoryState.fuel()）；还没有这个数的时候 = data 里 fuel.start
## 剧本里改星球的样子：{"do": "planet", "id": "forest", "state": "worse"}（story_runner.gd）。
## 别的脚本：STAR_MAP.set_state("forest", "worse")、STAR_MAP.state("forest")、STAR_MAP.at()、STAR_MAP.arrive("river")。

const PATH := "res://data/star_map.json"

static var _data := {}


static func data() -> Dictionary:
	if _data.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		if d is Dictionary:
			_data = d
		else:
			push_error("星图数据读不出来：%s" % PATH)
			_data = {"start": "", "sun": [240, 124], "tilt": 0.42, "planets": []}
	return _data


static func planets() -> Array:
	return data().get("planets", [])


static func planet(id: String) -> Dictionary:
	for p in planets():
		if str(p.get("id", "")) == id:
			return p
	return {}


static func has_planet(id: String) -> bool:
	return not planet(id).is_empty()


## 星球在 480×270 画面里的位置（轨道半径 + 角度 → 压扁的椭圆上的一点）
static func pos(id: String) -> Vector2:
	var p := planet(id)
	var sun: Array = data().get("sun", [240, 124])
	var a := deg_to_rad(float(p.get("angle", 0)))
	var o := float(p.get("orbit", 0))
	return Vector2(float(sun[0]) + o * cos(a), float(sun[1]) + o * float(data().get("tilt", 0.42)) * sin(a)).round()


static func sun() -> Vector2:
	var s: Array = data().get("sun", [240, 124])
	return Vector2(float(s[0]), float(s[1]))


## 现在停在哪颗星球旁边
static func at() -> String:
	var a := str(StoryState.props.get("star_at", ""))
	return a if has_planet(a) else str(data().get("start", ""))


## 到了一颗星球：记下位置，标成去过
static func arrive(id: String) -> void:
	if not has_planet(id):
		return
	StoryState.set_prop("star_at", id)
	StoryState.set_flag("star_seen_" + id)


static func seen(id: String) -> bool:
	return StoryState.has("star_seen_" + id) or id == str(data().get("start", ""))


## 这颗星球现在是哪种样子（data 里没有这种样子就当 default）
static func state(id: String) -> String:
	var s := str(StoryState.props.get("planet_" + id, "default"))
	return s if (planet(id).get("states", {}) as Dictionary).has(s) else "default"


static func set_state(id: String, s: String) -> bool:
	var st: Dictionary = planet(id).get("states", {})
	if not st.has(s):
		push_warning("星球 %s 没有「%s」这种样子（有：%s）" % [id, s, ", ".join(st.keys())])
		return false
	StoryState.set_prop("planet_" + id, s)
	return true


## 这颗星球现在这种样子的一项设置：样子里写了就用样子里的，没写用星球自己的
static func field(id: String, key: String, fallback = null):
	var p := planet(id)
	var st: Dictionary = (p.get("states", {}) as Dictionary).get(state(id), {})
	if st.has(key):
		return st[key]
	return p.get(key, fallback)


static func row(id: String) -> int:
	return int(field(id, "row", 0))


static func name_of(id: String) -> String:
	return I18n.pick(field(id, "name", {"zh": id, "en": id}))


## 降落以后进哪个场景（"" = 不能降落）
static func land_scene(id: String) -> String:
	return str(field(id, "land", ""))


# ---------------------------------------------------------------- 燃料
## 作者 12-25：「这里引入燃料的机制，也就是说，你能够看到自己的剩余燃料值，但鼠标选中一个星球的时候，就能看到去那个星球会消耗多少的燃料」。
## 用的就是游戏里已有的那个燃料数（StoryState.props 的 fuel，驾驶舱里烧东西加的也是它），不另开一份。
static func _fuel_cfg() -> Dictionary:
	return data().get("fuel", {})


static func fuel_max() -> int:
	return int(_fuel_cfg().get("max", 100))


static func fuel() -> int:
	if StoryState.props.has("fuel"):
		return StoryState.fuel()
	return int(_fuel_cfg().get("start", fuel_max()))


## 直接写 props：StoryState.set_fuel 会把数夹在「这一段航程需要的量」以内，那是驾驶舱里一段飞行的规矩，星图上不适用
static func set_fuel(n: int) -> void:
	StoryState.set_prop("fuel", str(maxi(n, 0)))


## 从 a 飞到 b 要多少燃料：按轨道面里的真实距离（画面上压扁的那个方向要还原回去）
static func cost(a: String, b: String) -> int:
	if a == b or not has_planet(a) or not has_planet(b):
		return 0
	var pa := planet(a)
	var pb := planet(b)
	var va := Vector2.from_angle(deg_to_rad(float(pa.get("angle", 0)))) * float(pa.get("orbit", 0))
	var vb := Vector2.from_angle(deg_to_rad(float(pb.get("angle", 0)))) * float(pb.get("orbit", 0))
	var c := _fuel_cfg()
	var step := maxi(int(c.get("step", 5)), 1)
	var raw := va.distance_to(vb) / 100.0 * float(c.get("per_100", 25))
	return maxi(int(round(raw / step)) * step, int(c.get("min", step)))


static func can_afford(a: String, b: String) -> bool:
	return cost(a, b) <= fuel()
