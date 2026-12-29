extends Node2D
## 鼓楼上的鼓。整条集市街听得见，越近越响，进了屋、下到棚子里变闷。早上、下午、傍晚敲，晌午他睡觉，看 world.json 里敲鼓的哪几段有 drum。
## 一回三下，头两下轻，第三下重。拍子跟着敲鼓的手：他在场就读他的动作；他还没上场，这里照同样的长短接着数。
## 老瘪的铃（junk_bell.gd）踩的就是这个拍子，读 beat。
## 每一下敞亮的、闷的两份一起放，只改谁响谁轻，所以敲到一半走进棚子也是慢慢变过去的。声音是 tools/drum_sfx.py 合成的。
## main.gd 的 load_area() 里建，没有鼓楼的地图自己走掉。

const HITS := [0.3, 0.8, 1.4]            # 敲鼓的 drum 那套动作，槌子落在第几秒
const DRUM := 2.5                        # 那套动作一共多久
const ROUND := 8.5                       # 加上歇的六秒
const WHO := "sand_drummer"
const GAP := 2.2                         # 叫他敲的，一下和一下隔多久。他慢，她够得着一下松一道绳
const PARK := 5.0                        # 站着没敲的时候拍子停在这儿，离哪一下都远
const NEAR := 160.0                      # 这么近就是最响
const FAR := 3300.0                      # 这么远刚好听不见。整条集市都在里头
const LOUD := -2.0
const FAINT := -21.0
const ROOF := 520.0                      # 街面底下，镇坐标：隔着桥，先闷一点
const NAMES := ["轻", "轻_闷", "重", "重_闷"]

var area: Node2D
var main: Node
var beat := DRUM
var at := Vector2.INF                    # 鼓在哪，这一段不敲就是 INF
var stand := Vector2.INF                 # 晌午被叫起来，站到鼓边上了（noodle.gd）。没人叫是 INF
var single := false                      # 这一帧按一下一下的慢拍走，末拍也算
var _call := {}                          # 叫他敲的：{n 几下, t 离头一下几秒，负的 = 还没到}
var _voices: Array[AudioStreamPlayer] = []
var _level := 0.0                        # 听得见几成，慢慢走，换地方也不跳
var _damp := 0.0                         # 闷了几成
var _early := 0.0                        # 声音送出去要多久，提前这么多放，才跟手落在一起

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.stream == null or main.people.corner("sand_ji_s3") == Vector2.INF:
		queue_free()
		return
	name = "鼓声"
	process_physics_priority = -4        # 比老瘪的铃先数
	if DisplayServer.get_name() == "headless": return
	for n: String in NAMES:
		if not ResourceLoader.exists("res://planets/audio/sfx/drum_%s.wav" % n): return
	_early = clampf(AudioServer.get_output_latency(), 0.0, 0.12)
	for n: String in NAMES:
		var a := AudioStreamPlayer.new()
		a.stream = load("res://planets/audio/sfx/drum_%s.wav" % n)
		a.max_polyphony = 3              # 上一下的尾音还在，不掐掉
		a.volume_db = -80.0
		main.add_child(a)                # 挂在外头：换地图的时候尾音慢慢收，不跟着地图一起断
		_voices.append(a)

func _exit_tree() -> void:
	for a: AudioStreamPlayer in _voices:
		if not is_instance_valid(a) or not a.is_inside_tree(): continue
		var tw := a.create_tween()
		tw.tween_property(a, "volume_db", -60.0, 0.5)
		tw.tween_callback(a.queue_free)
	_voices.clear()

## 叫他敲 n 下。照三下里头一下那个拍子走，铃铛踩的还是 beat
func call_out(n: int) -> void:
	_call = {"n": n, "t": -1.2}

func calling() -> bool:
	return not _call.is_empty()

## 离下一下还有几秒。没在叫就是 INF
func due() -> float:
	if _call.is_empty(): return INF
	var left := ceilf(maxf(float(_call.t), 0.0) / GAP) * GAP - float(_call.t)
	return left if float(_call.t) <= GAP * (int(_call.n) - 1) else INF

func _drummer() -> Node2D:
	for n in main.residents:             # 不写类型：里头可能有刚收走的
		if is_instance_valid(n) and not n.is_queued_for_deletion() and str(n.spec.who) == WHO and str(n.spec.get("act", "")) == "drum": return n
	return null

## 鼓在哪。看场上排了谁，不看时段：天变了他还在眼前敲着的，等他走了鼓才停（day.gd）
func _where() -> void:
	at = Vector2.INF
	for c: Dictionary in main.people.cast:
		if str(c.spec.who) == WHO and str(c.spec.get("act", "")) == "drum": at = Vector2(float(c.spec.at), float(c.spec.get("y", 0.0)) - 33.0)

func _physics_process(dt: float) -> void:
	_where()
	if at == Vector2.INF: at = stand
	var was := beat
	var d := _drummer()
	var last := false                    # 叫他敲三下，末一下重
	single = calling()
	if single:
		_call.t += dt
		var i := clampi(ceili((float(_call.t) - 0.4) / GAP), 0, int(_call.n) - 1)
		beat = fposmod(HITS[0] + float(_call.t) - i * GAP, ROUND)
		last = i > 0 and i == int(_call.n) - 1
		if float(_call.t) > (int(_call.n) - 1) * GAP + 0.4: _call = {}
	elif stand != Vector2.INF and d == null: beat = PARK
	elif d != null: beat = fposmod(float(d._st) + (0.0 if d.step == d.ACT else DRUM), ROUND)
	else: beat = fposmod(beat + dt, ROUND)
	_mix(dt)
	var gone := fposmod(beat - was, ROUND)
	if gone > 0.2 or at == Vector2.INF or _voices.is_empty(): return      # 他刚上场、刚下场，对一下拍子，这一帧不算
	for i in HITS.size():
		var to := fposmod(float(HITS[i]) - _early - was, ROUND)
		if to > 0.0 and to <= gone and _level > 0.0:
			for k: int in ([2, 3] if last or i == HITS.size() - 1 else [0, 1]): _voices[k].play()

## 离多远、隔着什么，算出两份各多响
func _mix(dt: float) -> void:
	if _voices.is_empty(): return
	var me: Vector2 = main.player.position
	var home: Vector2 = area.book.home_at
	var far := me.distance_to(at) if at != Vector2.INF else FAR
	var u := clampf((far - NEAR) / (FAR - NEAR), 0.0, 1.0)
	var to := db_to_linear(lerpf(LOUD, FAINT, sqrt(u))) * (1.0 - smoothstep(0.8, 1.0, u)) if at != Vector2.INF else 0.0
	to *= smoothstep(-700.0, -500.0, me.y - home.y)                       # 暗渠、凉沟另在一处，听不见
	var shut := 0.0
	if area.town: for h: Dictionary in area.town.houses.values(): shut = maxf(shut, float(h.dim))      # 屋里压暗了几成，声音就闷了几成
	shut = maxf(shut, 0.35 * smoothstep(0.0, 200.0, me.y - home.y - ROOF))
	if main.air: to *= 1.0 - 0.7 * float(main.air.press)
	_level = move_toward(_level, to, dt * 1.2)
	_damp = move_toward(_damp, shut, dt * 2.5)
	var clear := cos(_damp * PI / 2.0)
	var dull := sin(_damp * PI / 2.0) * (1.0 + 0.9 * _damp)               # 棚里要踩着它拿铃，闷归闷，得听得清
	for i in 4: _voices[i].volume_db = linear_to_db(maxf(_level * (dull if i % 2 else clear), 0.0001))
