extends Node2D
## 岔渠底的罐口：磨亮的那只，贴上去能听见头顶上街坊说话。站到跟前按 E 听一句，字浮在罐口上方，不写是谁说的。
## 每来一次换一句，轮着来，轮到第几句进存档（memory.jar_talk）；没走开再按还是同一句，走出 AWAY 再回来算下一次。
## 字全在 data/world.json 的 words：hint_jar、jar_say_1～4，jar_say_2_gone 顶第二句（清掉大喝水的以后），jar_say_1_count、jar_say_3_bell 顶第一、三句（换地方的日子，day.gd 记的 count_day、bell_day）。
## 声音 tools/pipe_talk.py 合成的。两份都一直循环，只改大小：没凑上去时隐约一点嘟囔，凑上去半秒里变成说话声。
## main.gd 的 load_area() 里建，没有那块地的地图自己走掉。

const BLOCK := "sand_qu_x3"
const MOUTH := Vector2(3856, -1047)      # 罐口正中，镇坐标
const FEET := -1010.0
const REACH := 14.0                      # 往两边够这么远
const GATE := "wet_wall"                 # 闸板抬起来了（wet_gate.json）才能贴上去听：没抬起来的时候，那儿的 E 归闸板
const AWAY := 300.0
const HEAR := 120.0                      # 多远隐约听得见嘟囔
const LINES := ["jar_say_1", "jar_say_2", "jar_say_3", "jar_say_4"]
const PITCH := [0.94, 1.14, 1.05, 0.86]  # 四句不是同一个人说的
const SEC := 3.5
const FADE := 0.5
const WIDE := 300.0
const FONT := preload("res://fonts/PixelFont_ui.ttf")

var area: Node2D
var main: Node
var _now := -1                           # 这一回听的是第几句，-1 = 刚来
var _t := -1.0                           # 这一句说了几秒，-1 = 没在听
var _sec := SEC
var _show := 0.0
var _text := ""
var _board := Node2D.new()
var _talk: AudioStreamPlayer
var _murmur: AudioStreamPlayer
var _talk_k := 0.0
var _murmur_k := 0.0

func _ready() -> void:
	area = get_parent() as Node2D
	main = area.main
	if area.stream == null or main.people.corner(BLOCK) == Vector2.INF:
		_board.free()
		queue_free()
		return
	name = "罐口"
	position = area.book.home_at
	_board.draw.connect(_draw_text)
	main.ui.add_child(_board)
	_talk = _voice("pipe_talk")
	_murmur = _voice("pipe_murmur")

func _voice(n: String) -> AudioStreamPlayer:
	var path := "res://audio/sfx/%s.wav" % n
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(path): return null
	var s: AudioStreamWAV = (load(path) as AudioStreamWAV).duplicate()
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_end = int(s.get_length() * s.mix_rate)
	var a := AudioStreamPlayer.new()
	a.stream = s
	a.volume_db = -80.0
	main.add_child(a)                    # 挂在外头：换地图时慢慢收
	return a

func _exit_tree() -> void:
	if is_instance_valid(_board): _board.queue_free()
	for a: AudioStreamPlayer in [_talk, _murmur]:
		if not is_instance_valid(a) or not a.is_inside_tree(): continue
		var tw := a.create_tween()
		tw.tween_property(a, "volume_db", -60.0, 0.4)
		tw.tween_callback(a.queue_free)

func _by() -> bool:
	var p: CharacterBody2D = main.player
	var f: Vector2 = p.feet() - position
	return p.state == "ground" and main.flag(GATE) and not p.look.disguised() and f.x >= MOUTH.x - REACH and f.x <= MOUTH.x + REACH and absf(f.y - FEET) < 10.0

func near() -> bool:
	var p: CharacterBody2D = main.player
	return _t < 0.0 and not main.busy and not p.locked and not p.frozen and p.stun <= 0.0 and _by()

