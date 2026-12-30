extends "res://planets/scripts/planet_scene.gd"
## 砂岩星商人试场。不加载关卡、存档或日夜系统，柜台、摊位和口袋里的钱都用原逻辑。
const SHOP := preload("res://planets/scripts/shops/town.gd")
const TEXT := preload("res://planets/scripts/steal_text.gd")
const FOOT_X := 202.0
const VIEW := Vector2(480,270)
const FOOT := Vector2(240,178)
const PAPER := Color("f3e4c9")
const GOLD := Color("efbb6c")
const DIM := Color("a2b3aa")
const GROUND := Color("20272b")
# 柜台在 town.gd 登记，集市在 stall_talk.json 登记。最后几位的互动需要地图机关。
const CAST := [
	["counter","缸婆"], ["manyi","满姨"], ["zhengyi","蒸姨"], ["kid","豆子"],
	["porter","驼叔"], ["jiaoshu","焦叔"], ["teller","折跃商人"],
	["apiao","阿瓢 · 卖水的","water_seller"], ["potseller","卖罐子的","jar_seller"],
	["clothseller","卖布的","cloth_seller"], ["greens","卖菜的","greens_seller"],
	["sentry","大个 · 粮水铺","dage"], ["candy","糖嫂 · 糖摊","tangsao"],
	["healer","郎中 · 药铺","healer"], ["junkman","老瘪 · 旧货滩","laobie"],
	["zhiyuan","小职员 · 银行"], ["diansao","店嫂 · 客栈"], ["jarkeeper","缸掌柜 · 暗渠"]
]
const ACTIONS := {
	"idle":"待机","count":"清点","reach":"伸手","shoo":"挥手","scoop":"舀起","toss":"抛出",
	"walk":"走路","hitch":"提肩","turn":"转身","peer":"细看","fan":"扇风","rest":"歇息",
	"suspense":"卖关子","push":"推开","bend":"弯腰","knock":"敲打","look":"张望",
	"startle":"受惊","cower":"躲避","cower_hold":"躲藏","uncower":"起身","shut":"收摊",
	"talk":"说话","gaze":"注视","sleep_in":"入睡","sleep":"打盹","sleep_out":"醒来",
	"shake":"抖布","raise":"举起","peek":"探头","measure_in":"拉开","measure_out":"收起",
	"measure":"量布","measure_short":"量短布","spray":"洒水","bow":"低头","unbow":"抬头",
	"watch":"站岗","alert":"警觉","run":"跑步","grab":"抓取","knocked":"倒地","stunned":"眩晕",
	"recover":"恢复","search":"搜查","notice":"发现","idle_back":"背身","about":"回身",
	"scratch":"挠头","shout":"吆喝","look_back":"回头","bar":"拦住","sway":"摇摆","pulse":"把脉",
	"lie":"躺下","stash":"藏起","listen":"倾听","check":"检查","eat":"吃饭","feed":"喂食",
	"peek_back":"回头看","pour":"倒水"
}

class Model extends "res://planets/scripts/patrol_look.gd":
	var spec: Dictionary

class Stage extends Node2D:
	var origin := Vector2.ZERO
	var id := "preview"
	var chen_z := 1
	var town: Node:
		get: return self
	func indoors(_at: Vector2) -> bool: return false
	func set_part() -> void: pass

var area := Stage.new()
var people := preload("res://planets/scripts/people.gd").new()
var player := preload("res://planets/scripts/player.gd").new()
var cam := Camera2D.new()
var cam_pos := Vector2.ZERO
var ui := CanvasLayer.new()
var hint := Label.new()
var prompt := Label.new()
var eco: RefCounted
var shop := SHOP.new()
var busy := false:
	set(value):
		busy = value
		queue_redraw()
var newlook := true
var air: Node
var part := "noon"
var clock := 0.0
var flags := {}
var memory := {}
var npc: Model
var index := 0
var pid := ""
var title := ""
var moves: Array
var action := 0
var elapsed := 0.0
var zoomed := true
var notice := ""
var notice_until := 0.0
var stalls: Dictionary

