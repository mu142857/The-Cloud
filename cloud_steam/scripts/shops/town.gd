extends Node2D
## 槐树下的柜台。F 与 E 分开，老任务、偷窃和进屋都保留。
const LEDGER := preload("res://scripts/shops/ledger.gd")
const PIXEL := preload("res://scripts/steal_text.gd")
const OWNERS := {"缸婆":"gangpo","满姨":"manyi","蒸姨":"zhengyi","豆子":"catch","驼叔":"bet","焦叔":"kit","折跃商人":"gate"}
const TITLES := {"gangpo":"缸婆 · 百缸铺","manyi":"满姨 · 拉坯铺","zhengyi":"蒸姨 · 面馆","catch":"豆子 · 接陶片","bet":"驼叔 · 猜正反","kit":"焦叔 · 窑边杂货","gate":"折跃商人 · 陶瓦镇加盟店"}
const GREET := {
	"gangpo":"满姨说她的罐子轻。可不，少了一半的泥！",
	"manyi":"缸婆家的罐子倒是结实。你背得动吗？",
	"zhengyi":"坐下吃还是带走？带走可别端着跑。",
	"catch":"接住了算你的！没接住，我再抛一回。",
	"bet":"花纹算正面。猜中净赚五十，猜错赔五十。",
	"kit":"窑边捡来的边角料，缝缝补补挺好用。",
	"gate":"欢迎光临！您是来办卡的吧？"}
const STORY := [
	"奥斯卡星际运输责任有限公司，陶瓦镇加盟店。",
	"本公司不受政府监管。逃犯也尽管放心坐！",
	"主角　那你怎么还这么穷？",
	"我这是加盟店，自负盈亏。",
	"这台奥斯卡穿越机ZPB-r9015，用几次就坏。",
	"镇上一半人连去趟集市的路费都舍不得。",
	"总部每月还要收我三千二百元加盟费！",
	"我问过解约。光解约费就得十二万。",
	"……所以，您办张终身票吧？"]
const POSTCARD := [
	"森林站还没通。先给您留这个价，不收钱。",
	"主角　万一你们把我送错星球呢？",
	"主角　有限责任公司，总得赔点吧？",
	"您念反了。我们是责任有限公司。",
	"大奥斯卡说，有限的是责任。",
	"主角　真有人被送错过？",
	"有个客人给我寄过一张明信片。",
	"说那地方连条街都没有，问我怎么回来。",
	"主角　后来呢？",
	"今年又寄来一张。",
	"他当上市长了。"]
const PRICES := [15999,3500,3300,3200]
const BARGAIN := ["统一售价，谢绝还价。","三千？您能坐到我死！三千五。","三千三！就当我今天没开张。","三千二！因为马上到月底了……"]
const ERR := {"poor":"钱不够。豆子接陶片的游戏不收钱。","empty":"卖完啦。明早再来。","broke":"今天能收的都收了，明天再来吧。","owned":"这件已经装上了。","no_goods":"只收普通陶器，礼物和赃物请自己留着。","bag_full":"大衣装不下，钱和货都没动。"}
const DARK := Color("261820")
const PANEL := Color("40272a")
const LIGHT := Color("ffe9bc")
const GOLD := Color("ffbd69")
const MUTED := Color("deb394")
const JADE := Color("a2d6ac")
var main: Node
var ledger: LEDGER
var npc: Node2D
var pid := ""
var row := 0
var selling := false
var note := ""
var page := -1
var lines := STORY
var playing := false
var phase := 0.0
var confirm := false
var icons := {}
var portrait: Texture2D
var face_rect := Rect2()
var face_at := Vector2()
var font := PIXEL.font()

func setup(host: Node) -> void:
	main = host
	ledger = LEDGER.new(host.eco)
	name = "镇上买卖"
	process_mode = Node.PROCESS_MODE_ALWAYS
	z_index = 100
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	main.ui.add_child(self)
	for id in ["jar","clay_bowl","cloth","shard","coin","noodles","commute_card","spring","button","copper_bead"]:
		icons[id] = load("res://art/items/"+id+".png")
	if "--shoptest" in OS.get_cmdline_user_args():
		var t: Node = load("res://scripts/shops/check.gd").new()
		add_child(t)
		t.call_deferred("run",self)

