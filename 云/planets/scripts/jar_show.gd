extends Node2D
## 看懂能躲：牛西边并排立着两只罐子，西边那只是罐蟹。飞碟的灯扫过来，在它身上停一秒多，它一动不动，飞碟不理；掉头就去钩旁边甩尾巴的牛，提不动，松开，飞走了。罐子这才冒出眼睛，长出脚走掉，走一截又坐下，还是一只罐子。
## 只演一回（存档 saw_jar），不出字、不管她。她没看见、飞碟半路去抓人了，就等下一趟。law.gd 建，挂在区域底下，坐标是镇坐标。数 → data/jar_show.json。
## 罐蟹的 jar（缩着的一格）、out（长脚）、in（坐下）三个动作没到，就不建。

const DATA := "res://planets/data/jar_show.json"
const LOOK := preload("res://planets/scripts/patrol_look.gd")
const FEET := "res://planets/audio/sfx/crab_walk.wav"
enum { SIT, OX, WAIT, OUT, WALK, IN, DONE }

var law: Node
var main: Node
var area: Node2D
var spec: Dictionary
var home: Vector2 = Vector2.ZERO
var state: int = SIT
var x: float = 0.0

var _st: float = 0.0
var _drone: Node2D
var _seen: float = 0.0                 # 灯照着它、她看得见，攒了几秒
var _hooked: bool = false             # 她看见牛给钩起来了
var _cued: bool = false                # 这一回已经拨过飞碟了
var _due: bool = false                 # 演完了，等着叫飞碟早点回来
var _look: Node2D
var _feet: AudioStreamPlayer           # 碎脚步，走的时候才有
var _turned: int = 0                   # 她扭头看它之前脸朝哪边；0 = 还没看过
var _looked: float = -1.0              # 扭过去几秒了，-1 = 没在看

func build(l: Node) -> bool:
	law = l
	main = l.main
	area = main.area
	spec = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	if main.flag(str(spec.flag)) or main.flag(str(spec.gone)): return false
	_find()
	if _drone == null: return false
	var art: String = "res://planets/art/patrol/%s/%s" % [spec.who, spec.who]
	if not FileAccess.file_exists(art + ".json") or not ResourceLoader.exists(art + ".png"): return false
	_look = LOOK.new()
	add_child(_look)
	_look.load_who(str(spec.who))
	for a: String in ["jar", "out", "in", "walk"]: if not _look.book.anims.has(a): return false
	home = area.book.home_at
	x = float(spec.at)
	z_index = int(area.chen_z) - 1
	name = "JarShow"
	_play(0.0)
	return true

func _find() -> void:
	_drone = null
	for d: Variant in law.drones: if is_instance_valid(d) and not d.is_queued_for_deletion() and str(d.rule.id) == str(spec.drone): _drone = d

func _go(s: int) -> void:
	state = s
	_st = 0.0

func _physics_process(dt: float) -> void:
	_st += dt
	match state:
		SIT:
			if not is_instance_valid(_drone): _find()
			if _drone == null or main.flag(str(spec.gone)):          # 飞碟已经清掉了：没得演，看不见的时候收走
				if not _on_screen(-60.0): queue_free()
				return
			_cue()
			_watch(dt)
		OX:
			_mind_ox()
		WAIT:
			if main.busy or not _on_screen(0.0):                     # 她给飞碟抓走了、走开了：没看着，等下一趟重来
				_seen = 0.0
				_go(SIT)
			elif _st >= float(spec.wait):
				law.sfx("cup_set")
				_due = true
				_go(OUT)
		OUT:
			if _st >= _look.length("out"):
				if not main.busy and _on_screen(0.0): main.open_up(str(spec.flag))      # 没看见就不记，下回进来再演
				_go(WALK)
		WALK:
			x = move_toward(x, float(spec.to), float(spec.speed) * dt)
			_glance()
			if x <= float(spec.to): _go(IN)
		IN:
			if _st >= _look.length("in"):
				law.sfx("cup_set")
				_go(DONE)
		DONE:
			if not _on_screen(-60.0): queue_free()
	_hasten()
	_look_back(dt)
	_steps(dt)
	_play(dt)

## 她头一回走近：把飞碟这一趟拨到正好赶上。它和罐子都还在镜头外头才拨
func _cue() -> void:
	var her: float = main.player.feet().x - home.x
	if her < float(spec.cue) - 600.0: _cued = false
	if _cued or her < float(spec.cue) or her > x - 60.0 or absf(main.player.feet().y - home.y - float(spec.y)) > 80.0: return
	_cued = true
	if _on_screen(0.0) or _drone.state != _drone.FLY or _drone.seen > 0.0 or is_instance_valid(law.tether) and (law.tether.tied or law.tether._slip): return
	_drone.cue(x + float(_drone.rule.light_w) / 2.0, float(spec.sec), main.cam_pos.x + main.VIEW.x + 110.0)

## 演完了她往前走，飞碟在她前头不远、正往东飞：叫它掉头，不然她得在路口等它飞到头再回来，最久 15 秒。掉头它自己会先响铃。只叫一回
func _hasten() -> void:
	if not _due or not is_instance_valid(_drone) or _drone.state != _drone.FLY or main.busy: return
	var her: float = main.player.feet().x - home.x
	var gap: float = _drone.at.x - home.x - her
	if her > float(_drone.rule.to) - 100.0: _due = false
	if her < float(_drone.rule.from) - 60.0 or _drone.way < 0 or gap < 90.0 or gap > 330.0 or _drone._to_turn() < 2.5: return
	_due = false
	_drone.turn_back(main.player.feet().x)