func flag(k: String) -> bool: return flags.has(k)
func open_up(k: String) -> void: flags[k] = true
func save_soon() -> void: pass

func _ready() -> void:
	texture_filter = TEXTURE_FILTER_NEAREST
	add_child(area)
	cam.position = VIEW / 2
	add_child(cam)
	add_child(player)
	player.set_physics_process(false)
	player.look = Node2D.new()
	player.add_child(player.look)
	player.position = Vector2(FOOT_X, FOOT.y)
	add_child(ui)
	ui.add_child(hint)
	ui.add_child(prompt)
	people.main = self
	add_child(people)
	setup_pause(people, player)
	people.law.set_physics_process(false)
	# 复用每位摊主的袋子、绳扣和失窃次数。场内没有街道，停用搬货与巡街。
	var law := people.law
	law.pickings = law.PICKINGS.new()
	area.add_child(law.pickings)
	law.pickings.build(law)
	law.pickings.process_mode = Node.PROCESS_MODE_DISABLED
	stalls = preload("res://planets/scripts/stall_talk.gd").book()
	_reset()
	shop.setup(self)
	_show(0)

func _reset() -> void:
	flags.clear()
	memory.clear()
	notice = ""
	eco.new_game("canyon", {"shard":8, "coin":10})
	people.law._restock_ten()
	queue_redraw()

# 只推进试场内存里的生意。复用客栈睡醒的补货流程，不切地图，不写档。
func _next_day() -> void:
	memory.slept = int(memory.get("slept",0))+1
	people.law._restock_ten()
	eco.restock()
	# 试场没有街道时钟，前一晚被偷空、平时要迟到的摊主也一起到齐。
	for owner in eco.planet().people:
		if eco.late(owner): eco.arrive(owner)
	var msg: String = ["第 %d 天 · 已补货","Day %d · Restocked","Jour %d · Réassort"][lang] % (int(memory.slept)+1)
	if shop.orders.topic("gate")=="collect":
		msg += [" · 折跃站可领款"," · Collect at gate"," · Paiement au guichet"][lang]
	_notify(msg)

func _notify(message: String) -> void:
	notice = message
	notice_until = clock + 2.0
	queue_redraw()

# 只补足试用材料，保留店主的库存、记忆和已寄出的货。空间不够就整笔回滚。
const SAMPLE := {"jar":1, "clay_bowl":2, "cloth":1, "shard_scrap":4}

func _supply() -> void:
	var result: Dictionary = eco._do(func():
		for id in SAMPLE:
			var missing: int = SAMPLE[id] - shop.ledger.clean(id)
			if missing > 0: eco._put(id,missing)
		, {})
	if result.ok:
		_notify(["已备好  陶罐 ×1  陶碗 ×2  布 ×1  碎陶片 ×4",
			"Ready   1 jar   2 bowls   1 cloth   4 scraps",
			"Prêt   1 jarre   2 bols   1 tissu   4 tessons"][lang])
	else:
		_notify(["口袋装不下，没加货","Pocket full. Nothing added.","Poche pleine. Aucun ajout."][lang])

func _show(i: int) -> void:
	if npc: npc.free()
	notice = ""
	index = posmod(i, CAST.size())
	var entry: Array = CAST[index]
	pid = SHOP.OWNERS.get(entry[1], entry[2] if entry.size() > 2 else "")
	title = SHOP.TITLES.get(pid, entry[1])
	npc = Model.new()
	npc.spec = {"name":entry[1]}
	add_child(npc)
	npc.load_who("sand_" + entry[0])
	npc.show_behind_parent = false
	moves = npc.book.anims.keys()
	_action(moves.find("idle"))

func _action(i: int) -> void:
	action = posmod(i, moves.size())
	elapsed = 0
	queue_redraw()

