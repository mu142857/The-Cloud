extends Sprite2D
## 客户。谁来由那一单的 CLIENT 定；每个动作几格、站在哪儿都在 office.json 里，100 毫秒一格。
## 走路那几段是照着每一步的位置单独打的光，所以走路的时候用第几格由走到哪儿决定。
const KIT := preload("res://planets/scripts/oscar_office/kit.gd")

var info: Dictionary
var act := "idle"
var clock := 0.0
var spot := 335.0                 # 身子正中在屋里哪儿
var once := false                 # 演完停在最后一格
var mood := 0                     # 第几种样子：idle / talk，idle0 / talk0，idle1 / talk1。鹈鹕的 0 是喉囊里还有东西
var going := false                # 正走着


func setup(who: String) -> void:
	info = KIT.data().people[who]
	centered = false
	texture = KIT.art(who)
	mood = 0
	going = false
	act = "idle"
	once = false
	region_enabled = true
	spot = float(info.seat)
	step(0.0)


func play(name: String, just_once := false) -> void:
	if act == name and once == just_once and not just_once:
		return
	act = name
	going = false
	once = just_once
	clock = 0.0
	step(0.0)


func length(name: String) -> float:
	return int(info.acts[name][1]) * 0.1


func rest() -> void:
	play("idle" + ["", "0", "1"][mood])


func talk() -> void:
	play("talk" + ["", "0", "1"][mood])


func path(route: String) -> Array:
	return info.paths[route] if info.has("paths") else info.walk


func step(delta: float) -> void:
	clock += delta
	var row: Array = info.acts[act]
	var n := int(row[1])
	var i := int(clock / 0.1)
	i = mini(i, n - 1) if once else i % n
	region_rect = KIT.cell(info, int(row[0]) + i)
	position = Vector2(roundf(spot) - int(info.foot[0]), 228 - int(info.foot[1]))


## 走到第几成。位置匀速走，脚一格一格换。route 是 office.json 里那位的 paths，进门那条叫 walk。
func stride(seconds: float, route := "walk") -> bool:
	var xs := path(route)
	var at := clampf(seconds / 0.1, 0.0, xs.size() - 1.0)
	var i := int(at)
	act = route
	going = true
	once = true
	clock = i * 0.1 + 0.05
	spot = float(info.seat) + lerpf(float(xs[i]), float(xs[mini(i + 1, xs.size() - 1)]), at - i)
	step(0.0)
	return at >= xs.size() - 1.0
