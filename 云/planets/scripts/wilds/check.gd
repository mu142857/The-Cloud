extends Node
## 只由 --wildtest 启动，跳到各处，再用玩家的模拟按键试走。进镇后也不写正式存档。
var game: Node
var bad := 0

func run(host: Node) -> void:
	game = host
	host.get_tree().root.call_deferred("add_child",self)

func _ready() -> void:
	call_deferred("_test")

func expect(ok: bool,label: String) -> void:
	if not ok: bad += 1
	print("WEST ","OK " if ok else "FAIL ",label)

func frames(n: int,keys := {}) -> void:
	if is_instance_valid(game): game.player.sim = keys
	for i in n: await get_tree().physics_frame

func _test() -> void:
	var path: String = game.slot
	var r: RefCounted = game.route
	var p: CharacterBody2D = game.player
	p.sim_on = true
	await frames(20)
	expect(game.area.id=="sand" and game.newlook and game.save_to=="" and p.state=="ground","live town map isolated")
	expect(game.paint.mother.get_size()==Vector2(672,456) and game.paint.dog.get_size()==Vector2(648,264) and game.paint.mast.get_size()==Vector2(444,264),"patrol atlases")
	expect(absf(p.position.x-r.zero.x-330)<3 and game.speaking=="call","ship and radio")
	await frames(34,{"right":true})
	expect(p.position.x>r.zero.x+380,"walk east")
	await frames(1,{"hide":true})
	await frames(102)
	expect(p.look.disguised(),"disguise")
	r.hazards[0].time = 4.7
	await frames(10)
	expect(game.paint.fleet[0].way==1 and game.paint.fleet[0]._tied and game.tip=="wait","tether turns")
	r.hazards[0].time = 8.1
	await frames(5)
	expect(not game.paint.fleet[0]._beam.visible and game.tip=="out","crossing signal")
	await frames(1,{"hide":true})
	for i in 248:
		await frames(1,{"right":true})
		if r.stage==1: break
	print("WEST at ",p.position-r.zero," stage ",r.stage)
	expect(r.stage==1 and game.SAVE.read(path).get("post")==1,"loading platform saved")
	game._respawn(1)
	await frames(44,{"right":true,"run":true})
	expect(r.hazards[1].sniff and r.hazards[1].marks.size()>=2,"running leaves a trail")
	await frames(148,{"right":true})
	print("WEST return ",p.position-r.zero," stage ",r.stage)
	expect(game.death>0 or p.position.x-r.zero.x<1080,"hound catches and returns")
	game._respawn(1)
	p.place(r.zero+Vector2(1327,400))
	await frames(31)
	expect(game.death>0,"watch locks")
	await frames(75)
	expect(absf(p.position.x-r.zero.x-865)<8,"checkpoint restore")
	# 同一处可以等它回头，也可以在起扑前、半空或闻脚印时弹走陶盖。
	for delay in [70,111,178]:
		game._respawn(1)
		await frames(5)
		await frames(1,{"hide":true})
		await frames(delay)
		expect(p.look.last.get("id","")=="sand_zhenxi/装车台的罐三","copies real loading platform jar")
		expect(game.offer_lid() and r.chase<0 and r.tossed<0,"lid ready %d"%delay)
		await frames(1,{"interact":true})
		var once: float = r.tossed
		await frames(12)
		await frames(1,{"interact":true})
		expect(once>0 and r.tossed==once and r.chase<0 and p.look.disguised(),"one throw, quiet before impact")
		var h: Dictionary = r.hazards[1]
		var previous: float = r.dog_at(h)
		var smooth := true
		for i in 175:
			await frames(1)
			var at: float = r.dog_at(h)
			if absf(at-previous)>10: smooth = false
			previous = at
			if game.tip=="out": break
		expect(smooth and game.tip=="out" and r.after_noise(h) and h.time<4.8,"hound commits to noise %d"%delay)
		expect(r.chase==r.LEAP if delay==70 else r.chase>=r.LAND,"no redirect in flight")
		await frames(1,{"hide":true})
		await frames(66,{"right":true})
		expect(game.death<=0 and not p.look.disguised() and p.position.x-r.zero.x>900,"walk away safely")
	game._respawn(1)
	await frames(5)
	await frames(1,{"hide":true})
	await frames(180)
	expect(r.sniffing(r.hazards[1]) and game.tip=="sniff" and absf(r.dog_at(r.hazards[1])-p.position.x)<48,"hound inspects disguise")
	await frames(95)
	expect(r.dog_way(r.hazards[1])==1 and game.tip=="wait","hound doubles back")
	await frames(80)
	expect(game.death==0 and p.look.disguised() and game.tip=="out","hound walks past disguise")
	await frames(1,{"hide":true})
	for i in 200:
		await frames(1,{"right":true})
		if p.position.x-r.zero.x>1155: break
	var eye: Dictionary = r.hazards[2]
	expect(r.crab==r.SHELL and r.beam_on(eye) and game.tip=="close","crab waits outside the sweep")
	for i in 200:
		await frames(1)
		if not r.beam_on(eye): break
	expect(r.crab>r.SHELL and game.tip=="pass","crab leads on first blink")
	var late := eye.duplicate()
	late.time = 5.2
	expect(not r.room_to_cross(late,p.feet(),false) and r.room_to_cross(late,r.zero+Vector2(1380,402),false),"late blink depends on distance")
	late.time = 4.0
	expect(r.room_to_cross(late,p.feet(),false) and not r.room_to_cross(late,p.feet(),true),"allow time to unfold")
	# 有意错过一轮。让路口的小蟹等我们，等下次闭眼才出发。
	await frames(140)
	expect(r.crab==r.FORK and not r.beam_on(eye) and game.tip=="","no late go-ahead")
	for i in 285:
		await frames(1)
		if game.tip=="pass": break
	expect(r.crab==r.FORK and eye.time>r.EYE_CYCLE and game.tip=="pass","next blink does not teleport crab")
	for i in 150:
		await frames(1,{"right":true})
		if r.stage==2: break
	print("WEST crossing ",p.position-r.zero," stage ",r.stage)
	expect(r.stage==2 and game.SAVE.read(path).get("post")==2,"walk through closed eye")
	expect(game.tip=="bridge","fork prompt before checkpoint")
	expect(r.crab>r.FORK and r.below(r.zero.x+r.crab)-game.area.origin.y<265,"see the crab head downhill before choosing")
	await frames(96,{"right":true,"down":true})
	print("WEST under ",p.position-r.zero)
	expect(r.covered(p.feet()) and game.death==0,"walk under bridge")
	for i in 130:
		await frames(1,{"right":true})
		if game.tip=="up": break
	expect(game.tip=="up" and p.position.x<r.zero.x+1840,"exit cue before fork")
	expect(r.crab>=1840 and r.crab<1955 and r.below(r.zero.x+r.crab)<p.position.y,"crab shows exit stair")
	for i in 140:
		await frames(1,{"up":true,"right":true})
		if game.finished: break
	print("WEST under exit ",p.position-r.zero," reached ",game.finished)
	expect(game.finished and p.position.y-r.zero.y<420,"exit by lower route")
	game.finished = false
	game._respawn(2)
	await frames(3)
	await frames(1,{"hide":true})
	await frames(119)
	var deck: Vector2 = r.carrier(r.hazards[3].time)-game.area.origin
	print("WEST deck ",deck)
	expect(deck.x+60<480 and deck.y+68>0,"hangar in view")
	await frames(173)
	expect(game.paint.fleet[3].visible and p.look.disguised() and game.death==0,"third launch")
	expect(r.covered(r.zero+Vector2(1670,550)) and not r.covered(r.zero+Vector2(1670,396)),"bridge cover")
	expect(game.tip=="third","bridge keeps cover")
	for i in 245:
		await frames(1)
		if game.tip=="cross": break
	expect(game.tip=="cross","bridge clear signal")
	await frames(1,{"hide":true})
	for i in 340:
		await frames(1,{"right":true})
		if game.finished: break
	print("WEST exit ",p.position-r.zero," stage ",r.stage)
	expect(game.finished and game.SAVE.read(path).get("post")==3,"bridge exit")
	await frames(136)
	var town := get_tree().current_scene
	expect(town!=null and town.scene_file_path.ends_with("sand_arrival.tscn") and town.save_to=="","arrival isolated")
	if town!=null and bad==0:
		get_tree().change_scene_to_file("res://planets/scenes/sand_new.tscn")
		await frames(24)
		town = get_tree().current_scene
		expect(town!=null and town.scene_file_path.ends_with("sand_arrival.tscn") and town.save_to=="","completed save resumes in town")
	if town!=null:
		town.queue_free()
		await frames(12)
	if FileAccess.file_exists(path): DirAccess.remove_absolute(path)
	print("WEST END failures=",bad)
	get_tree().quit(1 if bad else 0)
