extends Node2D
## 槐树下的柜台。F 与 E 分开，老任务、偷窃和进屋都保留。
const LEDGER := preload("res://planets/scripts/shops/ledger.gd")
const PIXEL := preload("res://planets/scripts/steal_text.gd")
const ENDGAME := preload("res://planets/scripts/shops/endgame.gd")
# 豆子的代号还叫 catch（原来是接陶片），旧档里聊过天的记录用的是这个名字。
const OWNERS := {"缸婆":"gangpo","满姨":"manyi","蒸姨":"zhengyi","豆子":"catch","驼叔":"bet","焦叔":"kit","折跃商人":"gate"}
const TITLES := {"gangpo":"缸婆 · 百缸铺","manyi":"满姨 · 拉坯铺","zhengyi":"蒸姨 · 面馆","catch":"豆子 · 残局","bet":"驼叔 · 猜正反","kit":"焦叔 · 窑边杂货","gate":"折跃商人 · 陶瓦镇加盟店"}
const PRICES := [15999,3500,3300,3200]
const BARGAIN := ["统一售价，谢绝还价。","三千？您能坐到我死！三千五。","三千三！就当我今天没开张。","三千二！因为马上到月底了……"]
const ERR := {"poor":"钱不够。","empty":"卖完啦。明早再来。","broke":"今天能收的都收了，明天再来吧。","owned":"这件你已经有了。","no_goods":"只收普通陶器，礼物和赃物不收。"}
# 柜台沿用各家室内的主色。底板、收纳层、亮边分别控制，物品仍按原像素绘制。
const LIGHT := Color("ffefd8")
const GOLD := Color("ffd078")
const DARK := Color("201925ef")
const MERCHANT_BACK := Rect2(398,18,20,20)
const MARK := "▸"
const SHOPS := {
	"gangpo":["gang",Rect2(34,79,120,47)],
	"manyi":["pi",Rect2(42,83,120,47)],
	"zhengyi":["mian",Rect2(25,107,120,47)],
	"kit":["yan",Rect2(28,142,120,47)]
}
# 窑红、靛蓝、灶火、旧铜、彩釉、酒红、星紫。三个颜色依次是底板、口袋、招牌。
const DYES := {
	"gangpo":[Color("452624"),Color("301d20"),Color("ffae72")],
	"manyi":[Color("263451"),Color("1b233b"),Color("92e0e2")],
	"zhengyi":[Color("563024"),Color("382024"),Color("ffda80")],
	"kit":[Color("333042"),Color("242131"),Color("ecb48b")],
	"catch":[Color("263b54"),Color("1c243b"),Color("93d5f1")],
	"bet":[Color("492638"),Color("301c2a"),Color("ffac91")],
	"gate":[Color("302747"),Color("211d37"),Color("c5b4ff")]
}
var board: Color
var lining: Color
var trim: Color
var seam: Color
var muted: Color
var highlight: Color
const SERVICE_ROOM := {
	"bet":preload("res://planets/art/newlook/areas/sand_huaishu/houses/tuo/室内.png"),
	"gate":preload("res://planets/art/steal/新/portrait_bg.png")
}
var room: Texture2D
const BACK := Rect2(383,65,19,19)
var mouse_anchor := Vector2.INF
var main: Node
var ledger: LEDGER
var npc: Node2D
var pid := ""
var row := 0
var selling := false
var note := ""
var page := -1
var lines: Array = []
var game: ENDGAME                       # 正在下的那一局，没下就是空的
var confirm := false
var icons := {}
var pieces: Texture2D
var font := PIXEL.font()

# 12-30 初见、闲聊和师徒往事分别记。只有亲耳听完对方的开场，才能把原话带过去。
var story_key := ""

func greeting() -> Array:
	var b := ledger.book()
	if pid in GUARDED and main.eco.guarding(pid): return [GUARDED[pid]]
	if pid=="gate" and rank_at_gate()>0:
		return TALK.lines("quote_gate",main.lang,{"price":PRICES[rank_at_gate()]})
	# 面馆的委托跟着招呼走，交碗仍须在口袋里选中并确认。
	if pid=="zhengyi":
		if b.get("supper",false):
			if not b.has("second_zhengyi"):
				story_key = "second_zhengyi"
				return TALK.lines(story_key,main.lang,{})
		else:
			var has_bowl := ledger.clean("clay_bowl")>0
			if not b.has("met_zhengyi"):
				story_key = "met_zhengyi"
				var welcome := TALK.lines("meet_zhengyi",main.lang,{})
				welcome.append(_bowl_text("offer_zhengyi" if has_bowl else "ask_zhengyi"))
				return welcome
			if has_bowl: return [_bowl_text("offer_zhengyi")]
		return TALK.lines("again_zhengyi",main.lang,{})
	var first := not b.has("met_"+pid) and not b.has("heard_"+pid)
	var key := "again_"+pid
	if first:
		story_key = "met_"+pid
		key = "meet_"+pid
		if pid in LEDGER.OTHER and b.has("met_"+str(LEDGER.OTHER[pid])):
			key = "reply_"+pid
	var speech := TALK.lines(key,main.lang,{})
	if pid in LEDGER.OTHER and ledger.price(pid,"jar")<LEDGER.GOODS[pid].jar and int(main.eco.has(pid).stock.get("jar",0))>0:
		var price := TALK.lines("price_"+pid,main.lang,{"price":ledger.price(pid,"jar")})
		if not first: return price
		speech.append_array(price)
	return speech

