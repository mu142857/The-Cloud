extends Node
## 仅 --shoptest。真实场景、模拟柜台按键、仅内存经济档。
var failed := 0
var shop: Node
func check(yes: bool, what: String) -> void:
	print("SHOP ","OK " if yes else "FAIL ",what)
	if not yes: failed += 1

func press(key: Key) -> void:
	for held in [true,false]:
		var event := InputEventKey.new()
		event.keycode = key
		event.physical_keycode = key
		event.pressed = held
		get_viewport().push_input(event,true)

func visit(person: String) -> bool:
	var main: Node = shop.main
	for c in main.people.cast:
		if c.spec.get("name","")!=person: continue
		main.player.place(Vector2(c.spec.at,c.spec.y-1))
		main.snap_cam()
		for i in 12: await get_tree().physics_frame
		if not is_instance_valid(c.node): return false
		if c.spec.has("house"):
			main.area.town.enter(c.spec.house)
			for i in 48: await get_tree().physics_frame
		var target: Node2D = shop.nearby()
		if target!=c.node:
			print("SHOP near ",person," at ",main.player.position," vs ",c.node.position," status ",main.player.state," chosen ",target)
			return false
		var clock: float = main.clock
		var tick: float = main.player.look._t
		press(KEY_F)
		for frame in 4: await get_tree().process_frame
		check(not get_tree().paused and main.clock>clock and main.player.look._t>tick and main.busy and main.player.frozen,"live dialogue "+person)
		check(shop.mode=="speech" and shop.page==0 and not main.hint.visible,"speech before menu "+person)
		press(KEY_SPACE)
		check(shop.mode=="speech" and shop.letters>=shop.words.length(),"reveal "+person)
		press(KEY_SPACE)
		for i in range(1,shop.lines.size()):
			press(KEY_SPACE)
			press(KEY_SPACE)
		check(shop.mode=="choice" and shop.choice==0,"choice "+person)
		var first: Rect2 = shop.action_rect(0)
		var second: Rect2 = shop.action_rect(1)
		check(first.position.x==second.position.x and first.end.y<=second.position.y,"vertical choices "+person)
		if shop.pid=="zhengyi":
			check(shop.actions()==["点面","偷窃","离开"],"one noodle counter")
		else:
			press(KEY_SPACE)
			check(shop.page==0 and shop.mode=="speech" and not shop.lines.is_empty() and shop.story_key.ends_with("_"+shop.pid),"chat "+person)
			for i in shop.lines.size()*2: press(KEY_SPACE)
			check(shop.mode=="choice" and shop.ledger.book().has("heard_"+shop.pid),"back from chat "+person)
			press(KEY_DOWN)
		press(KEY_SPACE)
		clock = main.clock
		for frame in 4: await get_tree().process_frame
		return shop.pid!="" and not get_tree().paused and main.busy and main.clock>clock and shop.mode=="shop"
	return false

# 检查每个实物能否从包口瞄到，考虑墙和夹层反弹，也考虑其它物品的遮挡。
func check_paths(g: Control) -> void:
	var hits := {}
	for deg in range(-171, -8):
		var tr: Dictionary = g._trace(Vector2.from_angle(deg_to_rad(deg)),g.MAX_BOUNCE+1,0.0)
		if tr.hit>=0: hits[tr.hit] = int(hits.get(tr.hit,0))+1
	for i in g._items.size():
		var it: Dictionary = g._items[i]
		check(hits.get(i,0)>=2 and g._tex[it.id]!=null,"reachable %s %s %s (%d angles)" % [g.owner_id,it.id,it.pos,hits.get(i,0)])

