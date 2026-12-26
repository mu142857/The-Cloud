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
const DARK := Color("191c20",0.94)
const PANEL := Color("354039")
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
var lines: Array = []
var playing := false
var phase := 0.0
var confirm := false
var icons := {}
var portrait: Texture2D
var face_rect := Rect2()
var face_at := Vector2()
var face_cols := 1
var font := PIXEL.font()

# Jam 版的说话顺序。话框只管说话，底栏只在选行动时出现。
const CHAT := {
	"gangpo":["主角　满姨说你的罐子太重。","我家老头走的时候，带走了两床被子。","罐子一个都没带。","主角　背不动？","嗯。我特意烧的。"],
	"manyi":["主角　你俩天天打价格战，不亏吗？","上个月缸婆烧坏一窑，赔了不少。","主角　那你赚了？","我买下来了。","主角　为什么？","……你到底买不买罐子？"],
	"zhengyi":["主角　门口那碗面怎么没人吃？","给夜里回来的人留的。","主角　要是没人回来呢？","那我就吃夜宵。"],
	"catch":["主角　你这么送陶片，不心疼？","我爹说了，练准头比挣钱要紧。","主角　你爹是谁？","你先答应我，不跟他说我拿什么练的。"],
	"bet":["主角　这枚陶片两面一样吗？","当然不一样！","主角　给我看看。","……咱们换一枚。"],
	"kit":["主角　你这口袋缝得够深吗？","上一个客人回来找我，说钱丢了。","主角　破了？","没。他把胳膊伸到底，摸出去年丢的钥匙。"],
	"gate":STORY}
const SERVICE := {"gate":"问票价","catch":"接陶片","bet":"猜正反","zhengyi":"点面"}
var mode := ""
var after_speech := ""
var choice := 0
var letters := 0.0
var words := ""
var mine := false
var remembered := [false,false]
var handoff := Callable()

# 老的 E 递罐和端面仍播原动作，先由店主说出交易条件。
func offer_handoff(person: Node2D, question: String, deliver: Callable) -> void:
	if pid!="" or get_tree().paused or not is_instance_valid(person): return
	open(person)
	handoff = deliver
	say([question])


func actions() -> Array:
	if handoff.is_valid(): return ["成交","算了"]
	var a := ["对话",SERVICE.get(pid,"交易")]
	if pid in ["gangpo","manyi","zhengyi"] and not main.eco.steal_list(pid).is_empty():
		a.append("偷窃")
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
	match options[choice]:
		"离开","算了": close()
		"成交":
			var deliver := handoff
			close()
			deliver.call()
		"对话": say(CHAT[pid])
		"偷窃":
			var law: Node = main.people.law
			if law._lamp(main.player.feet())!=null:
				say(["主角　灯快扫过来了，先等等。"])
				return
			var owner := pid
			var pos := npc.position
			var look := [portrait,face_rect,face_at,face_cols]
			close()
			law.steal_from_counter(owner,pos,look)
		_:
			row = 0
			selling = false
			note = BARGAIN[rank_at_gate()] if pid=="gate" else ""
			mode = "shop"

func handle_conversation(key: Key, accept: bool, back: bool) -> void:
	if mode=="speech":
		if back and handoff.is_valid():
			close()
			return
		if back or (accept and letters>=words.length() and page+1>=lines.size()):
			page = -1
			mode = after_speech
			choice = 0
		elif accept:
			if letters<words.length(): letters = words.length()
			else: start_line(page+1)
		return
	if back: close()
	elif accept: select_action()
	elif key in [KEY_LEFT,KEY_UP,KEY_A,KEY_W,KEY_RIGHT,KEY_DOWN,KEY_D,KEY_S]:
		choice = posmod(choice+(-1 if key in [KEY_LEFT,KEY_UP,KEY_A,KEY_W] else 1),actions().size())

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
	elif mode=="speech":
		letters = minf(words.length(),letters+dt*21.0)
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
	if pid=="gate": note = "不查证件。逃犯也放心坐！您是来办卡的吧？"
	choice = 0
	remembered = [main.hint.visible,main.prompt.visible]
	main.hint.hide()
	main.prompt.hide()
	say([note])
	note = ""
	if pid not in ["gangpo","manyi","zhengyi"]:
		get_tree().paused = true
		queue_redraw()
		return
	var path := "res://art/patrol/%s/%s" % [n.spec.who,n.spec.who]
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path+".json"))
	portrait = load(path+".png")
	face_rect = Rect2(0,0,info.frame[0],info.frame[1])
	face_at = Vector2(info.anchor[0],info.anchor[1])
	face_cols = int(info.cols)
	get_tree().paused = true
	queue_redraw()

