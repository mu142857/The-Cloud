extends "res://planets/scripts/oscar_hero.gd"
## 折跃站里的主角：走路照旧，多了正面和背影（进出电梯用），多了往下沉一沉。
## 正面是 hero.png 第 19 行；背影是 tools/oscar_terminal/export.py 照正面推出来的，大衣和律师袍各一张。
enum { SIDE, FRONT, BACK }
const FACE := preload("res://planets/art/hero/hero.png")
const ART := "res://planets/art/oscar/terminal/"
const HALL := preload("res://planets/scripts/oscar_hall.gd")

var view := SIDE
var ground := 240.0                    # 脚踩在哪一行
var sag := 0                           # 电梯一动，身子往下沉几格
var march := false                     # 正着、背着走那几步：人没有横着挪，手脚照走路动
var _backs := {}
var _shade: Sprite2D


func _init() -> void:
	solid_fn = func(p: Vector2) -> bool: return p.y >= ground


## 影子落在身后的板墙上，不落到地上。
func shade(on: bool, side := 1.0) -> void:
	if _shade == null:
		_shade = Sprite2D.new()
		_shade.texture = _vp.get_texture()
		_shade.centered = false
		_shade.modulate = Color(0.03, 0.02, 0.01, 0.36)
		_shade.region_enabled = true
		_shade.region_rect = Rect2(0, 0, CW, CO.y - 7)
		add_child(_shade)
		move_child(_shade, _view.get_index())
	_shade.visible = on
	_shade.position = Vector2(5.0 * side, 5.0) - Vector2(CO)


## 往里、往外走一步：在画面上只是脚高了几格，整个人一起挪，触手不重新找地方。
func rise(y: float) -> void:
	var d := y - ground
	ground = y
	_y += d
	_goal_y += d
	for l in legs:
		l.tip.y += d
		l.from.y += d
		l.probe.y += d
		l.goal.y += d
		for i in l.nodes.size():
			l.nodes[i].y += d
	_place_node()


## 直接放到某处。
func stand(x: float, y: float, face := 1) -> void:
	ground = y
	puppet = false
	carried = false
	dir = 0
	facing = face
	position = Vector2(x, y)
	place(position)


## 不在画面里的时候不走也不画。
func wake(on: bool) -> void:
	visible = on
	process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED


func _back() -> Texture2D:
	var name_ := "robe_back_" + ROBE.HOOD if ROBE.worn else "hero_back"
	if not _backs.has(name_):
		_backs[name_] = HALL.art(ART + name_ + ".png")
	return _backs[name_]


func _paint() -> void:
	var was := [facing, vel, _bob]
	_bob += sag
	if view != SIDE:
		facing = 1
	if march:
		vel = 30.0
		_walked += 44.0 * get_process_delta_time()
	super()
	facing = was[0]
	vel = was[1]
	_bob = was[2]
	if view == SIDE:
		return
	var top := 0 if view == BACK else 19 * TALL
	_spr.texture = _back() if view == BACK else ROBE.art("robe") if ROBE.worn else FACE
	if _spr.region_rect.size.y < TALL:
		_spr.position.y -= TALL - FRAME.y
	_spr.region_rect = Rect2(_spr.region_rect.position.x, top, FRAME.x, TALL)
	_coat.set_shader_parameter("belt", top + 45.0)
	_coat.set_shader_parameter("hem", top + (64.0 if ROBE.worn else 58.0))