# 先试一句说漏嘴的回答，再重开这一局做按键测试。货卖掉了也要能伸手查包。
func check_reply(g: Control) -> void:
	for q: Dictionary in g._talk.questions:
		for i in q.opts.size():
			var option: Dictionary = q.opts[i]
			if not option.has("inspect"): continue
			g._q = q
			g._opts = q.opts.duplicate()
			g._sel = i
			g._choose()
			g._chat_tick(0.71)
			check(g._inspect == option.inspect and g._reach_wait>0,"reply warns before reaching "+g.owner_id)
			for frame in 86: g._reach_tick(1.0/60.0)
			check(g._reach=="in","reach after reply "+g.owner_id)
			for it: Dictionary in g._items:
				if it.id==option.inspect:
					check(it.pos.distance_to(g._rp_to)<14,"reaches named item "+it.id)
					break
			g.open()
			return
	check(false,"missing pocket reply "+g.owner_id)

# 只借用本次测试的柜台记录。未经历过的事不能问，经历过的事一局只先问一次。
func check_memory(g: Control) -> void:
	var book: Dictionary = shop.ledger.book()
	var saved := book.duplicate(true)
	book.erase("paving")
	book.erase("supper")
	g._next_talk()
	check(not g._q.has("memory"),"no premature question "+g.owner_id)
	for event in (["supper"] if g.owner_id=="zhengyi" else ["signed","quiet"]):
		if event=="supper": book.supper = true
		else: book.paving = event
		g.open()
		g._next_talk()
		check(g._q.get("memory","")==event,"remember "+g.owner_id+" "+event)
		g._next_talk()
		check(not g._q.has("memory"),"no repeat or other branch "+g.owner_id)
	book.clear()
	book.merge(saved)
	g.open()

func try_theft(owner: String) -> void:
	var m: Node = shop.main
	var law: Node = m.people.law
	press(KEY_ESCAPE)
	check(shop.actions().has("偷窃"),"theft choice "+owner)
	for i in shop.actions().find("偷窃"): press(KEY_DOWN)
	var at: Vector2 = shop.npc.position
	shop.npc.position.x += 100
	press(KEY_ENTER)
	shop.npc.position = at
	check(law.game==null and shop.mode=="speech" and m.busy,"out of reach "+owner)
	press(KEY_ESCAPE)
	for i in shop.actions().find("偷窃"): press(KEY_DOWN)
	press(KEY_ENTER)
	check(law.game!=null and law.game.owner_id==owner and not get_tree().paused,"theft opens real inventory "+owner)
	if not law.game: return
	var g: Control = law.game
	check_paths(g)
	g._set_mode("play")
	g._q = g._talk.questions[0]
	g._say_line(g._q.q,g._q.act)
	g._chat_go("ask")
	var left: float = g._time
	var attention: float = g._attn
	for i in 180:
		g._say_tick(0.1)
		g._play_tick(0.1)
	check(g._chat=="pick" and g._say!="" and g._opts.size()==3 and g._sel==0,"read for 18 seconds "+owner)
	check(g._time==left and g._attn==attention,"idle reading is free "+owner)
	press(KEY_DOWN)
	press(KEY_ENTER)
	check(g._chat=="said" and g._sel==1,"manual choice "+owner)
	g.open()
	check_memory(g)
	check_reply(g)
	if owner == "gangpo":
		var qa := preload("res://planets/scripts/law_selftest.gd").new()
		qa.main = m
		var before: int = m.fails
		qa._check_talks(g)
		check(m.fails == before, "shop talk fits and uses available glyphs")
		qa.free()
	for part: String in g.BUST:
		var tex: Texture2D = g._tex.get(part)
		check(tex!=null and tex.resource_path==g.NEW+owner+"/"+part+".png","portrait "+owner+" "+part)
	for i in 150:
		await get_tree().physics_frame
		if law.game==null or law.game.mode=="play": break
	check(law.game!=null and law.game.mode=="play","theft playable "+owner)
	press(KEY_SPACE)
	for i in 8: await get_tree().physics_frame
	check(law.game!=null and law.game._hook!="idle","theft reaches "+owner)
	# 同一段出手，分别模拟被抓手、被灯照到、没得手就收回。
	var notices := [0]
	var on_change := func(): notices[0] += 1
	m.eco.changed.connect(on_change)
	if owner=="gangpo":
		g._reach_in()
		g._catch()
		for i in g.TUG_N: press(KEY_LEFT if i%2==0 else KEY_RIGHT)
		check(g._hook!="caught", "escaped grip")
	elif owner=="manyi":
		g.danger = 2
		g._play_tick(0.0)
	m.eco.changed.disconnect(on_change)
	check(g._took.is_empty() and notices[0]==(0 if owner=="zhengyi" else 1),"empty-hand save notice "+owner)
	for i in 225:
		if law.game==null: break
		if law.game.mode=="play": press(KEY_X)
		elif law.game.mode=="result": press(KEY_SPACE)
		await get_tree().physics_frame
	check(not m.busy and not m.player.frozen and law.game==null,"leave theft "+owner)
	check(m.eco.guarding(owner)==(owner!="zhengyi"),"guard on exposure only "+owner)

