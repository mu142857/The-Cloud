extends "res://planets/scripts/main.gd"
## 镇西的第一次搜捕。使用陶瓦镇的地图、角色、碰撞、视差和居民。
const ROUTE := preload("res://planets/scripts/wilds/route.gd")
const PAINT := preload("res://planets/scripts/wilds/paint.gd")
const TOWN := "res://planets/scenes/sand_arrival.tscn"
const SLOT := "user://sand_west_v2.json"
const RADIO := {
	"call":["专案组　星际逃犯疑似降落在砂岩星落烬湾。","Task Force  ·  Fugitive sighted near Cinder Bay.","Cellule  ·  Fugitive signalée à la baie des Cendres."],
	"crash":["一号　陶瓦镇西，发现坠毁的飞船。","One  ·  Wreck found west of Tile Town.","Un  ·  Épave à l’ouest du village."],
	"empty":["一号　舱里没人。脚印到货台就断了。","One  ·  Empty cabin. Tracks end at the cart.","Un  ·  Cabine vide. Piste perdue au chariot."],
	"count":["专案组　回去。再数一遍车上的罐子。","Task Force  ·  Go back. Count those jars again.","Cellule  ·  Revenez. Recomptez les pots."],
	"jar":["一号　刚才……有这么多吗？","One  ·  Were there that many before?","Un  ·  Il y en avait autant, avant ?"],
	"dog":["专案组　放猎犬。她还没过桥。","Task Force  ·  Release the hound. Check the bridge.","Cellule  ·  Lâchez le chien. Vérifiez le pont."],
	"tracks":["犬队　有新脚印。她刚才在跑。","K9  ·  Fresh prints. She was running.","Brigade  ·  Traces fraîches. Elle courait."],
	"nothing":["犬队　只闻到车马店的炊烟。","K9  ·  All we smell is cooking smoke.","Brigade  ·  Rien que la fumée des fourneaux."],
	"eye":["专案组　接西桥的监视眼。","Task Force  ·  Patch in the bridge camera.","Cellule  ·  Branchez la caméra du pont."],
	"ship":["母舰　封住桥面。三艇，依次离舰。","Carrier  ·  Seal the bridge. Launch all three.","Nef  ·  Bloquez le pont. Lancez les trois."],
	"below":["三号　桥下有动静。","Three  ·  Movement under the bridge.","Trois  ·  Ça bouge sous le pont."],
	"water":["二号　水声。灯照不进去。","Two  ·  Water. The lights cannot reach.","Deux  ·  De l’eau. Les feux ne passent pas."],
	"miss":["三号　桥上只剩一排空罐子。","Three  ·  Nothing here but empty jars.","Trois  ·  Rien que des pots vides."],
	"again":["专案组　再飞一趟。别惊动镇上的人。","Task Force  ·  Sweep again. Keep the town quiet.","Cellule  ·  Encore un tour. Restez discrets."],
	"repeat":["专案组　保持静默。按原路复查。","Task Force  ·  Radio silence. Sweep again.","Cellule  ·  Silence radio. Un autre passage."],
	"end":["一号　镇上开窑了。看不清……","One  ·  The kilns are lit. We lost her…","Un  ·  Les fours fument. On la perd…"],
	"keys":["往右走　光扫来前按 X 变身","Go right. Press X before the light hits.","À droite. X avant le faisceau."],
	"wait":["别动，它会回头","Stay still. It doubles back.","Attends son retour."],
	"hide":["X　变身","X  Hide","X  Se cacher"],
	"out":["X　变回来，往右走","X  Come out and go right","X  Reprends forme et avance"],
	"close":["等监视眼闭上","Wait for the eye to close","Attends que l’œil se ferme"],
	"pass":["趁现在，往右走","Go right now","À droite, vite !"],
	"flick":["E  弹陶盖","E  Flick lid","E  Lancer le couvercle"],
	"duck":["猎犬要扑了　按 X 变身","X  Hide before it pounces","X  Cache-toi avant le bond"],
	"sniff":["别动，它在闻你","Hold still. It is sniffing.","Ne bouge pas. Il renifle."],
	"deck":["已上桥　马上按 X 变身","On deck. Hide now with X","Sur le pont. X pour te cacher"],
	"cross":["三艇已过　按 X 还原，向右走","All clear. X then move right","Voie libre. X puis à droite"],
	"bridge":["↓ ＋ →　走桥下　　 X　躲","↓ ＋ →  Under the bridge    X  Hide","↓ ＋ →  Sous le pont    X  Se cacher"],
	"third":["保持变身，等第三道光过去","Wait for the third beam","Attends le troisième faisceau"],
	"up":["↑ ＋ →　上台阶","↑ ＋ →  Up the steps","↑ ＋ →  Monter les marches"],
	"caught":["被发现了","Spotted","Repérée"],
	"saved":["已保存","Saved","Sauvegardé"],
	"error":["未能保存进度","Could not save","Échec de la sauvegarde"]
}
@export var replay := false
var route := ROUTE.new()
var hero: Node2D
var paint: PAINT
var slot := SLOT
var checking := false
var death := 0.0
var finished := false
var watched := false
var alarm := 0.0
var speaking := ""
var radio_time := 0.0
var tip := ""
var _said := {}
var _pending: Array[String] = []
var _quiet := 0.0
var _elapsed := 0.0
var _finish := 0.0
var _retry := 0.0
var _saved := true
var _hum: AudioStreamPlayer
var _effects: Array[AudioStreamPlayer] = []
var _next_fx := 0