func close() -> void:
	main.hint.visible = remembered[0]
	main.prompt.visible = remembered[1]
	mode = ""
	page = -1
	pid = ""
	npc = null
	playing = false
	portrait = null
	handoff = Callable()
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
		"gate": return [["return","往返票",2999,"commute_card"],["life","单线终身票",PRICES[rank_at_gate()],"commute_card"],["haggle","砍价",0,"coin"]]
	return []

func _input(event: InputEvent) -> void:
	if pid!="" and event is InputEventMouseButton and event.pressed:
		var at: Vector2 = event.position
		if event.button_index==MOUSE_BUTTON_RIGHT: key_down(KEY_ESCAPE)
		elif event.button_index==MOUSE_BUTTON_LEFT:
			if mode=="speech" or playing: key_down(KEY_SPACE)
			elif mode=="choice" and at.y>=204 and at.y<244:
				for i in actions().size():
					if action_rect(i).has_point(at):
						choice = i
						select_action()
						break
			elif mode=="shop":
				if pid in LEDGER.OTHER and Rect2(30,90,224,24).has_point(at): key_down(KEY_LEFT)
				elif at.x>=30 and at.x<254 and at.y>=117 and at.y<117+menu().size()*29:
					var selected := floori((at.y-117)/29.0)
					if row!=selected: confirm = false
					row = selected
					key_down(KEY_SPACE)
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
	else: key_down(key)
	get_viewport().set_input_as_handled()
	queue_redraw()

func key_down(key: Key) -> void:
	var back := key in [KEY_ESCAPE,KEY_X,KEY_F]
	var accept := key in [KEY_E,KEY_SPACE,KEY_ENTER,KEY_KP_ENTER,KEY_Z]
	if mode!="shop":
		handle_conversation(key,accept,back)
		return
	if back:
		if not playing and not confirm:
			mode = "choice"
			choice = 0
		playing = false
		confirm = false
		note = ""
		return
	if playing:
		if accept: _catch()
		return
	if key in [KEY_LEFT,KEY_RIGHT,KEY_A,KEY_D] and pid in LEDGER.OTHER:
		selling = not selling
		confirm = false
		note = ""
	elif key in [KEY_UP,KEY_DOWN,KEY_W,KEY_S]:
		row = posmod(row+(-1 if key in [KEY_UP,KEY_W] else 1),menu().size())
		confirm = false
		note = ""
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
	elif id=="haggle":
		var rank := mini(3,rank_at_gate()+1)
		ledger.book().sand_forest_deal = rank
		main.eco.changed.emit()
		note = BARGAIN[rank]
	elif id in ["return","life"]:
		say(POSTCARD,"shop")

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

func action_rect(i: int) -> Rect2:
	var count := actions().size()
	return Rect2(240-count*45+i*90,204,90,40)