func nearby() -> Node2D:
	if main.busy or main.area==null or main.area.town==null or main.area.id!="sand": return null
	var p: CharacterBody2D = main.player
	if p.state!="ground" or p.locked or p.frozen or p.carried or p.hands or p.brim or p.stun>0: return null
	var at: Vector2 = p.feet()
	var best := 46.0
	var found: Node2D
	for n in main.residents:
		if not is_instance_valid(n) or n.is_queued_for_deletion() or not n.is_visible_in_tree(): continue
		if not OWNERS.has(n.spec.get("name","")): continue
		var d: Vector2 = n.position-at
		if absf(d.x)>=best or absf(d.y)>19: continue
		if n.spec.has("house"):
			if not main.area.town.inside(n.spec.house): continue
		elif main.area.town.indoors(at): continue
		best = absf(d.x)
		found = n
	return found

func _process(dt: float) -> void:
	if pid=="":
		var target: Node2D = null if get_tree().paused else nearby()
		if target==null and npc==null and not visible: return
		visible = target!=null
		npc = target
	elif playing:
		phase = fposmod(phase+dt*0.76,1.0)
	else: return
	queue_redraw()

func open(n: Node2D) -> void:
	if n==null or pid!="" or get_tree().paused: return
	npc = n
	visible = true
	pid = OWNERS[n.spec.name]
	row = 0
	page = -1
	confirm = false
	selling = false
	note = GREET[pid]
	if pid in LEDGER.OTHER and ledger.book().get("visits_"+pid,0)>0:
		note = "又来啦？对面没少说我坏话吧。"
	if pid in LEDGER.OTHER and ledger.price(pid,"jar")<LEDGER.POTS.jar:
		note = "她那罐子也值三百？我只收二百七。"
	if pid=="gate": note = BARGAIN[rank_at_gate()]
	var path := "res://art/patrol/%s/%s" % [n.spec.who,n.spec.who]
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path+".json"))
	portrait = load(path+".png")
	face_rect = Rect2(0,0,info.frame[0],info.frame[1])
	face_at = Vector2(info.anchor[0],info.anchor[1])
	get_tree().paused = true
	queue_redraw()

func close() -> void:
	pid = ""
	npc = null
	playing = false
	portrait = null
	get_tree().paused = false
	queue_redraw()

func _exit_tree() -> void:
	if pid!="": get_tree().paused = false

func rank_at_gate() -> int:
	return clampi(int(ledger.book().get("sand_forest_deal",0)),0,3)

func menu() -> Array:
	match pid:
		"gangpo","manyi":
			var rows := []
			for id in LEDGER.POTS:
				var price := ledger.offer(pid,id) if selling else ledger.price(pid,id)
				rows.append([id,main.eco.item_name(id),price,id])
			return rows
		"zhengyi":
			var meal_price := ledger.price(pid,"noodles")
			return [["meal","堂食",meal_price,"noodles"],["take","端走",meal_price,"noodles"]]
		"kit": return [["lining","内衬口袋",400,"cloth"],["glove","接片手套",250,"button"]]
		"catch": return [["catch","接陶片",0,"shard"]]
		"bet": return [["heads","押正面",50,"coin"],["tails","押反面",50,"coin"]]
		"gate": return [["return","往返票",2999,"commute_card"],["life","单线终身票",PRICES[rank_at_gate()],"commute_card"],["haggle","砍价",0,"coin"],["why","你怎么这么穷？",0,"spring"]]
	return []

func _input(event: InputEvent) -> void:
	if not event is InputEventKey or not event.pressed or event.echo: return
	var key: Key = event.physical_keycode if event.physical_keycode else event.keycode
	if pid=="":
		if key!=KEY_F or get_tree().paused: return
		var target := nearby()
		if target==null: return
		open(target)
	else: key_down(key)
	get_viewport().set_input_as_handled()
	queue_redraw()

func key_down(key: Key) -> void:
	if key in [KEY_ESCAPE,KEY_X,KEY_F]:
		if playing or confirm or page>=0:
			playing = false
			confirm = false
			page = -1
			note = GREET[pid]
		else: close()
		return
	var accept := key in [KEY_E,KEY_SPACE,KEY_ENTER,KEY_KP_ENTER]
	if page>=0:
		if accept:
			page += 1
			if page==lines.size():
				page = -1
				note = BARGAIN[rank_at_gate()]
		return
	if playing:
		if accept: _catch()
		return
	if key in [KEY_LEFT,KEY_RIGHT,KEY_A,KEY_D] and pid in LEDGER.OTHER:
		selling = not selling
		confirm = false
		note = "照今天的卖价，八折收。" if selling else GREET[pid]
	elif key in [KEY_UP,KEY_DOWN,KEY_W,KEY_S]:
		row = posmod(row+(-1 if key in [KEY_UP,KEY_W] else 1),menu().size())
		confirm = false
		note = GREET[pid]
	elif accept:
		var item: Array = menu()[row]
		if pid in LEDGER.OTHER and not selling and not main.eco.has(pid).stock.has(item[0]):
			note = ERR.empty
		elif pid!="gate" and item[2]>0 and not confirm:
			confirm = true
			note = "再按一次确认%s　%s 元" % ["卖出" if selling else "下注" if pid=="bet" else "支付",item[2]]
		else:
			confirm = false
			_choose(item[0])