# 六局照提示走到底：每局只给一次钱，没解开的进不去，悔棋和重摆回得去，领完了重下不给钱。
func check_endgame(l: RefCounted) -> void:
	var start: int = l.money()
	var total := 0
	press(KEY_RIGHT)
	press(KEY_SPACE)
	check(shop.row==1 and shop.game==null and shop.note!="","next board locked")
	press(KEY_LEFT)
	press(KEY_SPACE)
	press(KEY_ESCAPE)
	check(shop.game==null and shop.mode=="shop" and not get_tree().paused,"Esc leaves board without pausing")
	for k in shop.ENDGAME.levels().size():
		check(shop.row==k,"cursor on next board %d" % k)
		press(KEY_SPACE)
		var g: RefCounted = shop.game
		check(g!=null and g.level==k,"open board %d" % k)
		if g==null: return
		press(KEY_H)
		check(g.clue.is_empty() and g.note==g.t("no_hint"),"no free hint")
		var whole: String = g.board
		var tested_undo := false
		while not g.won:
			var step: Array = g.answer(g.board)
			if step.is_empty(): break
			g.cursor = step[0]
			press(KEY_SPACE)
			check(step[1] in g.aims,"aim")
			if not tested_undo and g.past.size()==1:
				press(KEY_X)
				press(KEY_X)
				check(g.board==whole and l.money()==start+total,"undo")
				tested_undo = true
				continue # 已回到开局，不能接着走刚才算出的第二步。
			g.cursor = step[1]
			press(KEY_SPACE)
		total += shop.ENDGAME.pay(k)
		check(g.won and l.money()==start+total and l.cleared()==k+1,"solved %d" % k)
		press(KEY_SPACE)
		check(shop.game==null,"back to list")
	check(shop.mode=="speech","all solved line")
	press(KEY_ESCAPE)
	shop.row = 0
	l.book().fed = true
	press(KEY_SPACE)
	press(KEY_H)
	check(shop.game.clue.size()==2 and not l.book().fed,"meal gives one hint")
	while not shop.game.won:
		var step: Array = shop.game.answer(shop.game.board)
		for i: int in step:
			shop.game._hover(i)
			shop.game.act()
	check(l.money()==start+total and l.cleared()==6,"no second payment")
	shop.close()

func finish_lines() -> void:
	for i in shop.lines.size():
		shop.letters = shop.words.length()
		shop.handle_conversation(KEY_SPACE,true,false)

func check_stall_chat(locale: int) -> void:
	# 一次搭话内能接下句；旧存档曾听到一半，重新进摊也从第一句讲。
	var law: Node = shop.main.people.law
	for owner in ["jar_seller","water_seller","cloth_seller","greens_seller"]:
		law.eco.has(owner).chat = 2
		for visit_index in 2:
			var talk := preload("res://planets/scripts/stall_talk.gd").new()
			talk.law = law
			talk.stall = {"owner":owner}
			talk._menu = ["chat"]
			var rows: Array = talk.book()[owner].chat
			for i in 2:
				talk.choose(0)
				check(talk._line==rows[i][locale],"stall %s visit %d line %d" % [owner,visit_index,i])
			talk.free()