func _watch(dt: float) -> void:
	var lit: bool = _drone.state == _drone.FLY and _drone._power > 0.9 and absf(_drone.at.x - home.x - x) < float(_drone.rule.light_w) / 2.0 + 6.0
	if lit:
		if _on_screen(24.0): _seen += dt
		return
	if _drone.state == _drone.FLY and _seen >= float(spec.seen) and _on_screen(24.0):
		_hooked = false
		return _go(OX if _has_ox() else WAIT)
	_seen = 0.0

## 牛还拴在那儿、图也到了
func _has_ox() -> bool:
	return is_instance_valid(law.tether) and not law.tether.gone and law.tether._pics.has("牛")

## 灯刚从罐子上走开，往东去钩牛。等它松了口、飞过去，罐子才动。她没看见牛被钩，这一趟不算，等下一趟
func _mind_ox() -> void:
	if not is_instance_valid(_drone) or _drone.state != _drone.FLY or main.busy or not _on_screen(0.0) or not _has_ox():
		_seen = 0.0
		return _go(SIT)
	var t: Node2D = law.tether
	var head: float = float(t.spec.ox[0]) + t._ox_hook().x
	if t._ox > 0.5 and home.x + head + 12.0 < main.cam_pos.x + main.VIEW.x: _hooked = true
	if _drone.at.x - home.x < head + float(spec.past): return
	_seen = 0.0
	_go(WAIT if _hooked else SIT)

## 它从她身后走到另一边了：她站着没事，脸就跟着转过去看一眼，再转回来，只转一次。她在走、在忙就不管
func _glance() -> void:
	var p: CharacterBody2D = main.player
	var off: float = home.x + x - p.position.x
	if _turned != 0 or absf(off) > 70.0 or absf(p.feet().y - _y()) > 40.0 or off * p.facing > 0.0 or absf(off) < 14.0: return
	if p.state != "ground" or p.frozen or p.locked or p.carried or p.duck or main.busy or absf(p.velocity.x) > 2.0 or p.look.disguised(): return
	_turned = p.facing
	_looked = 0.0
	p.facing = -_turned

## 看够了转回来。她自己动了、忙别的去了，就由她
func _look_back(dt: float) -> void:
	if _looked < 0.0: return
	_looked += dt
	var p: CharacterBody2D = main.player
	if p.state != "ground" or p.frozen or p.locked or p.carried or main.busy or absf(p.velocity.x) > 2.0 or p.facing == _turned: _looked = -1.0
	elif _looked >= float(spec.look):
		p.facing = _turned
		_looked = -1.0

## 走的时候一路碎响，离她越远越小；坐下就收
func _steps(dt: float) -> void:
	var far: float = Vector2(home.x + x, _y()).distance_to(main.player.feet())
	var to: float = db_to_linear(-6.0) * (1.0 - smoothstep(60.0, 320.0, far)) if state == WALK else 0.0
	if _feet == null:
		if to <= 0.0 or DisplayServer.get_name() == "headless" or not ResourceLoader.exists(FEET): return
		var s: AudioStreamWAV = load(FEET)
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = int(s.get_length() * s.mix_rate)
		_feet = AudioStreamPlayer.new()
		_feet.stream = s
		_feet.volume_db = -80.0
		add_child(_feet)
		_feet.play()
	_feet.volume_db = linear_to_db(maxf(move_toward(db_to_linear(_feet.volume_db), to, dt * 3.0), 0.0001))
	if state != WALK and _feet.volume_db <= -79.0:
		_feet.queue_free()
		_feet = null

## 罐子在不在镜头里，离边至少 inset
func _on_screen(inset: float) -> bool:
	return Rect2(main.cam_pos, main.VIEW).grow(-inset).has_point(home + Vector2(x, _y() - home.y - 20.0))

## 演的时候前景别挡着它：占的那一块（世界坐标），没在演就是空的。law.gd 的 keep_clear() 收走，stream.gd 问它要
func stage() -> Rect2:
	if state == DONE or state == SIT and not _cued or not _on_screen(-20.0): return Rect2()
	return Rect2(home.x + x - 16.0, _y() - 46.0, 32.0, 46.0)

func _y() -> float:
	return area.floor_y(home.x + x, home.y + float(spec.y), 30.0)

## 脚底下的影子，跟旁边那只真罐子一样压在正下方
func _draw() -> void:
	for i: int in 4: draw_rect(Rect2(-13.0 + absf(i - 1.0) * 2.0, i - 1.0, 28.0 - absf(i - 1.0) * 4.0, 1), Color(0.17, 0.07, 0.1, 0.8))

func _play(dt: float) -> void:
	position = Vector2(home.x + x, _y()).round()
	_look.play({SIT: "jar", OX: "jar", WAIT: "jar", OUT: "out", WALK: "walk", IN: "in", DONE: "jar"}[state], -1, dt)
	if main.air != null: main.air.dress(_look)