func chat() -> void:
	var b := ledger.book()
	var heard := "heard_"+pid
	var second := "second_"+pid
	var cracks := "cracks_"+pid
	story_key = heard
	if b.has(heard):
		story_key = second
		if b.has(second):
			if pid in LEDGER.OTHER and b.has("heard_manyi") and b.has("second_gangpo") and not b.has(cracks):
				story_key = cracks
			else:
				story_key = "replay_"+pid
	var key := story_key
	if key.begins_with("replay_"): key = second if b.get(story_key,false) else heard
	say(TALK.lines(key,main.lang,{}))

const SERVICE := {"gate":"问票价","catch":"下残局","bet":"猜正反","zhengyi":"点面"}
var mode := ""
var after_speech := ""
var choice := 0
var letters := 0.0
var words := ""
var mine := false
var handoff := Callable()

# 老的 E 递罐和端面仍播原动作，先由店主说出交易条件。
func offer_handoff(person: Node2D, question: String, deliver: Callable) -> void:
	if not is_instance_valid(person): return
	if not open(person,question): return
	handoff = deliver


const GUARDED := {
	"gangpo":"想摸罐子？我拿给你。手就别伸了。",
	"manyi":"这只手我认得。今天只收钱。",
	"zhengyi":"我这儿只捞面，不捞手。"
}

# 货单选项沿用竖排对话。确认时保留最后一句条件，X 在任何一步都能无损退出。
const ORDERS := preload("res://planets/scripts/shops/orders.gd")
const TALK := preload("res://planets/scripts/shops/order_lines.gd")
var orders: ORDERS
var replies := []
var agreed := {}
var numbers := {}

func _order_text(key: String) -> Array:
	return TALK.lines(key,main.lang,numbers)

func _prepare_order(topic: String) -> void:
	replies.clear()
	agreed = {}
	numbers = {"pay":ORDERS.REPAIR,"bonus":ORDERS.SIGNATURE,"case_fee":ORDERS.CASE_FEE,
		"fee":ORDERS.POSTAGE}
	var b := ledger.book()
	if pid in GUARDED and main.eco.guarding(pid) and topic in ["errand","threshold"]:
		say([TALK.ERROR.guard[main.lang]])
		return
	var speech := []
	match topic:
		"errand": replies = ["accept","back"]
		"threshold":
			if main.eco.guarding("manyi"):
				say([TALK.ERROR.guard[main.lang]])
				return
			if ledger.clean("shard_scrap")<2:
				say([TALK.ERROR.scraps[main.lang]])
				return
			replies = ["quiet","signed","back"]
		"thanks": topic = "thanks_"+str(b.paving)
		"packing": replies = ["pack","back"]
		"consign":
			agreed = orders.quote()
			numbers.amount = agreed.amount
			numbers.ware = main.eco.item_name(agreed.item,["zh","en","fr"][main.lang])
			numbers.wrap = TALK.WRAP[agreed.pack][main.lang]
			if not b.has("sent"): speech.append_array(_order_text("first"))
			speech.append_array(_order_text(agreed.item))
			if b.has("paving"):
				var owner := "gangpo" if b.paving=="signed" else "manyi"
				if main.eco.guarding(owner): speech.append_array(_order_text("lost"))
				elif b.paving=="signed": speech.append_array(_order_text("stamp"))
			speech.append_array(_order_text(agreed.pack))
			replies = ["send","back"]
		"transit","collect":
			numbers.amount = b.shipment.amount
			numbers.retail = int(LEDGER.GOODS.gangpo[b.shipment.item])*10
			if topic=="collect": replies = ["claim","back"]
	speech.append_array(_order_text(topic))
	say(speech,"choice" if replies.is_empty() else "proposal")

func _answer_order(id: String) -> void:
	var result: Dictionary
	match id:
		"accept": result = orders.accept()
		"quiet","signed": result = orders.pave(id)
		"pack": result = orders.pack_case()
		"send": result = orders.ship(agreed)
		"claim": result = orders.collect()
		_:
			replies.clear()
			agreed = {}
			mode = "choice"
			choice = 0
			return
	replies.clear()
	if not result.ok:
		say([TALK.ERROR.get(result.why,TALK.ERROR.later)[main.lang]])
		return
	main.save_soon()
	main.people.law.sfx("pickup")
	say(_order_text("accepted" if id=="accept" else id))

func _bowl_text(key: String) -> String:
	return TALK.lines(key,main.lang,{"bowl":LEDGER.BOWL})[0]

func actions() -> Array:
	if mode=="proposal":
		return replies.map(func(id): return TALK.BUTTON[id][main.lang])
	if handoff.is_valid(): return [["成交","Deal","Oui"][main.lang],["算了","Pass","Refuser"][main.lang]]
	var a := [SERVICE.get(pid,"交易")]
	if pid!="zhengyi": a.push_front("对话")
	if pid in GUARDED and not main.eco.steal_list(pid).is_empty():
		a.append("偷窃")
	var topic := orders.topic(pid)
	if topic!="": a.append(TALK.BUTTON[topic][main.lang])
	a.append("离开")
	return a

func say(script_lines: Array, then := "choice") -> void:
	lines = script_lines
	after_speech = then
	mode = "speech"
	start_line(0)

func start_line(i: int) -> void:
	page = i
	var raw: String = lines[i]
	mine = raw.begins_with("主角　")
	words = raw.trim_prefix("主角　")
	letters = 0