func line(key: String) -> String:
	return RADIO[key][lang]

func is_west_intro() -> bool: return true

# 序章不读镇内存档，也不开启 main 的测试捷径。
func load_save() -> void:
	pass

func load_area(id: String, entry: String) -> void:
	patrol_on = false
	super.load_area(id,entry)

func _ready() -> void:
	planet = "sand"
	newlook = true
	save_to = ""
	checking = "--wildtest" in OS.get_cmdline_user_args()
	if checking: slot = "user://west_test_%d.json" % OS.get_process_id()
	var start := 0 if replay else clampi(int(SAVE.read(slot).get("post",0)),0,3)
	if start == 3:
		# 跳过 main._ready() 时，预先构造的五个节点还没有挂到场景树上。
		for unused in [cam,ui,prompt,hint,fade]: unused.free()
		set_process(false)
		set_physics_process(false)
		call_deferred("_town")
		return
	super._ready()
	busy = true
	day.set_process(false)
	hero = player.look
	hero.seen_fn = func() -> bool: return watched
	hero.watcher_fn = _watcher
	route.setup(area)
	area.town.mimic_model = _cargo
	paint = PAINT.new()
	add_child(paint)
	paint.setup(self)
	for i in 6:
		var fx := AudioStreamPlayer.new()
		add_child(fx)
		_effects.append(fx)
	_hum = AudioStreamPlayer.new()
	_hum.stream = preload("res://planets/audio/sfx/drone_hum.wav")
	_hum.volume_db = -58
	add_child(_hum)
	_hum.finished.connect(_hum.play.bind(0.0))
	_hum.play()
	_respawn(start)
	if checking: load("res://planets/scripts/wilds/check.gd").new().run(self)

# 用伪装自己的眼睛看搜查者，主街的巡逻队在这里没有上班。
func _watcher() -> float:
	if route.hazards.is_empty(): return NAN
	if route.stage == 1:
		var dog := route.hazards[1]
		if dog.time >= 0 and dog.time < ROUTE.DOG and not route.dog_gone(dog,player.feet()):
			return route.dog_at(dog)
		return route.hazards[2].x
	var distance := 300.0
	var target := NAN
	for lamp in route.patrol(route.hazards[0 if route.stage == 0 else 3]):
		var dx := absf(lamp[1]-player.position.x)
		if lamp[4] and dx < distance:
			distance = dx
			target = lamp[1]
	return target

# 货台比脚下高，普通就近搜寻够不到。照台上的真罐变，沿用它的釉色和轮廓。
func _cargo(feet: Vector2) -> String:
	var x := feet.x-route.zero.x
	if x<660 or x>1110 or route.stage>1: return ""
	return "sand_zhenxi/装车台的罐三"

func offer_lid() -> bool:
	return death <= 0 and not finished and route.can_flick() and hero.disguised() and hero.last.get("id","")=="sand_zhenxi/装车台的罐三" and not DevWarp.visible

