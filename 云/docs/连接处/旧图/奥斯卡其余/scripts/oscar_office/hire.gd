extends Node2D
## 第一次进门：桌后已经坐着一个招聘的。走到桌边按 E，摁个印，他把自己身上的袍子脱给你，走了，椅子才轮到你。
## 字全在 case_hire.gd。每一步都不会失败；没演完就出门，下次进来从头演；他走出门那一刻才写存档。
## office.gd 在第一次进门时把它挂上，演完自己拿掉。演着的时候 office.phase 是 "hire"，玩家能自己走的时候还是 "free"。
signal pressed

const WORDS := preload("res://planets/scripts/oscar_office/case_hire.gd")
const KIT := preload("res://planets/scripts/oscar_office/kit.gd")
const ROBE := preload("res://planets/scripts/oscar_robe.gd")
const CLIENT := preload("res://planets/scripts/oscar_office/client.gd")
const ENTER := 452.0                   # 主角自己走进画面，走到这儿交给玩家
const TALK_X := 324.0                  # 站在桌子这头说话
const TAKE_X := 346.0                  # 往后让一步，接袍子
const EDGE := 318.0                    # 他还在的时候，桌子那边过不去
const HOLD := 24.0                     # 镜头停在这儿：桌子和他都在画面里，不贴边
const PRINT := Vector2(283, 184)       # 印摁在纸上哪儿

var office: Node2D
var info: Dictionary
var clerk := CLIENT.new()
var form: Sprite2D
var badge: Sprite2D
var cloak: Sprite2D
var state := "wait"                    # wait 等玩家过来 / busy 演着 / stamp、take 等玩家按一下 / going 他往外走
var go := NAN                          # 主角自己走到哪
var grip := Vector2.INF                # 主角的触手按着哪儿
var seated := true                     # 他还坐在椅子上


func setup(room: Node2D) -> void:
	office = room
	info = KIT.data().hire
	form = KIT.sprite("form", info.form)
	room._add(form, 3)
	badge = KIT.sprite("badge", info.badge)
	room._add(badge, 3)
	clerk.info = info.clerk
	clerk.centered = false
	clerk.texture = KIT.art("clerk")
	clerk.region_enabled = true
	clerk.spot = float(info.clerk.seat)
	clerk.play("idle")
	room._add(clerk, 4)
	cloak = KIT.sprite("cloak", info.cloak)
	cloak.hide()
	room._add(cloak, 8)
	room.hero.bounds.x = EDGE
	room.hero.z_index = 4


func _process(delta: float) -> void:
	if DevWarp.visible:
		return
	if state == "wait" and clerk.act == "idle" and office.hero.position.x < 400.0:
		clerk.play("see", true)
	elif clerk.act == "see" and clerk.clock >= clerk.length("see") and state == "wait":
		clerk.play("wait")
	if not clerk.going:
		clerk.step(delta)


# ---------------------------------------------------------------- office.gd 每帧来问的

func cam_at(x: float) -> float:
	if state == "going":
		return clampf(clerk.spot - 380.0, HOLD, 160.0)
	return HOLD if office.phase == "enter" else clampf(x - 424.0, HOLD, 160.0)


func way() -> int:
	if is_nan(go):
		return 0
	var gap: float = go - office.hero.position.x
	if absf(gap) <= 6.0:
		go = NAN
		return 0
	return signi(int(signf(gap)))


func near(x: float) -> bool:
	return state == "wait" and x <= TALK_X + 34.0


func prompt() -> String:
	match state:
		"wait": return ("E  " + I18n.row_text(WORDS.TALK)).strip_edges()
		"stamp": return ("E  " + I18n.row_text(WORDS.STAMP)).strip_edges()
		"take": return ("E  " + I18n.row_text(WORDS.TAKE)).strip_edges()
	return ""


## 他还在的时候点到这些地方：点他就是过去说话，桌子那半边的东西先不给碰。返回真 = 这一下归这里。
func tap(p: Vector2) -> bool:
	if p.x < 306.0 and p.y > 110.0:
		if state == "wait":
			office.errand = "clerk"
			office.finger = Vector2.INF
		return true
	return state == "going" and p.x > 560.0


func press() -> void:
	if state in ["stamp", "take"]:
		pressed.emit()


# ---------------------------------------------------------------- 演