func select_action() -> void:
	var options := actions()
	choice = clampi(choice,0,options.size()-1)
	main.people.law.sfx("choice_ring",1.0,-4.0)
	if mode=="proposal":
		_answer_order(replies[choice])
		return
	if handoff.is_valid():
		var deliver := handoff
		var accepted := choice==0
		close()
		if accepted: deliver.call()
		return
	var topic := orders.topic(pid)
	if topic!="" and choice==options.size()-2:
		_prepare_order(topic)
		return
	match options[choice]:
		"离开": close()
		"对话": chat()
		"偷窃":
			var law: Node = main.people.law
			# 对话期间街上照常走动，选中时要重新看人和门的位置。
			if counter_distance(npc,main.player.feet())>=TALK_RANGE:
				say(["主角　够不着，得走近点。"])
				return
			if main.eco.guarding(pid):
				say([GUARDED[pid],"主角　她把包抱紧了。等明早进货再来吧。"])
				return
			if law._lamp(main.player.feet())!=null:
				say(["主角　灯快扫过来了，先等等。"])
				return
			var owner := pid
			var pos := npc.position
			close()
			law.steal_from_counter(owner,pos)
		_:
			row = mini(ledger.cleared(),ENDGAME.levels().size()-1) if pid=="catch" else 0
			selling = false
			note = ""
			mode = "shop"

func handle_conversation(key: Key, accept: bool, back: bool) -> void:
	if mode=="speech":
		if back and after_speech=="proposal":
			replies.clear()
			after_speech = "choice"
		if back and handoff.is_valid():
			close()
			return
		if back or (accept and letters>=words.length() and page+1>=lines.size()):
			if story_key!="":
				if not back:
					var b := ledger.book()
					b[story_key] = not b.get(story_key,false)
					main.eco.changed.emit()
					main.save_soon()
				story_key = ""
			page = -1
			mode = after_speech
			choice = 0
		elif accept:
			if letters<words.length(): letters = words.length()
			else: start_line(page+1)
		return
	if back and mode=="proposal":
		_answer_order("back")
	elif back: close()
	elif accept: select_action()
	elif key in [KEY_LEFT,KEY_UP,KEY_A,KEY_W,KEY_RIGHT,KEY_DOWN,KEY_D,KEY_S]:
		focus_action(posmod(choice+(-1 if key in [KEY_LEFT,KEY_UP,KEY_A,KEY_W] else 1),actions().size()))

var shared_prompt := false

func setup(host: Node, use_focus := false) -> void:
	shared_prompt = use_focus
	main = host
	ledger = LEDGER.new(host.eco)
	orders = ORDERS.new(ledger)
	name = "镇上买卖"
	z_index = 100
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	main.ui.add_child(self)
	for id in ["jar","clay_bowl","cloth","shard","coin","noodles","commute_card","spring","button","copper_bead"]:
		icons[id] = load("res://planets/art/items/"+id+".png")
	pieces = load("res://planets/art/endgame/pieces.png")
	if "--shoptest" in OS.get_cmdline_user_args():
		var t: Node = load("res://planets/scripts/shops/check.gd").new()
		add_child(t)
		t.call_deferred("run",self)

const TALK_RANGE := 46.0

func counter_distance(n: Node2D, at: Vector2) -> float:
	if not is_instance_valid(n) or n.is_queued_for_deletion() or not n.is_visible_in_tree(): return INF
	if not OWNERS.has(n.spec.get("name","")): return INF
	var d := n.position-at
	if absf(d.x)>=TALK_RANGE or absf(d.y)>19: return INF
	if n.spec.has("house"):
		if not main.area.town.inside(n.spec.house): return INF
	elif main.area.town.indoors(at): return INF
	return absf(d.x)

func nearby() -> Node2D:
	if main.busy or main.area==null or main.area.town==null or main.area.id!="sand": return null
	var p: CharacterBody2D = main.player
	if p.state!="ground" or p.locked or p.frozen or p.carried or p.hands or p.brim or p.stun>0: return null
	var at: Vector2 = p.feet()
	var best := TALK_RANGE
	var found: Node2D
	for n in main.residents:
		if not is_instance_valid(n): continue
		var distance := counter_distance(n,at)
		if distance>=best: continue
		best = distance
		found = n
	return found

func _process(dt: float) -> void:
	if pid=="":
		var target: Node2D = null if get_tree().paused else nearby()
		if target==null and npc==null and not visible: return
		visible = target!=null
		npc = target
	elif not is_instance_valid(npc) or npc.is_queued_for_deletion():
		close()
		return
	elif mode=="speech":
		letters = minf(words.length(),letters+dt*21.0)
	elif game: game.tick(dt)
	queue_redraw()

func open(n: Node2D, question := "") -> bool:
	if n==null or pid!="" or get_tree().paused or main.busy or main.player.frozen: return false
	# 和摊位交互一样只收走角色输入，物理、居民、镜头和待机动画都继续。
	main.busy = true
	main.player.frozen = true
	main.player.velocity.x = 0
	main.player.buffer_t = 0.0
	main.player.wind = 0.0
	mouse_anchor = get_viewport().get_mouse_position()
	npc = n
	visible = true
	pid = OWNERS[n.spec.name]
	board = DYES[pid][0]
	lining = DYES[pid][1]
	trim = DYES[pid][2]
	seam = board.lerp(trim,0.41)
	muted = LIGHT.lerp(trim,0.42).lerp(lining,0.18)
	highlight = board.lerp(trim,0.20)
	if pid in SHOPS:
		room = load("res://planets/art/newlook/areas/sand_huaishu/houses/%s/室内.png" % SHOPS[pid][0])
	row = 0
	page = -1
	confirm = false
	selling = false
	choice = 0
	main.hint.hide()
	main.prompt.hide()
	# E 直接交货不算见过店主的开场，也不能把交易确认当成听完故事。
	story_key = ""
	say([question] if question!="" else greeting())
	note = ""
	queue_redraw()
	return true