func _flick() -> void:
	route.flick(player.feet().x)
	_pending.erase("tracks")
	_said["nothing"] = true
	sound("rope_throw",-13,1.48)

func _unhandled_input(event: InputEvent) -> void:
	if not event is InputEventMouseButton or not event.pressed or event.button_index != MOUSE_BUTTON_LEFT: return
	if not is_instance_valid(paint) or not offer_lid(): return
	if paint.lid_hit(event.position):
		_flick()
		get_viewport().set_input_as_handled()

func _town() -> void:
	get_tree().change_scene_to_file(TOWN)

func _cam_target() -> Vector2:
	var base := super._cam_target()
	if route.hazards.is_empty(): return base
	var x := player.position.x-route.zero.x
	# 把桥底的斜路提前带入画面。走下坡后跟着她，留在桥面才抬头看母舰。
	var peek := 43.0*smoothstep(1230,1390,x)*(1.0-smoothstep(1500,1600,x))
	if route.stage == 1: return base+Vector2(0,peek)
	if route.stage != 2: return base
	# 露出三扇舱门，脚边的岔路仍留在画面里。进沟后交还原镜头。
	var t: float = route.hazards[3].time
	var lift := smoothstep(0.0,1.35,t)*(1.0-smoothstep(4.9,6.9,t))
	lift *= 1.0-smoothstep(405,473,player.position.y-route.zero.y)
	lift *= 1.0-smoothstep(1460,1610,player.position.x-route.zero.x)
	return base+Vector2(110,-20)*lift+Vector2(0,peek*(1.0-lift))

func _update_prompt() -> void:
	prompt.hide()
	hint.hide()

func sound(id: String,db := -12.0,pitch := 1.0) -> void:
	var a := _effects[_next_fx]
	_next_fx = (_next_fx+1)%_effects.size()
	a.stream = load("res://planets/audio/sfx/"+id+".wav")
	a.volume_db = db
	a.pitch_scale = pitch
	a.play()

func _say(key: String) -> void:
	if _said.has(key): return
	_said[key] = true
	if _pending.size()>=2: _pending.pop_front()
	_pending.append(key)

func _radio(dt: float) -> void:
	radio_time += dt
	if speaking!="" and radio_time>2.68: speaking = ""
	if speaking=="" and not _pending.is_empty():
		speaking = _pending.pop_front()
		radio_time = 0.0
		_quiet = 0.0
		sound("small_click",-14.0,0.68)
	if speaking=="": _quiet += dt
	if _quiet>7.0 and not finished:
		_quiet = 0
		for key in [["jar","repeat"],["nothing","repeat"],["miss","again","repeat"]][route.stage]:
			if not _said.has(key):
				_say(key)
				break

func _respawn(index: int) -> void:
	route.reset(index)
	paint.extension = 0.0
	watched = false
	death = 0.0
	alarm = 0.0
	_elapsed = 0.0
	_quiet = 0.0
	_retry = 0.0
	_pending.clear()
	_said.clear()
	speaking = ""
	tip = ""
	player.place(route.post()-Vector2.DOWN)
	player.facing = 1
	player.frozen = false
	player.sim.clear()
	player._sim_prev.clear()
	snap_cam()
	fade.modulate.a = 1.0
	_say(["call","dog","ship"][index])
	if index==0: _say("crash")

func _mark(index: int) -> void:
	route.stage = index
	_saved = replay or SAVE.write({"post":index},slot)
	_retry = 1.1 if not replay else 0.0
	sound("clay_bell",-9.0,1.2)
	_pending.clear()
	if index==1:
		tip = "duck"
		_say("dog")
	if index==2:
		route.hazards[1].time = ROUTE.DOG
		_say("ship")
	if index==3:
		finished = true
		player.frozen = true
		speaking = "end"
		radio_time = 0.0

func _start(q: Dictionary) -> void:
	q.time = 0.0
	match q.kind:
		"s": sound("ear_bell",-6.0,0.88)
		"d": sound("ear_sniff",-5.0)
		"e": _say("eye")
		"c": sound("ear_roar",-7.0,0.72)

