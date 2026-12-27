extends "res://planets/scripts/drone.gd"
## 路线负责灯位和判定。沿用原飞碟的动画、投影和粒子，不在荒野运行镇里的执法、扣物与押送。
const TETHER := preload("res://planets/scripts/tether.gd")
const CABLE := preload("res://planets/art/newlook/tether/缆绳.png")
const POLE := preload("res://planets/art/newlook/tether/杆.png")
const ROUTE := preload("res://planets/scripts/wilds/route.gd")
var _route: ROUTE
var _post := Vector2.ZERO
var _unit := -1
var _probe := 0.0
var _returning := false
var _tied := false

func setup(host: Node2D) -> void:
	set_physics_process(false)
	set_process(false)
	main = host
	area = host.area
	_route = host.route
	rule = {"level":_route.zero.y+405.0, "warn":520.0, "light_top":28.0, "birds":[]}
	spec = JSON.parse_string(FileAccess.get_file_as_string(LOOKS))
	for k in spec["色"]: hue[k] = Color(str(spec["色"][k]))
	_build_visuals({})
	_cast.z_index = area.chen_z-2
	hide()

func land(x: float) -> float:
	return _route.below(x)

func roof(x: float) -> float:
	return _route.floor_at(x) if land(x)>_route.floor_at(x)+8 else 0.0

func _covered(p: Vector2) -> bool:
	return _route.covered(p)

func _draw_cast() -> void:
	if press <= 0.0 or _power <= 0.0: return
	var view := Rect2(area.origin, VIEW).grow(50.0)
	for n in [main.hero.get("_fake"), main.hero.get("_spr")]:
		if n is Sprite2D and n.is_visible_in_tree(): _throw(n, main.player.feet()+Vector2.DOWN, view)

func park() -> void:
	if is_instance_valid(_shook): _shook.offset.x = 0.0
	_shook = null
	_unit = -1
	hide()

func follow_lamp(q: Dictionary, lamp: Array, dt: float, lead: bool) -> void:
	var id := int(q.x) * 4 + int(lamp[6])
	var feet: Vector2 = main.player.feet()
	var small: bool = lamp[0] == "small"
	var fresh := _unit != id
	var prev := eye
	var aim: float = lamp[1]
	var returning: bool = lamp[5]
	var capture := smoothstep(0.0,0.32,1.15-main.death) if main.death > 0 and q.lock >= 1.0 and lead else 0.0
	if fresh:
		_unit = id
		_probe = 0.0
		_lean = 0.0
		_lean_v = 0.0
		_lag = 0.0
		_lag_v = 0.0
		_slow = 0.0
		_fast = false
		_glance = 0.0
		_aside = 0.0
		_sunk = -12.0
		press = 0.0
		ebb = 0.0
		_dips.clear()
		_tied = q.kind == "s"
		if _tied:
			var x: float = q.x + ROUTE.POST
			_post = Vector2(x,roundf(land(x))+1)
		var sc := Vector2.ONE * (0.62 if small else 1.0)
		for n: Node2D in [_wire,_eye,_hull,_chain,_claw]: n.scale = sc
		if lead: _dips.append(0.0)
	_clock = main.clock + float(lamp[6]) * 0.81
	way = 1 if returning else -1
	_power = 1.0 if lamp[4] else 0.0
	_low = lerpf(lamp[3],25.0,capture)
	seen = q.lock if lead else 0.0
	at = Vector2(lerpf(aim,feet.x,capture),_route.floor_at(aim)-lamp[2])
	if _tied and not fresh and _returning != returning:
		_lag_v += 75.0 * way
		_dips.append(0.0)
		look_back(feet-Vector2(0,18),0.85)
	_returning = returning
	var inspect: bool = _power > 0 and absf(feet.x-at.x) < 60 and (main.hero.disguised() or seen > 0)
	_probe = move_toward(_probe,1.0 if inspect else 0.0,dt*2.6)
	_heave(dt)
	eye = at + Vector2(_aside,_sunk+10*_probe-13*(1.0-_power)) * (smoothstep(0.0,0.7,q.time-ROUTE.DROP-ROUTE.GAP*lamp[6]) if small else 1.0)
	eye = eye.lerp(feet-Vector2(0,88),capture)
	var v := 0.0 if fresh else clampf((eye.x-prev.x)/dt,-165.0,165.0)
	_bank(v,dt)
	_lag_v += (-(_lag+v*0.11)*30.0-_lag_v*2.2)*dt
	_lag += _lag_v*dt
	_reach = maxf(49*_probe,50*capture)
	_swing = clampf(_lag*0.6 + 2*sin(_clock*5),-8,8)
	var power := weight(at.x-feet.x) * _power if lead else 0.0
	press = move_toward(press,power,dt*1.8) if lead else 0.0
	if not lead: _dips.clear()
	if lead:
		_shiver()
	else:
		_shook = null
	_render_patrol(dt,feet)
	queue_redraw()

func _draw() -> void:
	if not _tied or _face[0] < 0: return
	draw_texture(POLE,_post-Vector2(32,124))
	var wheel := _post-Vector2(11,112)
	var tail := _hull.position+Vector2(38,-8)+_tip_of(100,48)
	var slack := 1.0-smoothstep(25.0,242.0,tail.distance_to(wheel))
	var sag := 1.0+slack*(32.0+3.0*sin(_clock*2.3))
	TETHER.draw_rope(self,CABLE,tail,wheel,sag,2,slack*3.0*sin(_clock*1.7))