func close() -> void:
	if pid=="": return
	main.busy = false
	main.player.frozen = false
	# X 关菜单、空格离开、E 交货不能在下个物理帧又变身、起跳、触发交货。
	main.player.consume_interaction()
	mode = ""
	replies.clear()
	agreed = {}
	story_key = ""
	page = -1
	pid = ""
	npc = null
	game = null
	handoff = Callable()
	queue_redraw()

func _exit_tree() -> void:
	if pid!="" and is_instance_valid(main.player): close()

func rank_at_gate() -> int:
	return clampi(int(ledger.book().get("sand_forest_deal",0)),0,3)

func menu() -> Array:
	if pid in LEDGER.GOODS:
		var rows := []
		if pid=="zhengyi":
			var meal_price := ledger.price(pid,"noodles")
			rows = [["meal","堂食",meal_price,"noodles"],["take","端走",meal_price,"noodles"]]
		elif pid=="kit":
			rows = [["lining","内衬口袋",LEDGER.KITS.lining,"cloth"],["manual","旧棋谱",LEDGER.KITS.manual,"notice"]]
		for id in LEDGER.GOODS[pid]:
			rows.append([id,main.eco.item_name(id),ledger.price(pid,id),id])
		return rows
	match pid:
		"catch": return range(ENDGAME.levels().size()).map(func(k): return [str(k),"",0,"shard"])
		"bet": return [["heads","押正面",50,"coin"],["tails","押反面",50,"coin"]]
		"gate": return [["return","往返票",2999,"commute_card"],["life","单线终身票",PRICES[rank_at_gate()],"commute_card"],["haggle","砍价",0,"coin"]]
	return []

func focus_action(i: int) -> void:
	if choice==i: return
	choice = i
	main.people.law.sfx("ui_click",1.35,-8.0)
	queue_redraw()

func focus_goods(i: int, sell: bool) -> void:
	if row==i and selling==sell: return
	confirm = false
	note = ""
	row = i
	selling = sell
	main.people.law.sfx("ui_click",1.35,-8.0)
	queue_redraw()

func point_at(at: Vector2, click: bool) -> void:
	if game: game.point(at,click)
	elif mode=="speech":
		if click: key_down(KEY_SPACE)
	elif mode in ["choice","proposal"]:
		for i in actions().size():
			if not action_rect(i).has_point(at): continue
			focus_action(i)
			if click: select_action()
			return
	elif mode=="shop":
		if click and (MERCHANT_BACK if pid in SHOPS else BACK).has_point(at):
			key_down(KEY_ESCAPE)
			return
		# 点了确认之后，不让鼠标晃动把订单换成另一件。
		if confirm and not click: return
		for side in (2 if pid in SHOPS else 1):
			var entries := menu() if side==0 else ledger.inventory(pid)
			for i in entries.size():
				if not slot_rect(i,side==1).has_point(at): continue
				focus_goods(i,side==1)
				if click: key_down(KEY_SPACE)
				return

func _input(event: InputEvent) -> void:
	if pid!="" and event is InputEventMouseMotion:
		if mouse_anchor.distance_to(event.position)>3.0:
			mouse_anchor = Vector2.INF
			point_at(event.position,false)
		return
	if pid!="" and event is InputEventMouseButton and event.pressed:
		mouse_anchor = event.position
		if event.button_index==MOUSE_BUTTON_RIGHT: key_down(KEY_X)
		elif event.button_index==MOUSE_BUTTON_LEFT: point_at(event.position,true)
		get_viewport().set_input_as_handled()
		queue_redraw()
		return
	if not event is InputEventKey or not event.pressed or event.echo: return
	var key: Key = event.physical_keycode if event.physical_keycode else event.keycode
	if pid=="":
		if key!=KEY_F or get_tree().paused: return
		var target := nearby()
		if target==null: return
		open(target)
	else:
		mouse_anchor = get_viewport().get_mouse_position()
		key_down(key)
	get_viewport().set_input_as_handled()
	queue_redraw()

func key_down(key: Key) -> void:
	var back := key in [KEY_ESCAPE,KEY_X,KEY_F]
	var accept := key in [KEY_E,KEY_SPACE,KEY_ENTER,KEY_KP_ENTER,KEY_Z]
	if game:
		game.key(key)
		return
	if mode!="shop":
		handle_conversation(key,accept,back)
		return
	if back:
		if not confirm:
			mode = "choice"
			choice = 0
		confirm = false
		note = ""
		return
	var entries := ledger.inventory(pid) if selling else menu()
	if entries.is_empty() or row>=entries.size():
		focus_goods(0,false)
		return
	if key in [KEY_UP,KEY_DOWN,KEY_W,KEY_S] and pid in SHOPS:
		var down := key in [KEY_DOWN,KEY_S]
		if selling:
			var next := row+(bag_cols() if down else -bag_cols())
			if next>=0 and next<entries.size(): focus_goods(next,true)
			else: focus_goods(mini(row%bag_cols(),menu().size()-1),false)
		else:
			var bag := ledger.inventory(pid)
			if bag.is_empty():
				note = ["口袋里还是空的。","Your pocket is empty.","Ta poche est vide."][main.lang]
				return
			var first := bag.find_custom(func(it): return it[2]>0)
			focus_goods(maxi(first,0),true)
	elif key in [KEY_LEFT,KEY_RIGHT,KEY_A,KEY_D,KEY_UP,KEY_DOWN,KEY_W,KEY_S]:
		var step := -1 if key in [KEY_LEFT,KEY_UP,KEY_A,KEY_W] else 1
		focus_goods(posmod(row+step,entries.size()),selling)
	elif accept:
		var item: Array = entries[row]
		var blocked := unavailable(item,selling)
		if blocked!="":
			note = blocked
		elif pid!="gate" and item[2]>0 and not confirm:
			confirm = true
			if selling and pid=="zhengyi" and item[0]=="clay_bowl": note = _bowl_text("bowl_confirm")
			elif selling: note = "把%s卖给我？我付 %d 元。" % [item[1],item[2]]
			else: note = "花 %d 元%s%s？" % [item[2],"，" if pid=="bet" else "买下",item[1]]
		else:
			confirm = false
			_choose(item[0])