func hints() -> PackedStringArray:
	return PackedStringArray([main.word("hint_jar")]) if near() else PackedStringArray()

func _physics_process(dt: float) -> void:
	var far: float = (main.player.feet() - position).distance_to(MOUTH)
	if far > AWAY: _now = -1
	if near() and main.player.tapped("interact"): _listen()
	if _t >= 0.0:
		_t += dt
		if _t >= _sec or not _by(): _t = -1.0          # 说完了，或者她走开了
		else: _lean_in()
	_show = move_toward(_show, float(_t >= 0.0), dt / FADE)
	_talk_k = move_toward(_talk_k, float(_t >= 0.0), dt / FADE)
	_murmur_k = move_toward(_murmur_k, (1.0 - _talk_k) * (1.0 - smoothstep(20.0, HEAR, far)), dt / FADE)
	_mix(_talk, _talk_k, -6.0)
	_mix(_murmur, _murmur_k, -22.0)
	_board.queue_redraw()

## 她凑上去听：脸朝罐口，身子自己退到罐口边上（look_hero.gd）。站着不动的时候才转脸，按着方向键就随她走
func _lean_in() -> void:
	var p: CharacterBody2D = main.player
	if not p.look.has_method("listening"): return
	var off: float = position.x + MOUTH.x - p.feet().x
	if p.axis() == 0 and absf(p.velocity.x) < 4.0 and absf(off) > 2.0: p.facing = 1 if off > 0.0 else -1
	p.look.listening(position + MOUTH)

func _mix(a: AudioStreamPlayer, k: float, loud: float) -> void:
	if a == null: return
	if k > 0.0 and not a.playing: a.play(randf() * a.stream.get_length())
	elif k <= 0.0 and a.playing: a.stop()
	a.volume_db = loud + linear_to_db(maxf(sin(k * PI / 2.0), 0.0001))

func _listen() -> void:
	if _now < 0:
		_now = posmod(int(main.memory.get("jar_talk", 0)), LINES.size())
		if _now == 1 and main.flag("pump_gone") and main.flag("ear_gone"): _now = 2      # 泥袋、大耳朵都用不上了，跳过这句
		main.memory["jar_talk"] = (_now + 1) % LINES.size()
		main.save_game()
	var k: String = LINES[_now]
	if _now == 1 and main.flag("pump_gone"): k = "jar_say_2_gone"
	if _now == 0 and main.flag("count_day"): k = "jar_say_1_count"      # 换地方的日子：数哥站在粮水铺外头
	if _now == 2 and main.flag("bell_day"): k = "jar_say_3_bell"        # 老瘪坐在缸婆旁边
	_text = main.word(k)
	_sec = maxf(SEC, _text.length() * 0.05)            # 外文长，多留一会儿
	_t = 0.0
	if _talk: _talk.pitch_scale = PITCH[_now]

func _draw_text() -> void:
	if _show <= 0.0 or _text == "" or main.busy: return
	var one := FONT.get_string_size(_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
	var wide := minf(ceilf(one) + 2.0, WIDE)
	var size := FONT.get_multiline_string_size(_text, HORIZONTAL_ALIGNMENT_CENTER, wide, 12)
	var at: Vector2 = (position + MOUTH - main.cam_pos).round()
	var r := Rect2(clampf(roundf(at.x - wide / 2.0) - 7.0, 6.0, 474.0 - wide - 14.0), maxf(at.y - 22.0 - size.y, 6.0), wide + 14.0, size.y + 5.0)
	_board.draw_rect(r, Color(Color8(25, 24, 40), 0.88 * _show))
	_board.draw_rect(r.grow(-0.5), Color(Color8(246, 227, 199), 0.27 * _show), false, 1.0)
	_board.draw_multiline_string(FONT, r.position + Vector2(7, 2 + FONT.get_ascent(12)), _text, HORIZONTAL_ALIGNMENT_CENTER, wide, 12, -1, Color(Color8(246, 227, 199), _show))