func _receipt(result: Dictionary, text: String) -> void:
	note = text if result.ok else ERR.get(result.why,"这笔暂时做不了。")
	if result.ok:
		main.people.law.sfx("pickup")
		main.save_soon()

func _choose(id: String) -> void:
	if pid in LEDGER.OTHER:
		var result := ledger.trade(pid,id,selling,not main.flag("gang_bell_given"))
		_receipt(result,"收好，%+d 元。%s" % [result.get("amount",0),"" if selling else "对面又得降价了！"])
	elif pid=="kit":
		_receipt(ledger.equip(id),"缝好了，已经穿在身上。")
	elif pid=="bet":
		var r := ledger.toss(row)
		_receipt(r,"%s朝上！这局你%s 50 元。" % ["正面" if r.get("side")==0 else "反面","赢了" if r.get("amount",0)>0 else "输了"])
	elif pid=="catch":
		playing = true
		phase = 0.0
		note = "陶片落进亮格时按空格。"
	elif pid=="zhengyi":
		var kitchen: Node = main.area.get_node_or_null("一碗热面")
		if not main.eco.has(pid).stock.has("noodles"):
			note = ERR.empty
			return
		if id=="take" and (kitchen==null or not kitchen.can_order(npc)):
			note = "先在客栈睡一晚，再空着手来端面。"
			return
		if id=="meal" and ledger.book().get("fed",false):
			note = "吃饱啦。去找豆子接陶片吧。"
			return
		var r := ledger.trade(pid,"noodles",false)
		if r.ok:
			if id=="meal": ledger.book().fed = true
			else: kitchen.serve_order(npc)
		_receipt(r,"吃饱了，下次接陶片的亮格加宽。")
		if r.ok and id=="take": close()
	elif id=="why":
		lines = STORY
		page = 0
	elif id=="haggle":
		var rank := mini(3,rank_at_gate()+1)
		ledger.book().sand_forest_deal = rank
		main.eco.changed.emit()
		note = BARGAIN[rank]
	elif id in ["return","life"]:
		lines = POSTCARD
		page = 0

func margin() -> float:
	return 0.075+(0.045 if ledger.book().get("glove",false) else 0.0)+(0.075 if ledger.book().get("fed",false) else 0.0)

func _catch() -> void:
	playing = false
	var win := absf(phase-0.5)<=margin()
	if win:
		var r := ledger.deposit(100)
		if not r.ok:
			_receipt(r,"")
			return
	ledger.book().fed = false
	main.eco.changed.emit()
	note = "接住啦！这串陶片归你了。  +100 元" if win else "哎呀，差了一点。再试一次？"