func _receipt(result: Dictionary, text: String) -> void:
	note = text if result.ok else ERR.get(result.why,"这笔暂时做不了。")
	if not result.ok and result.why=="poor" and ledger.cleared()<ENDGAME.levels().size(): note += "豆子那儿解残局能赢钱。"
	if not result.ok and result.why=="bag_full": note = TALK.ERROR.bag_full[main.lang]
	if result.ok:
		main.people.law.sfx("pickup")
		main.save_soon()

func _choose(id: String) -> void:
	if selling or id in LEDGER.GOODS.get(pid,{}):
		var result := ledger.trade(pid,id,selling,not main.flag("gang_bell_given"))
		var line := "收好，%+d 元。" % result.get("amount",0)
		if not selling and id in LEDGER.POTS: line += "对面又得降价了！"
		if selling and result.ok:
			if pid=="zhengyi" and id=="clay_bowl": line = _bowl_text("bowl_sold")
			var bag := ledger.inventory(pid)
			row = clampi(row,0,maxi(0,bag.size()-1))
			if bag.is_empty(): selling = false
		_receipt(result,line)
	elif pid=="kit":
		_receipt(ledger.equip(id),"缝好了，已经穿在身上。" if id=="lining" else "拿好。别让豆子看见，他老偷翻。")
	elif pid=="bet":
		var r := ledger.toss(row)
		_receipt(r,"%s朝上！这局你%s 50 元。" % ["正面" if r.get("side")==0 else "反面","赢了" if r.get("amount",0)>0 else "输了"])
	elif pid=="catch":
		game = ENDGAME.new()
		game.start(self,int(id))
	elif pid=="zhengyi":
		var kitchen: Node = main.area.get_node_or_null("一碗热面")
		if not main.eco.has(pid).stock.has("noodles"):
			note = ERR.empty
			return
		if id=="take" and (kitchen==null or not kitchen.can_order(npc,true)):
			note = "先在客栈睡一晚，再空着手来端面。"
			return
		if id=="meal" and ledger.book().get("fed",false):
			note = "吃饱啦。去找豆子下残局吧。"
			return
		var r := ledger.trade(pid,"noodles",false)
		if r.ok:
			if id=="meal": ledger.book().fed = true
			else: kitchen.serve_order(npc)
		_receipt(r,"吃饱了，下残局能多看一步。")
		if r.ok and id=="take": close()
	elif id=="haggle":
		var rank := mini(3,rank_at_gate()+1)
		ledger.book().sand_forest_deal = rank
		main.eco.changed.emit()
		note = BARGAIN[rank]
	elif id in ["return","life"]:
		say(TALK.lines("postcard",main.lang,{}),"shop")

## 从棋盘回到选局。刚解开的话光标停在下一局，六局都领完由豆子说一句。
func leave_board() -> void:
	var solved := game.won
	game = null
	note = ""
	var last := ENDGAME.levels().size()-1
	if solved: row = mini(ledger.cleared(),last)
	if solved and ledger.cleared()>last and not ledger.book().get("endgame_over",false):
		ledger.book().endgame_over = true
		main.save_soon()
		say([ENDGAME.TEXT.empty[main.lang]],"shop")