func _advance(q: Dictionary,p: Vector2,dt: float,hidden: bool) -> void:
	var x := p.x-route.zero.x
	if q.time<0:
		match q.kind:
			"s":
				if x<372 and _elapsed<4.8: return
			"d":
				if route.stage!=1: return
			"e":
				if x<1000 or route.stage!=1: return
				if x<1120 and not route.dog_gone(route.hazards[1],p): return
			"c":
				if route.stage!=2: return
		_start(q)
	var old: float = q.time
	match q.kind:
		"s":
			if route.stage>0:
				q.time = ROUTE.REST
				return
			var gap := absf(route.patrol(q)[0][1]-p.x)
			q.time += dt*(lerpf(0.39,1.0,smoothstep(8,43,gap)) if hidden and old<ROUTE.REST else 1.0)
			if old<3.3 and q.time>=3.3: _say("empty")
			if old<4.1 and q.time>=4.1:
				_say("count")
				sound("ear_tug",-8.0)
			if old<ROUTE.TURN and q.time>=ROUTE.TURN: sound("clay_bell",-6.0,0.79)
			if old<ROUTE.REST and q.time>=ROUTE.REST:
				# 灯已经熄了，别再晚几秒发出折返命令。
				_pending.clear()
				if speaking == "count" or speaking == "empty": speaking = ""
				_say("jar")
				sound("ear_down",-10.0)
			if q.time>=ROUTE.LAP: _start(q)
		"d":
			if route.stage!=1 or old>=ROUTE.DOG: return
			q.time += dt
			# 伪装中正常交互锁住，只在货台允许这次轻弹。
			if offer_lid() and player._tapped("interact"): _flick()
			if route.tossed >= 0:
				for i in ROUTE.BOUNCES.size():
					var impact: float = route.tossed+ROUTE.BOUNCES[i]
					if old < impact and q.time >= impact:
						sound("clay_bell",-6.0-i*4.0,1.45-0.17*i)
				route.chase_lid(q)
			if old<ROUTE.CROUCH:
				if player.held("run") and absf(player.velocity.x)>150 and player.state=="ground":
					q.sniff = true
					_say("tracks")
					if q.marks.is_empty() or absf(p.x-q.marks[-1])>17:
						q.marks.append(p.x)
				if not hidden or q.trail==0.0:
					q.trail = clampf(p.x,route.zero.x+850,route.zero.x+1070)
			if route.after_noise(q) and old < route.reach_lid+0.60 and q.time >= route.reach_lid+0.60:
				sound("clay_flop",-7.0,1.38)
			if old<ROUTE.CROUCH and q.time>=ROUTE.CROUCH: sound("ear_tug",-5.0,0.81)
			if old<ROUTE.LEAP and q.time>=ROUTE.LEAP: sound("ear_roar",-6.0,1.32)
			var land := route.reach_lid if route.chase == ROUTE.LEAP else ROUTE.LAND
			if old<land and q.time>=land: sound("ear_down",-4.0,0.78)
			if route.chase < 0 and old<4.38 and q.time>=4.38: sound("ear_tug",-7.0,1.27)
			if route.sniffing(q) and not q.alert: sound("ear_sniff",-4.0,0.8)
			q.alert = route.sniffing(q)
			var near := 1.0-smoothstep(60,370,absf(route.dog_at(q)-p.x))
			if near>0 and not q.alert and not (route.flight(q)>0 and route.flight(q)<1) and floori(old*5.4)!=floori(q.time*5.4):
				sound("step_石"+str(floori(q.time*5.4)%4),-23+16*near,0.7)
			if route.tossed < 0 and old<6.6 and q.time>=6.6: _say("nothing")
		"e":
			if route.stage!=1: return
			q.time += dt
			var before := fposmod(old,ROUTE.EYE_CYCLE)
			var phase := fposmod(q.time,ROUTE.EYE_CYCLE)
			if before<ROUTE.SHUT and phase>=ROUTE.SHUT:
				sound("ear_down",-13.0,1.35)
			if before<ROUTE.WIND_UP and phase>=ROUTE.WIND_UP:
				sound("ear_high",-12.0)
		"c":
			q.time += dt
			for i in 3:
				var when := ROUTE.DROP+i*ROUTE.GAP
				if old<when and q.time>=when: sound("ear_bell_in",-8.0,0.84+i*0.11)
			if route.covered(p):
				_say("below")
				_say("water")
			if old<8.4 and q.time>=8.4: _say("miss")
			if old<12.0 and q.time>=12.0: _say("again")
			if q.time>=ROUTE.PASS: _start(q)

