extends Node
## 只由 --wildtest 挂在根上，跨场景确认进镇。临时存档与正式进度隔离。
var game: Node
var bad := 0

func run(host: Node) -> void:
	game = host
	host.get_tree().root.call_deferred("add_child", self)

func _ready() -> void:
	call_deferred("_test")

func expect(ok: bool, label: String) -> void:
	if not ok: bad += 1
	print("WILD ", "OK " if ok else "FAIL ", label)

func frames(n: int, keys := {}) -> void:
	if is_instance_valid(game): game.player.sim = keys
	for i in n: await get_tree().physics_frame

func place_at(x: float) -> void:
	game.player.place(Vector2(x,game.route.ground(x)))
	game.player.state = "ground"
	game.hero._on = false
	game.follow = game.player.position - Vector2(172,206)
	game._camera(0.0)

func _test() -> void:
	var path: String = game.slot
	var route: RefCounted = game.route
	var p: CharacterBody2D = game.player
	p.sim_on = true
	await frames(10)
	expect(p.state == "ground" and route.stage == 0, "spawn")
	expect(game.area._columns.size() > route.end_x and game.area.props.size() == 6, "terrain and disguise props ready")
	for i in range(1, route.STAGES.size()):
		var x: float = route.START + i * route.SPAN
		expect(absf(route.floor_at(x) - route.floor_at(x-1)) < 1.0, "continuous ground at lamp %d" % i)
	await frames(70, {"right":true})
	expect(p.position.x > 280, "walk")
	await frames(1, {"hide":true})
	await frames(92)
	expect(p.look.disguised(), "disguise")
	await frames(1, {"hide":true})
	await frames(54)
	expect(p.look.hide_state() == p.look.FREE, "return")
	place_at(route.hazards[0].x-100)
	await frames(195, {"right":true})
	expect(game.death > 0 or p.position.x < 510, "beam catches running player")
	game._respawn(0)
	place_at(route.hazards[0].x-110)
	await frames(1, {"hide":true})
	await frames(245)
	expect(game.death == 0 and p.look.disguised(), "hidden player survives sweep")
	game._respawn(0)
	place_at(route.checkpoint()+route.SPAN-2)
	await frames(12, {"right":true})
	expect(route.stage == 1 and game.SAVE.read(path).get("lamp") == 1, "checkpoint written")
	game._die()
	await frames(75)
	expect(absf(p.position.x - route.checkpoint()) < 1.0 and not p.frozen, "restore last checkpoint")
	for kind in ["s","d","e","p","c","g","j","b"]:
		var q: Dictionary = route.hazards.filter(func(a): return a.kind == kind)[0]
		game._respawn(q.stage)
		place_at(q.x-60)
		await frames(4)
		if kind == "g":
			await frames(92, {"interact":true})
			expect(q.clear, "winch opens")
		elif kind == "b":
			place_at(q.x-330)
			await frames(142, {"right":true,"down":true})
			expect(route.depth(p.position.x)>55 and game.death == 0, "lower route")
		elif kind == "j":
			await frames(12, {"right":true})
			await frames(48, {"jump":true,"right":true})
			expect(p.position.x > q.x and game.death == 0, "tripwire jump")
		else:
			expect(not route.patrol(q).is_empty(), "patrol " + kind)
			if kind == "d":
				await frames(9, {"run":true,"right":true})
				expect(q.noise, "dog tracks sprint")
			if kind == "c":
				q.time = 4.0
				await frames(2)
				expect(route.patrol(q).size()==3, "carrier launches three scouts")
	game._respawn(route.STAGES.size()-1)
	place_at(route.end_x-2)
	await frames(12, {"right":true})
	expect(game.finished and game.SAVE.read(path).get("lamp")==route.STAGES.size(), "finished")
	await frames(132)
	var town := get_tree().current_scene
	expect(town != null and town.scene_file_path.ends_with("sand_arrival.tscn"), "town loaded")
	if town != null and town.get("save_to") != null:
		expect(town.save_to == "" and town.planet == "sand" and town.newlook, "town isolated")
		expect(absf(town.player.position.x - town.people.corner("sand_huaishu").x)<40,"town gate")
	if FileAccess.file_exists(path): DirAccess.remove_absolute(path)
	print("WILD END failures=",bad)
	get_tree().quit(1 if bad else 0)