func label(s: String, x: int, y: int, color: Color, limit: int, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	# 整数坐标和天王星字库原生大小。长句按真实字宽截行。
	if font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x>limit:
		var cut := s.length()
		while cut>0 and font.get_string_size(s.left(cut)+"…",HORIZONTAL_ALIGNMENT_LEFT,-1,14).x>limit: cut -= 1
		s = s.left(cut)+"…"
	draw_string(font,Vector2(x,y),s,align,limit,14,color)

func icon(id: String, x: int, y: int, size := 20, tint := Color.WHITE) -> void:
	if not icons.has(id):
		var tex: Texture2D = main.people.law.icon(id)
		if tex==null and id in ["clean_water","river_water"]:
			tex = load("res://planets/art/steal/item_river_water.png")
		icons[id] = tex
	var tex: Texture2D = icons[id]
	if not tex: return
	var k := maxi(1,floori(float(size)/maxf(tex.get_width(),tex.get_height())))
	var extent := tex.get_size()*k
	draw_texture_rect(tex,Rect2((Vector2(x,y)-extent*0.5).round(),extent),false,tint)

func unavailable(item: Array, from_bag := false) -> String:
	var id: String = item[0]
	if from_bag: return item[5]
	if pid=="catch": return ENDGAME.TEXT.locked[main.lang] if int(id)>ledger.cleared() else ""
	if id in LEDGER.GOODS.get(pid,{}) and int(main.eco.has(pid).stock.get(id,0))<1: return ERR.empty
	if id in ["meal","take"] and int(main.eco.has(pid).stock.get("noodles",0))<1: return ERR.empty
	if id in LEDGER.KITS and ledger.book().get(id,false): return ERR.owned
	return ""

func action_rect(i: int) -> Rect2:
	# 文字和点击区域一起躲开两个人，给箭头留固定缩进。
	var hero: float = main.player.feet().x-main.area.origin.x
	var other: float = npc.position.x-main.area.origin.x
	var x := roundi(maxf(hero,other))+42
	var w := 90 if main.lang==0 else 126
	if x>474-w: x = roundi(minf(hero,other))-42-w
	return Rect2(clampi(x,6,474-w),240-20*(actions().size()-i),w,20)

func _choices() -> void:
	var opts := actions()
	for i in opts.size():
		var r := action_rect(i)
		draw_rect(Rect2(r.position,r.size-Vector2(0,1)),board if choice==i else Color(lining,0.95))
		var x := int(r.position.x)
		var y := int(r.position.y)+14
		if choice==i: label(MARK,x+6,y,trim,10)
		label(opts[i],x+19,y,LIGHT if choice==i else muted,int(r.size.x)-22)

# 上半部是货架，下半部按物品栏的真实顺序和堆叠显示。
func bag_cols() -> int:
	return ceili(main.eco.capacity()*0.5)

func slot_rect(i: int, sell: bool) -> Rect2:
	if sell:
		var cols := bag_cols()
		return Rect2(roundi(242-cols*17.5)+i%cols*35,143+floori(float(i)/cols)*28,32,26)
	match pid:
		"gangpo": return Rect2(76+i*37+(14 if i>=2 else 0),62,32,32)
		"manyi": return Rect2(236+i*44,55,37,37)
		"kit": return Rect2(76+i*36+(12 if i>=2 else 0),62,32,32)
		"zhengyi": return Rect2(76+i*51,47,48,47)
		"bet": return Rect2(88+i*109,97,103,62)
		"catch": return Rect2(88+i*51,95,49,74)
		_: return Rect2(90,94+i*25,129,23)

# 两级像素切角，轮廓只用同色系的明暗，避免在室内图外再描黑线。
func _cut(r: Rect2, color: Color) -> void:
	draw_rect(Rect2(r.position+Vector2(0,2),r.size-Vector2(0,4)),color)
	draw_rect(Rect2(r.position+Vector2(2,0),r.size-Vector2(4,0)),color)

func _frame(r: Rect2) -> void:
	_cut(r,seam)
	_cut(r.grow(-1),board)
	draw_rect(Rect2(r.position+Vector2(4,1),Vector2(r.size.x-8,1)),trim)
	for x in [r.position.x+5,r.end.x-8]:
		draw_rect(Rect2(x,r.position.y+5,3,3),seam)
		draw_rect(Rect2(x,r.position.y+5,2,1),trim)

func _well(r: Rect2, selected: bool, occupied: bool) -> void:
	_cut(r,trim if selected else (seam if occupied else lining.lerp(seam,0.46)))
	_cut(r.grow(-2 if selected else -1),highlight if selected else lining.darkened(0.22))
	if selected:
		# 选中时四角加亮，货物没有库存时也能看清光标。
		for x in [r.position.x+2,r.end.x-6]:
			for y in [r.position.y,r.end.y-1]:
				draw_rect(Rect2(x,y,4,1),LIGHT)

func _slot(r: Rect2, id: String, selected: bool, active: bool, count := 1) -> void:
	_well(r,selected,id!="")
	if id=="": return
	var mid := r.get_center()
	icon(id,int(mid.x),int(mid.y),21,Color(1,1,1,1 if active else 0.42))
	if count>1:
		var w := 4+str(count).length()*8
		draw_rect(Rect2(r.end-Vector2(w+2,14),Vector2(w,12)),lining)
		label(str(count),int(r.end.x)-22,int(r.end.y)-3,LIGHT,18,HORIZONTAL_ALIGNMENT_RIGHT)

func _shelf(stock: Array) -> void:
	var x := 74 if pid=="manyi" else 288
	draw_texture_rect_region(room,Rect2(x,47,120,47),SHOPS[pid][1])
	if pid in ["kit","gangpo"]:
		label("随身" if pid=="kit" else "陶器",76,57,muted,76)
		label("零件" if pid=="kit" else "瓦料",160,57,muted,82)
	for i in stock.size():
		var r := slot_rect(i,false)
		var selected := not selling and i==row
		var active := unavailable(stock[i])==""
		if pid=="zhengyi":
			_well(r,selected,true)
			icon(stock[i][3],int(r.get_center().x),61,19,Color.WHITE if active else Color(1,1,1,0.42))
			label(["堂食","端走","青菜","瓜干"][i],int(r.position.x),88,LIGHT if active else muted,48,HORIZONTAL_ALIGNMENT_CENTER)
		else:
			_slot(r,stock[i][3],selected,active)

func _goods() -> void:
	var stock := menu()
	var bag := ledger.inventory(pid)
	if selling and row>=bag.size(): focus_goods(0,false)
	var item: Array = bag[row] if selling else stock[row]
	var blocked := unavailable(item,selling)
	_frame(Rect2(60,14,360,235))
	# 布里衬与上方货架分开，针脚只落在空白处，不占物品的点击范围。
	draw_rect(Rect2(62,114,356,88),lining)
	for x in range(74,406,6):
		draw_rect(Rect2(x,116,3,1),seam)
		draw_rect(Rect2(x,199,3,1),seam)
	_shelf(stock)
	label(TITLES[pid],75,35,trim,215)
	var cash := "%d 元"%ledger.money()
	var width := mini(88,ceili(font.get_string_size(cash,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x))
	icon("coin",379-width,29,12)
	label(cash,302,35,GOLD,88,HORIZONTAL_ALIGNMENT_RIGHT)
	for i in 7:
		draw_rect(Rect2(404+i,25+i,1,1),muted)
		draw_rect(Rect2(410-i,25+i,1,1),muted)
	for y in [42,113,202]: draw_rect(Rect2(73,y,334,1),seam)
	var pocket: String = ["口袋","Pocket","Poche"][main.lang]
	label("%s   %d/%d" % [pocket,main.eco.slots_used(),main.eco.capacity()],75,135,trim if selling else muted,128)
	var prompt: String = ["选中物品出售","Select an item to sell","Choisir un objet à vendre"][main.lang]
	if pid=="zhengyi" and ledger.offer(pid,"clay_bowl")>0:
		prompt = _bowl_text("bowl_pocket")
	label(prompt,206,135,muted,199,HORIZONTAL_ALIGNMENT_RIGHT)
	for i in main.eco.capacity():
		var it: Array = bag[i] if i<bag.size() else []
		_slot(slot_rect(i,true),it[3] if it else "",selling and row==i,it and it[2]>0,it[4] if it else 1)
	var tag := "%d 元"%item[2]
	if blocked!="": tag = "不收" if selling else ("已装备" if blocked==ERR.owned else "售罄")
	elif selling: tag = "收购  "+tag
	label(item[1],75,109,LIGHT,183)
	label(tag,260,109,GOLD if blocked=="" else muted,145,HORIZONTAL_ALIGNMENT_RIGHT)
	var info := note
	if info=="": info = blocked if blocked!="" else description(item[0])
	label(info,71,220,GOLD if confirm else LIGHT,338,HORIZONTAL_ALIGNMENT_CENTER)
	var help := "空格 确认    X 取消" if confirm else "↑↓ 换栏    ←→ 挑选    空格 选择    X 返回"
	label(help,68,241,muted,344,HORIZONTAL_ALIGNMENT_CENTER)

const PITCH := {
	"roof_tile":"漏哪儿补哪儿。别全屋换。",
	"shard_scrap":"装不下整罐？这袋原来也是。",
	"cloth":"包罐子送根绳。绳子得还。",
	"salt":"上釉用的。别让蒸姨拿去煮面。",
	"greens":"现洗的。沙子只剩半斤。",
	"melon_strip":"别拿汤泡，我替你试过了。",
	"copper_bead":"上一位顾客从口袋里抖出来的。"
}

func description(id: String) -> String:
	if pid=="catch":
		var k := int(id)
		if k<ledger.cleared(): return ENDGAME.TEXT.done[main.lang]
		return ENDGAME.TEXT.open[main.lang] % [ENDGAME.count(ENDGAME.layout(k)),ENDGAME.pay(k)]
	if selling and pid=="zhengyi" and id=="clay_bowl": return _bowl_text("bowl_price")
	if selling: return "本店按标价八折收，每次收一件。"
	if id in LEDGER.GOODS.get(pid,{}) and id not in LEDGER.POTS:
		return "还剩 %d 件。%s" % [int(main.eco.has(pid).stock.get(id,0)),PITCH[id]]
	if pid in LEDGER.OTHER:
		var rival := "满姨" if pid=="gangpo" else "缸婆"
		return "还剩 %d 件。%s家卖 %d 元。" % [int(main.eco.has(pid).stock.get(id,0)),rival,ledger.price(LEDGER.OTHER[pid],id)]
	match id:
		"meal": return "吃饱了，下残局能多看一步。"
		"take": return "给鼓楼的咚伯端去。跑快会洒。"
		"lining": return "多两个口袋，买下就缝好。"
		"manual": return "我年轻时抄的。每局残局能看一步。"
		"heads","tails": return "各占一半。猜中赚 50 元。"
		"life": return "砂岩星往返森林星，终身有效。"
		"return": return "砂岩星往返森林星，限一次。"
		_: return BARGAIN[rank_at_gate()]

func _services(rows: Array) -> void:
	var bg: Texture2D = SERVICE_ROOM.get(pid)
	match pid:
		"gate":
			# 票根的锯齿边与本地线路，随还价更新当前报价。
			draw_texture_rect_region(bg,Rect2(229,95,158,72),Rect2(610,0,316,144))
			draw_rect(Rect2(229,95,158,72),Color("28191566"))
			for y in range(96,166,6):
				for x in [229,384]: draw_rect(Rect2(x,y,3,3),board)
			label("砂岩星  →  森林星",232,116,LIGHT,152,HORIZONTAL_ALIGNMENT_CENTER)
			for x in range(238,380,6): draw_rect(Rect2(x,126,3,1),LIGHT)
			var ticket: Array = rows[1 if row==2 else row]
			draw_rect(Rect2(237,134,142,23),DARK)
			label("%s 元" % ticket[2],237,150,GOLD,142,HORIZONTAL_ALIGNMENT_CENTER)
			for i in rows.size():
				var r := slot_rect(i,false)
				if i==row: draw_rect(r,highlight)
				icon(rows[i][3],105,int(r.get_center().y),18)
				label(rows[i][1],122,int(r.position.y)+17,GOLD if i==row else LIGHT,96)
		"bet":
			draw_texture_rect_region(bg,Rect2(307,97,83,62),Rect2(62,64,83,62))
			for i in rows.size():
				var r := slot_rect(i,false)
				draw_rect(r,GOLD if i==row else seam)
				draw_rect(r.grow(-1),highlight if i==row else lining)
				icon("coin",int(r.get_center().x),117,26)
				label(rows[i][1],int(r.position.x),148,LIGHT,103,HORIZONTAL_ALIGNMENT_CENTER)
		"catch":
			# 一局一格，摆着这局新来的那种棋子。没开的压暗，领过的写已领。
			var done := ledger.cleared()
			for i in rows.size():
				var r := slot_rect(i,false)
				_well(r,i==row,i<=done)
				var x := int(r.position.x)
				label(str(i+1),x,109,muted if i!=row else trim,49,HORIZONTAL_ALIGNMENT_CENTER)
				if pieces:
					var cell := ENDGAME.KINDS.find("兵炮马象帅车"[i])
					draw_texture_rect_region(pieces,Rect2(x+9,115,30,30),Rect2(cell*30,0,30,30),Color.WHITE if i<=done else Color(0.42,0.44,0.56))
				label(ENDGAME.TEXT.claimed[main.lang] if i<done else str(ENDGAME.pay(i)),x,162,muted if i!=done else GOLD,49,HORIZONTAL_ALIGNMENT_CENTER)

func _counter() -> void:
	if pid in SHOPS: return _goods()
	var rows := menu()
	var item: Array = rows[row]
	_frame(Rect2(76,60,328,168))
	draw_rect(Rect2(78,193,324,33),lining)
	label(TITLES[pid],89,80,trim,194)
	var cash := "%d 元"%ledger.money()
	var width := mini(94,ceili(font.get_string_size(cash,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x))
	icon("coin",368-width,75,12)
	label(cash,284,80,GOLD,94,HORIZONTAL_ALIGNMENT_RIGHT)
	for i in 7:
		draw_rect(Rect2(389+i,71+i,1,1),muted)
		draw_rect(Rect2(395-i,71+i,1,1),muted)
	for y in [87,192]: draw_rect(Rect2(88,y,304,1),Color(seam,0.65))
	_services(rows)
	var help := "空格 确认    X 取消" if confirm else "空格 选择    X 返回"
	if pid=="gate": help = "仅询价    空格 选择    X 返回"
	if pid=="catch": help = ENDGAME.TEXT.help[main.lang]
	if pid=="bet" and not confirm: help = "每次 50 元    空格 选择    X 返回"
	label(help,88,186,muted,304,HORIZONTAL_ALIGNMENT_CENTER)
	var info := note if note!="" else description(item[0])
	label(info,88,214,GOLD if confirm else LIGHT,304,HORIZONTAL_ALIGNMENT_CENTER)

func _speech() -> void:
	# 按整句量宽，逐字出现时框的位置不跟着跳。换行按真实字宽，机型和票价也能放下。
	var rows: Array[String] = [""]
	for ch in words:
		if font.get_string_size(rows[-1]+ch,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x>238:
			# 英法按词换行；保留行尾空格，逐字显示的计数才和原句一致。
			var split := rows[-1].rfind(" ")+1 if main.lang!=0 else 0
			if ch in "，。？！、”.,?!": split = rows[-1].length()-1
			if split>0:
				var tail_word := rows[-1].substr(split)
				rows[-1] = rows[-1].left(split)
				rows.append(tail_word)
			else:
				rows.append("")
		rows[-1] += ch
	var width := 120
	for text in rows:
		width = maxi(width,ceili(font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x)+28)
	var pos: Vector2 = ((main.player.feet() if mine else npc.position)-main.area.origin).round()
	var h := 32+rows.size()*18
	var x := clampi(roundi(pos.x-width*0.5),6,474-width)
	var y := clampi(roundi(pos.y)-76-h,6,(162 if mode=="proposal" else 206)-h)
	draw_rect(Rect2(x,y,width,h),seam)
	draw_rect(Rect2(x+1,y+1,width-2,h-2),Color(lining,0.96))
	var tail := clampi(int(pos.x),x+10,x+width-10)
	for j in 5: draw_rect(Rect2(tail-5+j,y+h+j,10-2*j,1),lining)
	var speaker: String = ["主角","You","Toi"][main.lang] if mine else npc.spec.name
	if not mine and main.lang!=0:
		speaker = TALK.SPEAKERS[pid][main.lang-1]
	label(speaker,x+10,y+18,LIGHT if mine else trim,width-20)
	var left := floori(letters)
	for i in rows.size():
		label(rows[i].left(maxi(0,left)),x+10,y+37+18*i,LIGHT,width-16)
		left -= rows[i].length()
	if mode=="speech" and letters>=words.length():
		for i in 4: draw_rect(Rect2(x+width-13+i,y+h-10+i,7-i*2,1),GOLD)


func _draw() -> void:
	if pid=="":
		if shared_prompt or not is_instance_valid(npc): return
		var s := "F  和%s说话" % npc.spec.name
		var w := ceili(font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x)+18
		var pos: Vector2 = (npc.position-main.area.origin).round()
		var x := clampi(int(pos.x-w/2.0),4,476-w)
		var y := clampi(int(pos.y)-82,24,226)
		draw_rect(Rect2(x,y-15,w,21),DARK)
		label(s,x+9,y,GOLD,w-15)
		return
	if mode=="speech":
		_speech()
		return
	if mode in ["choice","proposal"]:
		if mode=="proposal" or handoff.is_valid(): _speech()
		_choices()
		return
	if game:
		game.draw()
		return
	_counter()