func _speech() -> void:
	# 按整句量宽，逐字出现时框的位置不跟着跳。换行按真实字宽，机型和票价也能放下。
	var rows: Array[String] = [""]
	for ch in words:
		if font.get_string_size(rows[-1]+ch,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x>238:
			rows.append("")
		rows[-1] += ch
	var width := 120
	for text in rows:
		width = maxi(width,ceili(font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x)+28)
	var pos: Vector2 = ((main.player.feet() if mine else npc.position)-main.area.origin).round()
	var h := 32+rows.size()*18
	var x := clampi(roundi(pos.x-width*0.5),6,474-width)
	var y := clampi(roundi(pos.y)-76-h,6,206-h)
	draw_rect(Rect2(x,y,width,h),DARK)
	var tail := clampi(int(pos.x),x+10,x+width-10)
	for j in 5: draw_rect(Rect2(tail-5+j,y+h+j,10-2*j,1),DARK)
	label("主角" if mine else npc.spec.name,x+10,y+18,JADE if mine else GOLD,width-20)
	var left := floori(letters)
	for i in rows.size():
		label(rows[i].left(maxi(0,left)),x+10,y+37+18*i,LIGHT,width-16)
		left -= rows[i].length()
	if letters>=words.length():
		for i in 4: draw_rect(Rect2(x+width-13+i,y+h-10+i,7-i*2,1),GOLD)
	footer("空格　继续　　　X　取消" if handoff.is_valid() else "空格　继续　　　X　跳过")

func footer(text: String) -> void:
	var w := ceili(font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x)+18
	var x := floori((480-w)*0.5)
	draw_rect(Rect2(x,241,w,22),DARK)
	label(text,x,257,MUTED,w,HORIZONTAL_ALIGNMENT_CENTER)

func _draw() -> void:
	if pid=="":
		if not is_instance_valid(npc): return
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
	if mode=="choice":
		var opts := actions()
		draw_rect(Rect2(action_rect(0).position,Vector2(90*opts.size(),37)),DARK)
		for i in opts.size():
			var rect := action_rect(i)
			if choice==i:
				draw_rect(Rect2(rect.position+Vector2(9,32),Vector2(72,2)),GOLD)
			label(opts[i],int(rect.position.x),228,GOLD if choice==i else LIGHT,90,HORIZONTAL_ALIGNMENT_CENTER)
		footer("方向键　选择　　　空格　确认　　　X　离开")
		return
	if playing:
		var span := margin()*370.0
		draw_rect(Rect2(34,181,412,56),DARK)
		label("陶片进亮格时按空格",34,200,LIGHT,412,HORIZONTAL_ALIGNMENT_CENTER)
		draw_rect(Rect2(55,215,370,7),PANEL)
		draw_rect(Rect2(roundf(240-span),209,roundf(span*2),19),GOLD)
		icon("shard",roundi(55+phase*370),218)
		footer("空格　接住　　　X　放弃")
		return
	# 只占下方，保留街景。不在店名旁边重复放头像和对白。
	var pottery := pid in LEDGER.OTHER
	var rows := menu()
	draw_rect(Rect2(20,63,440,172),DARK)
	label(TITLES[pid],34,83,GOLD,260)
	label("%d 元"%ledger.money(),294,83,LIGHT,150,HORIZONTAL_ALIGNMENT_RIGHT)
	draw_rect(Rect2(34,90,410,1),Color(MUTED,0.38))
	label(("←  卖出  →" if selling else "←  买入  →") if pottery else "挑选",36,108,GOLD,182)
	label("大衣　%d / %d 格"%[main.eco.slots_used(),main.eco.capacity()],240,108,MUTED,204,HORIZONTAL_ALIGNMENT_RIGHT)
	for i in rows.size():
		var option: Array = rows[i]
		var y := 131+i*29
		if i==row:
			draw_rect(Rect2(30,y-14,224,28),PANEL)
			draw_rect(Rect2(30,y-14,2,28),GOLD)
		icon(option[3],50,y)
		var ink := GOLD if i==row else LIGHT
		label(option[1],68,y+5,ink,95)
		if option[2]>0:
			var cost := str(option[2])+" 元"
			if pottery and not selling and not main.eco.has(pid).stock.has(option[0]): cost = "售罄"
			if pid=="kit" and ledger.book().get(option[0],false): cost = "已装备"
			if pid=="zhengyi" and not main.eco.has(pid).stock.has("noodles"): cost = "售罄"
			label(cost,163,y+5,ink,84,HORIZONTAL_ALIGNMENT_RIGHT)
	var info := details(rows[row][0])
	for i in info.size(): label(info[i],269,133+i*22,JADE if i==3 else LIGHT,184)
	if note!="": label(note,30,226,GOLD if confirm else LIGHT,420,HORIZONTAL_ALIGNMENT_CENTER)
	footer("空格　确认　　　X　取消" if confirm else "↑↓　挑选　　　空格　选定　　　X　返回")