func _search(dt: float) -> void:
	var p: Vector2 = player.feet()
	var x := p.x-route.zero.x
	var hidden: bool = hero.disguised()
	var noise := 0.0
	watched = false
	alarm = 0.0
	tip = ""
	for q in route.hazards:
		_advance(q,p,dt,hidden)
		if q.time<0: continue
		if q.kind=="d" and (route.stage!=1 or q.time>=ROUTE.DOG): continue
		if q.kind=="e" and route.stage!=1: continue
		var hit := route.hit(q,p)
		if hit and q.kind!="d": watched = true
		var speed := 5.0 if q.kind=="d" else 3.85
		q.lock = clampf(q.lock+dt*(speed if hit and not hidden else -4.0),0.0,1.0)
		alarm = maxf(alarm,q.lock)
		if alarm>=1.0:
			death = 1.15
			player.frozen = true
			player.velocity = Vector2.ZERO
			sound("nav_alert",-6.0,0.8)
			return
		for lamp in route.patrol(q):
			if lamp[4]: noise = maxf(noise,1-smoothstep(50,485,absf(p.x-lamp[1])))
		if q.kind=="c": noise = maxf(noise,0.74*(1-smoothstep(5,8,q.time)))
	var last := route.crab
	route.follow_crab(p,dt)
	if floori(route.crab/32)!=floori(last/32) and absf(x-route.crab)<235 and absf(route.below(route.zero.x+route.crab)-p.y)<95:
		sound("step_沙"+str(floori(route.crab/32)%3),-21.0,1.75)
	_hum.volume_db = lerpf(-54,-10,noise)
	_hum.pitch_scale = 0.74+noise*0.34
	if route.stage==0:
		var t: float = route.hazards[0].time
		if t<0: tip = "keys"
		elif t>=ROUTE.REST and t<ROUTE.LAP-0.8: tip = "out" if hidden else "pass"
		else: tip = "wait" if hidden else "hide"
	elif route.stage==1:
		var dog := route.hazards[1]
		var eye := route.hazards[2]
		if not route.dog_gone(dog,p) and x<1170:
			tip = ("sniff" if route.sniffing(dog) else "wait") if hidden else "duck"
		elif x<1130: tip = "out" if hidden else ""
		elif p.x >= eye.x+ROUTE.EYE_REACH: tip = "out" if hidden else "bridge"
		elif route.room_to_cross(eye,p,hidden,player.velocity.x>=149 and p.x>eye.x-ROUTE.EYE_REACH):
			tip = "out" if hidden else ("bridge" if x>=1340 else "pass")
		elif p.x <= eye.x-ROUTE.EYE_REACH or hidden:
			tip = "close" if route.beam_on(eye) else ""
		elif not watched:
			# 已经在扫区内，停在原地不安全。
			tip = "hide"
	else:
		var carrier := route.hazards[3]
		var clear: bool = route.bridge_clear(carrier,p) and carrier.time<ROUTE.PASS-1.5
		if route.covered(p):
			if x>=1780: tip = "up"
		elif hidden: tip = "cross" if clear else "third"
		elif clear: tip = "pass"
		elif x<=1480 or (x<1520 and p.y>route.floor_at(p.x)+2): tip = "bridge"
		elif x<1820: tip = "deck"
	if x>=ROUTE.STOPS[route.stage+1]: _mark(route.stage+1)

func _physics_process(dt: float) -> void:
	clock += dt
	_cam_elapsed += dt
	people.tick()
	_elapsed += dt
	_retry = maxf(0,_retry-dt)
	if finished:
		_finish += dt
		fade.modulate.a = smoothstep(0.36,1.9,_finish)
		_hum.volume_db = -55
		if _finish>=1.9:
			set_physics_process(false)
			call_deferred("_town")
	elif death>0:
		death -= dt
		_hum.volume_db = -50
		fade.modulate.a = smoothstep(0.15,0.86,1.15-death)
		if death<=0: _respawn(route.stage)
	else:
		fade.modulate.a = maxf(0,fade.modulate.a-dt*2.0)
		_search(dt)
	if death<=0: _radio(dt)
	paint.refresh(dt)