func check_noodles(locale: int) -> void:
	var eco: RefCounted = shop.main.eco
	eco.new_game("canyon")
	shop.pid = "zhengyi"
	shop.say(shop.greeting())
	check(shop.lines[-1]==shop._bowl_text("ask_zhengyi") and shop.lines[-1].contains("320"),"first bowl request")
	shop.key_down(KEY_ESCAPE)
	check(not shop.ledger.book().has("met_zhengyi") and shop.actions()[0]=="点面","skip directly to noodles")
	shop.say(shop.greeting())
	finish_lines()
	check(shop.orders.topic(shop.pid)=="" and shop.greeting().size()==1,"no extra quest or repeated story")
	eco._put("clay_bowl",1,true)
	check(shop.greeting()==shop.TALK.lines("again_zhengyi",locale,{}),"no offer for stolen bowl")
	eco._put("clay_bowl",2)
	shop.say(shop.greeting())
	check(shop.lines==[shop._bowl_text("offer_zhengyi")],"bowl in pocket")
	finish_lines()
	shop.key_down(KEY_ENTER)
	shop.key_down(KEY_DOWN)
	var before: int = shop.ledger.money()
	shop.key_down(KEY_ENTER)
	check(shop.confirm and shop.note==shop._bowl_text("bowl_confirm") and shop.ledger.money()==before,"ask before sale")
	shop.key_down(KEY_ESCAPE)
	check(shop.ledger.clean("clay_bowl")==2 and not shop.ledger.book().has("supper"),"cancel keeps bowl")
	shop.key_down(KEY_ENTER)
	shop.key_down(KEY_ENTER)
	check(shop.ledger.clean("clay_bowl")==1 and shop.ledger.money()==before+320 and shop.ledger.offer(shop.pid,"clay_bowl")==0,"sell once from pocket")
	shop.say(shop.greeting())
	check(shop.lines==shop.TALK.lines("second_zhengyi",locale,{}),"late guest after sale")
	finish_lines()
	check(shop.greeting()==shop.TALK.lines("again_zhengyi",locale,{}),"no further requests today")
	eco.restock()
	check(shop.greeting()==[shop._bowl_text("offer_zhengyi")],"next morning accepts another bowl")
	eco.guard_pocket(shop.pid)
	check(shop.greeting()==[shop.GUARDED[shop.pid]],"no bowl request while guarded")

# 初见没有规定顺序。跳过、只看价格、听完故事三种行为不能互相代替。
func check_intros() -> void:
	var lang: int = shop.main.lang
	var eco: RefCounted = shop.main.eco
	for locale in 3:
		shop.main.lang = locale
		check_stall_chat(locale)
		check_noodles(locale)
		for first in ["gangpo","manyi"]:
			eco.new_game("canyon",{"coin":2})
			var b: Dictionary = shop.ledger.book()
			var other: String = shop.ledger.OTHER[first]
			shop.pid = first
			shop.say(shop.greeting())
			check(shop.lines==shop.TALK.lines("meet_"+first,locale,{}),"newcomer "+first)
			shop.handle_conversation(KEY_ESCAPE,false,true)
			check(not b.has("met_"+first),"skip isn't testimony")
			shop.pid = other
			shop.say(shop.greeting())
			check(shop.lines==shop.TALK.lines("meet_"+other,locale,{}),"no invented quote "+other)
			finish_lines()
			check(b.has("met_"+other) and not b.has("heard_"+other),"greeting isn't chat")
			check(shop.greeting().size()==1,"short repeat")
			check(shop.ledger.trade(other,"jar",false).ok,"buy before chat")
			shop.pid = first
			shop.say(shop.greeting())
			check(shop.lines[0]==shop.TALK.lines("reply_"+first,locale,{})[0] and shop.lines[-1].contains("270"),"quote and real price "+first)
			finish_lines()
			shop.chat()
			finish_lines()
			shop.chat()
			finish_lines()
			shop.chat()
			check(shop.story_key=="replay_"+first and shop.orders.topic("manyi")=="","no premature reveal")
			shop.handle_conversation(KEY_ESCAPE,false,true)
			shop.pid = other
			shop.chat()
			finish_lines()
			check(shop.orders.topic("manyi")=="errand","both know each other")
			shop.chat()
			finish_lines()
			for who in [first,other]:
				shop.pid = who
				shop.chat()
				check(shop.story_key=="cracks_"+who,"joined stories "+who)
				finish_lines()
	shop.main.lang = lang
	shop.pid = ""
	shop.mode = ""
	eco.new_game("canyon")