func label(s: String, x: int, y: int, color: Color, limit: int, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	# 整数坐标和天王星字库原生大小。长句按真实字宽截行。
	if font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x>limit:
		var cut := s.length()
		while cut>0 and font.get_string_size(s.left(cut)+"…",HORIZONTAL_ALIGNMENT_LEFT,-1,14).x>limit: cut -= 1
		s = s.left(cut)+"…"
	draw_string(font,Vector2(x,y),s,align,limit,14,color)

func icon(id: String, x: int, y: int) -> void:
	var tex: Texture2D = icons[id]
	var k := maxi(1,floori(24.0/maxf(tex.get_width(),tex.get_height())))
	var size := tex.get_size()*k
	draw_texture_rect(tex,Rect2((Vector2(x,y)-size*0.5).round(),size),false)

func details(id: String) -> Array:
	if pid in LEDGER.OTHER:
		var other: String = LEDGER.OTHER[pid]
		var shop: String = "满姨" if other=="manyi" else "缸婆"
		var stock := int(main.eco.has(pid).stock.get(id,0))
		return ["店里 %d 件　可卖 %d 件" % [stock,ledger.clean(id)],
			"本店标价　%d 元" % ledger.price(pid,id),
			"八折回收　%d 元" % ledger.offer(pid,id),
			"对面%s　%d 元" % [shop,ledger.price(other,id)]]
	match id:
		"meal": return ["一碗热面","下次接陶片时","接取范围加宽。","吃饱后不能叠加。"]
		"take": return ["端去鼓楼给咚伯。","住过客栈才能端走。","慢走，跑快会洒。","凉了能回来热。"]
		"lining","glove": return ["大衣多两个口袋" if id=="lining" else "接陶片的范围加宽","买下自动穿戴。","","已装备" if ledger.book().get(id,false) else "限购一件"]
		"heads","tails": return ["每次押 50 元","两面各有一半机会","猜对连本拿回 100","猜错扣掉本金。"]
		"catch": return ["空格接住陶片","接住赚一串陶片","没接住不扣钱","可重复游玩"]
		_: return ["砂岩星　往返　森林星","出发站与接收站分开","终身票仅限这条线","筹备中　只询价"]

func _draw() -> void:
	if pid=="":
		if not is_instance_valid(npc): return
		var s := "F  "+str(TITLES[OWNERS[npc.spec.name]])
		var w := ceili(font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x)+18
		var pos: Vector2 = (npc.position-main.area.origin).round()
		var x := clampi(int(pos.x-w/2.0),4,476-w)
		var y := clampi(int(pos.y)-82,24,226)
		draw_rect(Rect2(x,y-15,w,21),DARK)
		label(s,x+9,y,GOLD,w-15)
		return
	draw_rect(Rect2(0,0,480,270),Color(DARK,0.62))
	draw_rect(Rect2(16,10,448,248),DARK)
	draw_rect(Rect2(16,10,448,3),GOLD)
	draw_rect(Rect2(19,14,442,53),PANEL)
	draw_texture_rect_region(portrait,Rect2(Vector2(54,69)-face_at,face_rect.size),face_rect)
	label(TITLES[pid],92,35,GOLD,222)
	label("%d 元"%ledger.money(),306,35,LIGHT,142,HORIZONTAL_ALIGNMENT_RIGHT)
	label(lines[page] if page>=0 else note,92,57,LIGHT,361)
	if playing:
		var span := margin()*370.0
		draw_rect(Rect2(55,139,370,7),PANEL)
		draw_rect(Rect2(roundf(240-span),133,roundf(span*2),19),GOLD)
		icon("shard",roundi(55+phase*370),142)
		label("接住一串　+100 元",22,194,LIGHT,436,HORIZONTAL_ALIGNMENT_CENTER)
	elif page>=0:
		icon("commute_card",240,109)
		label("奥斯卡星际运输责任有限公司",20,153,GOLD,440,HORIZONTAL_ALIGNMENT_CENTER)
		label("奥斯卡穿越机ZPB-r9015",20,181,MUTED,440,HORIZONTAL_ALIGNMENT_CENTER)
	else:
		var pottery := pid in LEDGER.OTHER
		label(("←  卖出  →" if selling else "←  买入  →") if pottery else "挑选",33,87,GOLD,174)
		label("大衣　%d / %d 格"%[main.eco.slots_used(),main.eco.capacity()],240,87,MUTED,208,HORIZONTAL_ALIGNMENT_RIGHT)
		var rows := menu()
		for i in rows.size():
			var option: Array = rows[i]
			var y := 108+i*30
			var active := i==row
			var ink := DARK if active else LIGHT
			draw_rect(Rect2(29,y-14,221,28),GOLD if active else PANEL)
			icon(option[3],48,y)
			label(option[1],67,y+5,ink,122)
			if option[2]>0:
				var cost := str(option[2])+" 元"
				if pottery and not selling and not main.eco.has(pid).stock.has(option[0]): cost = "售罄"
				if pid=="kit" and ledger.book().get(option[0],false): cost = "已装备"
				if pid=="zhengyi" and not main.eco.has(pid).stock.has("noodles"): cost = "售罄"
				label(cost,165,y+5,ink,74,HORIZONTAL_ALIGNMENT_RIGHT)
		var information := details(rows[row][0])
		for i in information.size():
			label(information[i],267,116+i*29,JADE if i==3 else LIGHT,187)
	draw_rect(Rect2(29,222,422,1),PANEL)
	var controls := "空格 接住　　X 放弃" if playing else "空格 继续　　X 返回" if page>=0 else "空格 确认　　X 取消" if confirm else "↑↓ 挑选　 空格 选定　 X 离开"
	label(controls,23,244,MUTED,434,HORIZONTAL_ALIGNMENT_CENTER)