func _interact() -> void:
	if SHOP.OWNERS.has(npc.spec.name):
		shop.open(npc)
	elif stalls.has(pid):
		people.law.open_stall({"owner":pid, "id":pid, "at":FOOT.x, "stand":FOOT_X,
			"y":FOOT.y, "bag":FOOT - Vector2(19,0), "queue_only":pid == "water_seller"})

func _unhandled_input(event: InputEvent) -> void:
	if busy: return
	if event is InputEventKey and event.pressed and not event.echo:
		var key: Key = event.physical_keycode if event.physical_keycode else event.keycode
		match key:
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7: _show(key - KEY_1)
			KEY_T: _supply()
			KEY_LEFT, KEY_A: _show(index - 1)
			KEY_RIGHT, KEY_D: _show(index + 1)
			KEY_UP, KEY_W: _action(action - 1)
			KEY_DOWN, KEY_S: _action(action + 1)
			KEY_Z:
				zoomed = not zoomed
				queue_redraw()
			KEY_F, KEY_ENTER, KEY_SPACE: _interact()
			KEY_N: _next_day()
			KEY_R:
				_reset()
				_notify(["已重置钱和货物","Test reset","Essai réinitialisé"][lang])
			_: return
	elif event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_WHEEL_UP: _action(action - 1)
			MOUSE_BUTTON_WHEEL_DOWN: _action(action + 1)
			MOUSE_BUTTON_LEFT:
				if event.position.x < 150: _show(index - 1)
				elif event.position.x > 330: _show(index + 1)
				else: _interact()
			_: return
	else: return
	get_viewport().set_input_as_handled()

func _process(dt: float) -> void:
	clock += dt
	var move: String = moves[action]
	var duration := npc.length(move)
	elapsed = fmod(elapsed + dt, duration)
	# 一次性动作也完整循环，保持原图的重复帧和每帧时长。
	var frames: Array = npc.book.anims[move].frames
	npc.show_at(move, mini(int(elapsed * frames.size() / duration), frames.size()-1), -1)
	npc.scale = Vector2.ONE * (2 if zoomed and not busy else 1)
	npc.position = FOOT
	if notice != "" and clock >= notice_until:
		notice = ""
		queue_redraw()

func _label(s: String, x: int, y: int, color: Color, align := HORIZONTAL_ALIGNMENT_CENTER, width := 480) -> void:
	draw_string(TEXT.font(), Vector2(x,y), s, align, width, TEXT.SIZE, color)

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,VIEW), GROUND)
	if busy: return
	_label("%02d / %02d" % [index+1,CAST.size()],16,23,DIM,HORIZONTAL_ALIGNMENT_LEFT,86)
	_label(title,0,23,GOLD)
	_label("2x" if zoomed else "1x",380,23,DIM,HORIZONTAL_ALIGNMENT_RIGHT,84)
	for j in 7:
		for side in [-1,1]:
			var x: int = 240+side*(178-j)
			draw_rect(Rect2(x,112-j,2,1),GOLD)
			draw_rect(Rect2(x,112+j,2,1),GOLD)
	var move: String = moves[action]
	_label("%s    %d / %d" % [ACTIONS.get(move,move),action+1,moves.size()],0,201,DIM)
	var detail := "仅看动作"
	if SHOP.OWNERS.has(npc.spec.name) or stalls.has(pid):
		detail = "F  交谈      %d 元" % shop.ledger.money()
	elif pid != "":
		var goods := PackedStringArray()
		var stock: Dictionary = eco.has(pid).stock
		for item in stock: goods.append("%s x%d" % [eco.item_name(item),stock[item]])
		detail = "库存    " + "    ".join(goods)
	_label(notice if notice != "" else detail,0,225,GOLD)
	_label(["←→ 换人  1-7 直达  ↑↓ 动作  Z 大小  T 备货  N 明早  R 重置",
		"←→ Cast  1-7 Jump  ↑↓ Act  Z Zoom  T Goods  N Dawn  R Reset",
		"←→ Qui  1-7 Accès  ↑↓ Geste  Z Zoom  T Stock  N Matin  R RàZ"][lang],0,256,PAPER)