func run(panel: Node) -> void:
	shop = panel
	var m: Node = shop.main
	if m.save_to!="":
		print("SHOP ABORT save")
		get_tree().quit(1)
		return
	var e: RefCounted = m.eco
	var l: RefCounted = shop.ledger
	for i in 15: await get_tree().physics_frame
	check(l.money()==0 and e.capacity()==16,"fresh")
	check_intros()
	var legacy: Dictionary = e.to_save()
	var granny: Dictionary = legacy.places.canyon.people.gangpo
	granny.erase("shelf_added")
	granny.stock.clear()
	check(e.from_save(legacy) and e.has("gangpo").stock=={"roof_tile":2,"shard_scrap":3},"only add new shelf to old save")
	e.has("gangpo").stock.erase("roof_tile")
	check(e.from_save(e.to_save()) and not e.has("gangpo").stock.has("roof_tile"),"do not refill on load")
	for id in l.GOODS:
		for item in l.GOODS[id]:
			e.new_game("canyon",{"coin":3})
			var price: int = l.price(id,item)
			check(l.trade(id,item,false).ok and l.clean(item)==1 and l.money()==1200-price,"buy "+id+" "+item)
			check(l.trade(id,item,true).ok and l.clean(item)==0 and l.money()==1200-price+roundi(price*0.8),"sell "+id+" "+item)
	e.new_game("canyon")
	check(l.inventory("gangpo").is_empty(),"no phantom items")
	check(l.deposit(1000).ok,"deposit")
	check(await visit("缸婆"),"find granny")
	if shop.pid=="gangpo":
		press(KEY_RIGHT)
		check(shop.row==1 and not shop.selling,"keyboard navigation")
		press(KEY_LEFT)
		press(KEY_SPACE)
		press(KEY_ESCAPE)
		check(not shop.confirm and l.money()==1000,"cancel")
		press(KEY_SPACE)
		check(l.money()==1000 and shop.confirm,"confirm before payment")
		press(KEY_SPACE)
		check(l.money()==700 and l.clean("jar")==1 and l.price("manyi","jar")==270,"price war")
		press(KEY_DOWN)
		check(shop.selling and l.inventory(shop.pid)[shop.row][0]=="jar","select actual jar in coat")
		press(KEY_SPACE)
		press(KEY_SPACE)
		check(l.money()==940 and l.clean("jar")==0 and e.has("gangpo").stock.jar==1,"80 percent")
		press(KEY_ESCAPE)
		check(shop.mode=="choice","leave trade")
		press(KEY_SPACE)
		check(shop.lines==shop.TALK.lines("second_gangpo",m.lang,{}),"new story on second chat")
		press(KEY_ESCAPE)
		check(not l.book().has("second_gangpo"),"cancelled story not marked heard")
		press(KEY_ESCAPE)
	check(not get_tree().paused and not m.busy and not m.player.frozen,"close")
	check(await visit("豆子"),"find kid")
	if shop.pid=="catch": check_endgame(l)
	check(await visit("驼叔"),"find wager")
	if shop.pid=="bet":
		var cash: int = l.money()
		press(KEY_SPACE)
		press(KEY_SPACE)
		check(absi(l.money()-cash)==50,"wager")
		shop.close()
	check(await visit("折跃商人"),"find Oscar")
	if shop.pid=="gate":
		var before_quote: int = l.money()
		press(KEY_UP)
		for i in 5: press(KEY_SPACE)
		check(shop.menu()[1][2]==3200 and l.money()==before_quote,"bargain")
		press(KEY_UP)
		press(KEY_SPACE)
		check(shop.page==0 and shop.lines==shop.TALK.lines("postcard",m.lang,{}),"wrong stop")
		for i in shop.lines.size()*2: press(KEY_SPACE)
		check(shop.page==-1 and l.money()==before_quote and shop.rank_at_gate()==3,"quote only")
		press(KEY_UP)
		press(KEY_SPACE)
		press(KEY_ESCAPE)
		check(shop.pid=="gate" and shop.page==-1 and l.money()==before_quote,"leave ticket story")
		var too_wide := []
		for line in shop.TALK.lines("postcard",0,{})+shop.BARGAIN:
			if shop.font.get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x>361: too_wide.append(line)
		check(too_wide.is_empty(),"text width "+str(too_wide))
		press(KEY_ESCAPE)
		press(KEY_DOWN)
		press(KEY_DOWN)
		var snapshot_before: Dictionary = e.to_save()
		press(KEY_ENTER)
		for i in shop.lines.size()*2: press(KEY_ENTER)
		check(shop.mode=="proposal" and shop.replies==["send","back"],"consignment waits for confirmation")
		check(str(shop.words).contains("1100") and str(shop.words).contains("100"),"fee and payout stay visible")
		press(KEY_X)
		check(shop.mode=="choice" and snapshot_before==e.to_save(),"cancel shipment changes nothing")
		shop.close()
	check(l.equip("lining").ok and e.capacity()==18 and not l.equip("lining").ok,"lining")
	check(l.equip("manual").ok and not l.equip("manual").ok,"manual")
	var cash: int = l.money()
	var snapshot := JSON.parse_string(JSON.stringify(e.to_save())) as Dictionary
	e.new_game("canyon")
	check(e.from_save(snapshot) and l.money()==cash and e.capacity()==18 and shop.rank_at_gate()==3,"save round trip")
	e.new_game("canyon",{"coin":2,"cloth":15})
	l.book()
	var before: Dictionary = e.to_save()
	check(not l.trade("manyi","jar",false).ok and before==e.to_save(),"bag rollback")
	e.new_game("canyon")
	e._put("jar",1,true)
	check(not l.trade("manyi","jar",true).ok and e.count_stolen("jar")==1,"stolen")
	e._put("jar",1)
	var both := l.inventory("manyi") as Array
	check(both.size()==2 and both[0][2]==240 and both[1][2]==0,"only clean stock can sell")
	check(l.trade("manyi","jar",true).ok and e.count_stolen("jar")==1,"clean first")
	check(not l.toss(2).ok and not l.trade("gangpo","bad",false).ok,"invalid choice")
	check(await visit("焦叔"),"find equipment dealer")
	if shop.pid!="": shop.close()
	e.new_game("canyon",{"shard":6})
	check(await visit("蒸姨"),"find noodle shop indoors")
	if shop.pid=="zhengyi":
		press(KEY_ENTER)
		press(KEY_ENTER)
		check(l.money()==400 and l.book().fed,"meal")
		shop.row = 1
		press(KEY_ENTER)
		press(KEY_ENTER)
		check(l.money()==400,"takeaway locked before sleep")
		m.memory.slept = 1
		shop.close()
		m.area.get_node("一碗热面")._press("buy")
		check(shop.handoff.is_valid() and shop.mode=="speech" and l.money()==400,"meal shortcut asks first")
		press(KEY_ESCAPE)
		check(shop.pid=="" and not get_tree().paused and l.money()==400,"decline barter")
		press(KEY_F)
		press(KEY_ESCAPE)
		var click := InputEventMouseButton.new()
		click.button_index = MOUSE_BUTTON_LEFT
		click.position = shop.action_rect(0).get_center()
		click.pressed = true
		get_viewport().push_input(click,true)
		check(shop.mode=="shop","mouse select")
		click.position = shop.slot_rect(1,false).get_center()
		get_viewport().push_input(click,true)
		check(shop.row==1 and shop.confirm and l.money()==400,"click slot confirms first")
		get_viewport().push_input(click,true)
		check(l.money()==200 and m.memory.noodle.has("sec"),"takeaway")
		if shop.pid!="": shop.close()
		m.area.get_node("一碗热面").mem.erase("sec")
		m.player.brim = false
	check(await visit("蒸姨"),"return to noodle shop")
	if shop.pid=="zhengyi": await try_theft("zhengyi")
	check(await visit("满姨"),"find potter indoors")
	if shop.pid=="manyi": await try_theft("manyi")
	e.new_game("canyon",{"shard":7})
	check(l.trade("manyi","clay_bowl",false).ok and l.price("gangpo","clay_bowl")==180,"second price war")
	e.restock()
	check(l.price("gangpo","clay_bowl")==200,"next day")
	check(l.trade("gangpo","jar",false).ok,"jar in bag")
	var hand: Node = m.area.get_node("给缸婆的罐子")
	check(hand._price()==2 and l.offer("gangpo","jar")==240,"counter and handoff agree")
	check(await visit("缸婆"),"return to granny")
	if shop.pid=="gangpo":
		await try_theft("gangpo")
		var stock: int = l.clean("jar")
		var pocket: int = l.money()
		var lang: int = m.lang
		for locale in [1,2]:
			m.lang = locale
			shop.offer_handoff(hand.her,hand._offer_text(),hand._hand_it)
			press(KEY_SPACE)
			press(KEY_SPACE)
			check(shop.words.contains("240") and shop.actions()[1]==["Pass","Refuser"][locale-1],"jar quote "+str(locale))
			press(KEY_DOWN)
			press(KEY_ENTER)
			check(shop.pid=="" and l.clean("jar")==stock and l.money()==pocket,"decline without losing jar")
		m.lang = lang
		shop.offer_handoff(hand.her,hand._offer_text(),hand._hand_it)
		press(KEY_SPACE)
		press(KEY_SPACE)
		check(l.clean("jar")==stock and shop.actions()[0]=="成交","jar held for consent")
		press(KEY_ENTER)
		check(shop.pid=="" and l.clean("jar")==stock-1 and l.money()==pocket+240,"jar shortcut pays once")
	e.new_game("canyon",{"shard":7})
	var old: Dictionary = e.to_save()
	old.places.canyon.people.gangpo.erase("packed")
	old.places.canyon.people.gangpo.carries.clear()
	check(e.from_save(old) and e.has("gangpo").carries=={"cloth":1},"old pockets filled once")
	check(e.steal("gangpo","cloth").ok and e.count_stolen("cloth")==1,"one-off cloth")
	check(e.from_save(e.to_save()) and e.guarding("gangpo") and not e.guarding("manyi"),"alert per owner survives save")
	check(await visit("缸婆"),"can still chat and trade while guarded")
	if shop.pid=="gangpo":
		press(KEY_ESCAPE)
		press(KEY_DOWN)
		press(KEY_DOWN)
		press(KEY_ENTER)
		check(shop.mode=="speech" and shop.lines[0]==shop.GUARDED.gangpo and not m.people.law.game,"warn instead of reopening pocket")
		shop.close()
	m.people.law.steal_from_counter("gangpo",m.player.feet())
	check(not m.people.law.game and not m.busy,"direct reopen blocked")
	e.restock()
	check(not e.guarding("gangpo") and e.has("gangpo").carries.is_empty(),"morning resets vigilance only")
	print("SHOP END failures=",failed)
	get_tree().quit(1 if failed else 0)