func begin() -> void:
	state = "busy"
	office.phase = "hire"
	office.errand = ""
	office.finger = Vector2.INF
	office.note_t = 0.0
	await _walk(TALK_X)
	if clerk.act == "idle":
		clerk.play("see", true)
		await office._wait(clerk.length("see"))
	clerk.play("wait")
	await _say("greet")
	clerk.play("point", true)
	office.sfx("paper_slide", -13)
	await office._wait(clerk.length("point"))
	clerk.play("rest")
	await _say("sign")
	await _ask("stamp")
	# 摁印
	grip = PRINT
	await office._wait(0.22)
	form.region_rect = KIT.cell(info.form, 1)
	office.sfx("stick", -9)
	office.sway_v += 8.0
	await office._wait(0.28)
	grip = Vector2.INF
	await office._wait(0.35)
	# 工牌翻面，翻的时候跟着他的手
	clerk.play("turn", true)
	await office._wait(0.3)
	for i in 3:
		badge.region_rect = KIT.cell(info.badge, i + 1)
		if i == 1:
			office.sfx("card_flip", -13)
		await office._wait(0.1)
	await office._wait(clerk.length("turn") - 0.6)
	clerk.play("wait")
	await _say("badge")
	# 起身，绕到桌前。主角往后让一步
	clerk.play("rise", true)
	office.sfx("chair_creak", -11)
	await office._wait(0.3)
	seated = false
	await office._wait(clerk.length("rise") - 0.3)
	clerk.z_index = 7
	go = TAKE_X
	await _stroll("walk")
	office.hero.facing = -1
	clerk.spot = float(info.clerk.seat) + float(info.clerk.stand)
	form.hide()                                             # 他正挡在纸前面，顺手收走了
	clerk.play("off", true)
	await office._wait(0.5)
	office.sfx("cloth", -13)
	await office._wait(0.5)
	office.sfx("cloth", -10, 0.9)
	await office._wait(clerk.length("off") - 1.0)
	clerk.play("hold")
	await _say("robe")
	await _ask("take")
	await _put_on()
	await _say("worn")
	clerk.play("pick", true)
	office.sfx("pat", -14, 0.8)
	await office._wait(clerk.length("pick"))
	await _say("bye")
	# 他往外走，玩家可以动了，桌子那半边等他出门才让过
	state = "going"
	office.phase = "free"
	await _stroll("out")
	var tween := create_tween()
	tween.tween_property(clerk, "modulate:a", 0.0, 0.25)
	await tween.finished
	clerk.hide()
	ROBE.hired = true
	ROBE.keep()
	await office._wait(0.3)
	office.open_to = 0.0
	await office._wait(0.7)
	office.hired(badge)
	for node: Node in [clerk, form, cloak, self]:
		node.queue_free()


## 袍子离了他的手，落到主角身上。盖住主角的那一刻换上。
func _put_on() -> void:
	var at := KIT.at(info.cloak)
	var off := Vector2(info.cloak.off[0], info.cloak.off[1])
	var to := Vector2(office.hero.position.x, 171.0)
	clerk.play("give", true)
	cloak.show()
	office.sfx("cloth", -7)
	var t := 0.0
	while t < 0.4:
		var k := smoothstep(0.0, 1.0, t / 0.4)
		cloak.position = (at.lerp(to, k) - Vector2(0, sin(k * PI) * 9.0) - off).round()
		cloak.region_rect = KIT.cell(info.cloak, mini(int(t / 0.1), 3))
		await get_tree().process_frame
		if not DevWarp.visible and not get_tree().paused:
			t += get_process_delta_time()
	ROBE.owned = true
	ROBE.worn = true
	cloak.hide()
	office.sfx("pat", -10, 0.9)
	await office._wait(0.5)


func _walk(x: float) -> void:
	go = x
	while not is_nan(go):
		await get_tree().process_frame
	await office._wait(0.3)
	office.hero.facing = -1


func _stroll(route: String) -> void:
	var all := clerk.path(route).size() * 0.1
	var t := 0.0
	var foot := 0.0
	while true:
		await get_tree().process_frame
		if DevWarp.visible or get_tree().paused:
			continue
		var delta := get_process_delta_time()
		t += delta
		foot += delta
		if foot > 0.4:                                      # 8 格走完两步，一步 0.4 秒
			foot = 0.0
			office.sfx("tap", -17, randf_range(0.75, 0.85))
		if route == "out" and t > all - 1.3 and office.open_to == 0.0:
			office.open_to = 1.0
			office.sfx("door_open", -10)
		if clerk.stride(t, route):
			return


func _ask(what: String) -> void:
	state = what
	await pressed
	state = "busy"


func _say(what: String) -> void:
	var words := I18n.row_text(WORDS.LINES[what])
	if words == "":
		await office._wait(0.4)
		return
	var tip := Vector2(30, 132) if seated else Vector2(24, 98)      # 坐着、站着时框的尖指到哪儿
	await office.dialog.say(I18n.row_text(WORDS.NAME), UITheme.WARM, words, func() -> Vector2: return Vector2(clerk.spot + tip.x - office.view, tip.y))
	office.dialog.close_box()
