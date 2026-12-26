extends Node2D
## 2026-12-07 冰脉城扩建。街道走门，暗井内集中换层。坐标均为主层原生像素；路面、梯子、门口与美术使用同一份 walk.json。
## 方向键 / WASD 沿路走，分岔处按对应方向。Shift 快走，E 或空格进门 / 操作设备。
@export var area_id := ""
const CHEN := preload("res://art/characters/chen/chen_oscar.png")
const VIEW := Vector2(480,270)
var book: Dictionary
var nodes: Dictionary
var foot := Vector2.ZERO
var anchor := ""
var edge: Dictionary = {}
var dist := 0.0
var edge_len := 0.0
var track := PackedVector2Array()
var along := Vector2.RIGHT
var layers: Array[Sprite2D] = []
var ratios: Array[Vector2] = []
var chen := Sprite2D.new()
var lift_car: Sprite2D
var cam := Camera2D.new()
var size_px := VIEW
var elapsed := 0.0
var facing := 1
var active_move := false
var transferring := false
var marker := Node2D.new()
var effects := Node2D.new()
var rotors: Array[Sprite2D] = []

const SIGN_FACE := preload("res://fonts/PixelFont_ui.ttf")
const WAYFINDING := {
	"snow_spindle":["中央吊轮井","Hoist shaft","Puits central"],
	"snow_orefold":["矿背斜","Old workings","Ancienne mine"],
	"snow_stair":["换层井","Stairwell","Cage d'escalier"],
	"snow_solarium":["初照台","First Light","Première Lumière"],
	"snow_quarters":["归班街","Shift End","Quartier des équipes"],
	"snow_deepvein":["灯骨湖","Lamplake","Lac des lampes"],
	"snow_power":["地热发电站","Power station","Centrale"],
	"snow_heat":["供暖站","Heat plant","Chaufferie"],
	"snow_fan":["通风井","Air shaft","Aération"],
	"snow_waste":["废料压缩站","Compactor","Compacteur"],
	"fungal_bellworks":["倾钟埠","Bell wharf","Quai de la cloche"],
	"cold":["冰窟住街","Ice dwellings","Maisons de glace"],
	"black":["旧货市","Flea market","Marché aux puces"],
	"worker":["工人街","Workers' row","Rue ouvrière"],
	"market":["配给市","Ration market","Marché des rations"],
	"rich":["暖层住宅","Warm quarter","Quartier chaud"],
	"arcade":["玻璃商廊","Glass arcade","Galerie vitrée"],
	"garden":["地下公园","Underground park","Parc souterrain"],
	"square":["井灯广场","Lamplight square","Place de la lampe"],
	"theatre":["影戏院外","Cinema entrance","Entrée du cinéma"],
	"inside":["放映厅","Auditorium","Salle de cinéma"],
	"foyer":["露台","Terrace","Terrasse"],
	"upper":["上层检修口","Upper landing","Palier supérieur"],
	"lower":["下层检修口","Lower landing","Palier inférieur"],
	"badge":["工牌","Work badge","Badge de travail"],
	"pass":["通行证","Lift pass","Laissez-passer"],
	"fanoff":["风机","Fan","Ventilateur"],
	"coldheat":["供暖分流","Heat valve","Vanne de chauffage"],
	"poweroff":["总闸","Main power","Disjoncteur"],
	"strike":["停工铃","Shift bell","Cloche de la mine"],
	"scanned":["需通行证","Pass required","Laissez-passer requis"],
	"locked":["需工牌","Badge required","Badge requis"],
	"oneway":["单向","One way","Sens unique"],
	"east":["东井","East shaft","Puits est"],
	"west":["西井","West shaft","Puits ouest"],
	"ride":["货梯","Freight lift","Monte-charge"],
	"off":["停运","Stopped","Arrêté"]
}
var sign_language := 1

func read_sign_language() -> void:
	var config := ConfigFile.new()
	var code := OS.get_locale_language()
	if config.load("user://settings.cfg") == OK:
		var stored := str(config.get_value("game","lang",""))
		if not stored.is_empty(): code = stored
	sign_language = 0 if code.begins_with("zh") else (2 if code.begins_with("fr") else 1)

func sign_word(k: String) -> String:
	return str(WAYFINDING[k][sign_language])

func sign_at(key: String) -> String:
	var items := PackedStringArray()
	for d in book.get("doors",[]):
		if str(d.at) != key: continue
		var goal := str(d.to)
		var dest := str(d.entry)
		var req := str(d.get("requires",""))
		if goal == "snow_orefold" and area_id == goal:
			goal = "upper" if v(nodes[dest]).y < foot.y else "lower"
		elif goal == "snow_stair":
			goal = "east" if dest.begins_with("east") else "west"
		elif goal in ["snow_solarium","snow_quarters"] and WAYFINDING.has(dest):
			goal = dest
		var suffix := ""
		if not allowed(req): suffix = "  /  " + sign_word("locked" if req == "badge" else "scanned")
		elif d.get("oneway",false) or (area_id == "snow_waste" and key in ["vent","can"]):
			suffix = "  /  " + sign_word("oneway")
		items.append("E   " + sign_word(goal) + suffix)
	for act in book.get("actions",[]):
		if str(act.at) == key: items.append("Q   " + sign_word(str(act.flag)))
	if area_id == "snow_spindle" and (key.ends_with("lift") or key=="surface"):
		var condition := "" if allowed("lift") else ("   " + sign_word("off" if flag("poweroff") else "scanned"))
		items.append("W / S   " + sign_word("ride") + condition)
	return "     ".join(items)

func draw_sign(key: String) -> void:
	var line := sign_at(key)
	if line.is_empty(): return
	var width := ceilf(SIGN_FACE.get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,12).x)
	var base := cam_origin()
	var pos := Vector2(clampf(roundf(foot.x-width*0.5),base.x+14,base.x+466-width),maxf(base.y+20,roundf(foot.y)-78))
	marker.draw_rect(Rect2(pos-Vector2(8,14),Vector2(width+16,21)),Color8(25,24,40,233))
	marker.draw_string(SIGN_FACE,pos,line,HORIZONTAL_ALIGNMENT_LEFT,-1,12,Color8(246,227,199))

func v(p) -> Vector2:
	return Vector2(float(p[0]),float(p[1]))

func _ready() -> void:
	read_sign_language()
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	book = JSON.parse_string(FileAccess.get_file_as_string("res://art/%s/walk.json" % area_id))
	nodes = book.nodes
	size_px = v(book.size)
	for spec in book.layers:
		var spr := Sprite2D.new()
		spr.name = str(spec.name)
		spr.texture = load("res://art/%s/%s.png" % [area_id,spec.name])
		spr.centered = false
		spr.z_index = 10 * layers.size()
		add_child(spr)
		layers.append(spr)
		ratios.append(v(spec.speed))
		if str(spec.name).to_lower() == "main": chen.z_index = spr.z_index + 2
	if area_id == "snow_spindle":
		lift_car = Sprite2D.new()
		lift_car.name = "PassengerCage"
		lift_car.texture = load("res://art/snow_spindle/cabin.png")
		lift_car.centered = false
		lift_car.offset = Vector2(-45,-100)
		lift_car.z_index = chen.z_index - 1
		lift_car.hide()
		add_child(lift_car)
	chen.name = "Chen"
	chen.texture = CHEN
	chen.region_enabled = true
	chen.centered = false
	add_child(chen)
	cam.name = "Camera"
	add_child(cam)
	cam.make_current()
	add_child(effects)
	effects.z_index = chen.z_index - 1
	effects.draw.connect(draw_effects)
	for fx in book.get("effects",[]):
		if fx.kind != "fan_sprite": continue
		var rotor := Sprite2D.new()
		rotor.texture = load("res://art/%s/%s.png"%[area_id,fx.sprite])
		rotor.position = v(fx.p)
		effects.add_child(rotor)
		rotors.append(rotor)
		var guard := Sprite2D.new()
		guard.centered = false
		guard.texture = load("res://art/%s/%s.png"%[area_id,fx.guard])
		effects.add_child(guard)
	add_child(marker)
	marker.z_index = chen.z_index + 1
	marker.draw.connect(draw_mark)
	anchor = str(book.spawn)
	var incoming: String = str(get_tree().get_meta("cloud_entry",""))
	if nodes.has(incoming): anchor = incoming
	if get_tree().has_meta("cloud_entry"): get_tree().remove_meta("cloud_entry")
	foot = v(nodes[anchor])
	sync_view()
	if "--area-audit" in OS.get_cmdline_user_args():
		call_deferred("audit")
	if "--door-tour" in OS.get_cmdline_user_args():
		call_deferred("door_tour")

func flag(key: String) -> bool:
	return bool(get_tree().get_meta("cloud_"+key,false))

func allowed(key: String) -> bool:
	match key:
		"", "always": return true
		"scanned": return flag("pass") or flag("poweroff")
		"lift": return flag("pass") and not flag("poweroff")
		"work": return flag("badge") or flag("pass") or flag("poweroff")
		_: return flag(key)

func context_node() -> String:
	if not anchor.is_empty(): return anchor
	if edge.is_empty(): return ""
	for key in [edge.a,edge.b]:
		if foot.distance_to(v(nodes[key])) <= 12: return str(key)
	return ""

func trigger(device_only := false) -> void:
	var key := context_node()
	for d in book.get("doors",[]):
		if not device_only and str(d.at) == key and allowed(str(d.get("requires",""))):
			transfer(d)
			return
	for act in book.get("actions",[]):
		if str(act.at) != key: continue
		var k := str(act.flag)
		get_tree().set_meta("cloud_"+k,true if k in ["pass","badge"] else not flag(k))
		marker.queue_redraw()
		return

func transfer(d: Dictionary) -> void:
	if transferring: return
	transferring = true
	get_tree().set_meta("cloud_entry",str(d.entry))
	var err := get_tree().change_scene_to_file("res://scenes/%s_test.tscn" % str(d.to))
	if err != OK:
		transferring = false
		push_error("无效的房间入口 %s" % str(d))

func _unhandled_key_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_E,KEY_SPACE,KEY_ENTER,KEY_Q]:
		get_viewport().set_input_as_handled()
		trigger(e.keycode == KEY_Q)

func points_of(e: Dictionary) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for xy in e.get("points",[]): pts.append(v(xy))
	if pts.is_empty() or pts[0] != v(nodes[e.a]): pts.insert(0,v(nodes[e.a]))
	if pts[-1] != v(nodes[e.b]): pts.append(v(nodes[e.b]))
	return pts

func open_edge(e: Dictionary, reverse: bool) -> void:
	track = points_of(e)
	if reverse: track.reverse()
	edge_len = 0
	for i in range(1,track.size()): edge_len += track[i-1].distance_to(track[i])
	dist = 0
	along = (track[-1]-track[0]).normalized()
	edge = e.duplicate()
	edge["from"] = e.b if reverse else e.a
	edge["target"] = e.a if reverse else e.b
	anchor = ""

func choose(dir: Vector2) -> bool:
	var best := 0.23
	var result: Dictionary = {}
	var rev := false
	for e in book.paths:
		if not allowed(str(e.get("requires",""))): continue
		var r: bool = str(e.b) == anchor
		if str(e.a) != anchor and not r: continue
		if r and bool(e.get("oneway",false)): continue
		var pts := points_of(e)
		if r: pts.reverse()
		var heading := (pts[-1]-pts[0]).normalized()
		var tangent := (pts[1]-pts[0]).normalized()
		var score := maxf(dir.dot(heading),dir.dot(tangent)*0.96)
		if score > best:
			best = score
			result = e
			rev = r
	if result.is_empty(): return false
	open_edge(result,rev)
	return true

func advance(px: float) -> void:
	dist = clampf(dist + px,0.0,edge_len)
	var rest := dist
	for i in range(1,track.size()):
		var l := track[i-1].distance_to(track[i])
		if rest <= l and l > 0:
			foot = track[i-1].lerp(track[i],rest/l)
			break
		rest -= l
	if dist <= 0.001 or dist >= edge_len-0.001:
		anchor = str(edge["from"] if dist <= 0.001 else edge.target)
		foot = v(nodes[anchor])
		edge = {}

func near_branch(dir: Vector2) -> bool:
	if edge.is_empty() or absf(dir.dot(along)) > 0.56: return false
	var best_key := ""
	var best_dist := 9.6
	for key in [edge.a,edge.b]:
		var gap := foot.distance_to(v(nodes[key]))
		if gap < best_dist:
			best_key = str(key)
			best_dist = gap
	if best_key == "": return false
	var stored := edge
	var old_track := track
	var old_len := edge_len
	var old_dir := along
	var old_dist := dist
	var from := str(stored["from"])
	var to := str(stored.target)
	anchor = best_key
	if choose(dir):
		if str(edge.target) != from and str(edge.target) != to:
			foot = v(nodes[best_key])
			return true
	# Before switching, reject a result which would just reselect the current track.
	edge = stored
	track = old_track
	edge_len = old_len
	along = old_dir
	dist = old_dist
	anchor = ""
	return false

func _physics_process(dt: float) -> void:
	if transferring: return
	var dir := Input.get_vector("ui_left","ui_right","ui_up","ui_down")
	if Input.is_physical_key_pressed(KEY_A): dir.x = -1
	if Input.is_physical_key_pressed(KEY_D): dir.x = 1
	if Input.is_physical_key_pressed(KEY_W): dir.y = -1
	if Input.is_physical_key_pressed(KEY_S): dir.y = 1
	var old := foot
	if dir.length_squared() > 0:
		dir = dir.normalized()
		near_branch(dir)
		if not edge.is_empty() or choose(dir):
			var axis := dir.dot(along)
			# 回折梯可用上/下爬完整段；走进水平踏板也可沿入口切线继续。
			if absf(axis) < 0.15: axis = dir.dot((track[1]-track[0]).normalized())
			if bool(edge.get("oneway",false)): axis = maxf(axis,0)
			if absf(axis) > 0.14: advance(signf(axis)*dt*(220.0 if Input.is_physical_key_pressed(KEY_SHIFT) else 125.0)*DevWarp.speed_mul())
	var riding := lift_car != null and old.x == 1770.0 and foot.x == old.x
	active_move = not riding and old.distance_to(foot) > 0.01
	if absf(old.x-foot.x) > 0.01: facing = 1 if foot.x > old.x else -1
	elapsed += dt
	for rotor in rotors:
		if not flag("fanoff"): rotor.rotation = fmod(rotor.rotation+dt*1.25,TAU)
	sync_view()

func cam_origin() -> Vector2:
	var target := foot-Vector2(200,203)
	if area_id == "snow_stair":
		target.x = 0 if foot.x < 560 else 640
	if area_id == "fungal_dropwell":
		target.y = remap(foot.y,78,286,0,135) if foot.y<=286 else remap(foot.y,286,497,135,270)
	if area_id == "snow_fan":
		target.y = remap(foot.y,75,277,0,123) if foot.y<=277 else remap(foot.y,277,487,123,270)
	elif area_id == "snow_waste":
		var offset := remap(clampf(foot.x,200,345),200,345,251,203) if foot.x<345 else remap(clampf(foot.x,345,446),345,446,203,168)
		target.y = foot.y-offset
	elif area_id == "snow_heat":
		target.x = remap(foot.x,194,402,0,130) if foot.x<=402 else remap(foot.x,402,607,130,240)
	elif area_id == "snow_power":
		var depth := clampf(inverse_lerp(366,496,foot.y),0,1)
		target.x = foot.x - 200 + depth*20
		target.y = foot.y-209-depth*17
	return target.clamp(Vector2.ZERO,(size_px-VIEW).max(Vector2.ZERO)).round()

func sync_view() -> void:
	var origin := cam_origin()
	cam.position = origin + VIEW/2
	cam.force_update_scroll()
	for i in layers.size(): layers[i].position = origin - (origin*ratios[i]).round()
	if lift_car and str(edge.get("kind","")) == "lift":
		lift_car.show()
		lift_car.position = foot.round()
	elif lift_car and lift_car.visible and foot.x == 1770.0:
		lift_car.position = foot.round()
	chen.position = foot.round()
	chen.flip_h = facing < 0
	chen.offset = Vector2(-40 if chen.flip_h else -28,-57 if active_move else -56)
	chen.region_rect = Rect2((18 + int(elapsed*10)%6 if active_move else 7 + int(elapsed*10)%4)*68,0,68,60)
	marker.queue_redraw()
	effects.queue_redraw()

func draw_mark() -> void:
	# 只在走到门或设备跟前显示小图形，已操作的开关改为亮色。
	var key := context_node()
	if key == "": return
	if Input.is_key_pressed(KEY_TAB):
		draw_sign(key)
		return
	for spec in book.get("doors",[])+book.get("actions",[]):
		if str(spec.at) != key: continue
		var pt := v(nodes[key]) + Vector2(23,-32)
		var c := Color8(229,217,192) if allowed(str(spec.get("requires",""))) else Color8(164,109,115)
		marker.draw_rect(Rect2(pt-Vector2(4,4),Vector2(9,9)),Color8(57,53,68))
		if spec.has("to"):
			marker.draw_polyline(PackedVector2Array([pt+Vector2(-1,-2),pt+Vector2(1,0),pt+Vector2(-1,2)]),c)
		else:
			marker.draw_circle(pt,2,Color8(146,210,177) if flag(str(spec.flag)) else c)
		return

func audit() -> void:
	var ok := not nodes.is_empty()
	var min_y := 1e7
	var max_y := -1e7
	for xy in nodes.values():
		var p := v(xy)
		min_y = minf(min_y,p.y)
		max_y = maxf(max_y,p.y)
		ok = ok and Rect2(Vector2.ZERO,size_px).grow(1).has_point(p)
	var motions := 0
	for e in book.paths:
		for r in [false,true]:
			if r and bool(e.get("oneway",false)): continue
			open_edge(e,r)
			var dest := str(edge.target)
			advance(edge_len*0.43)
			var mid := foot
			if edge.is_empty(): ok = false; continue
			advance(edge_len)
			ok = ok and anchor == dest and mid.distance_to(foot)>0.1
			sync_view()
			var o := cam_origin()
			for i in layers.size():
				var tex := layers[i].texture
				var uv := (o*ratios[i]).round()
				ok = ok and tex != null
				if tex != null:
					ok = ok and (uv+VIEW).x <= tex.get_size().x and (uv+VIEW).y <= tex.get_size().y
			motions += 1
	for d in book.get("doors",[]):
		var db: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/%s/walk.json"%d.to))
		ok = ok and db.nodes.has(d.entry) and nodes.has(d.at) and ResourceLoader.exists("res://scenes/%s_test.tscn"%d.to)
	# 操作真实设备后检查许可逻辑。每台设施只在这次测试进程内切换、复原。
	for act in book.get("actions",[]):
		var k := str(act.flag)
		anchor = str(act.at)
		edge = {}
		foot = v(nodes[anchor])
		get_tree().set_meta("cloud_"+k,false)
		trigger(true)
		ok = ok and flag(k)
		if k == "fanoff":
			ok = ok and allowed("fanoff") and not rotors.is_empty() and rotors[0].texture != null
		if k == "pass": ok = ok and allowed("scanned") and allowed("lift")
		if k == "poweroff":
			get_tree().set_meta("cloud_pass",true)
			ok = ok and allowed("scanned") and not allowed("lift")
			get_tree().set_meta("cloud_pass",false)
		if k == "badge": ok = ok and allowed("work") and not allowed("scanned")
		get_tree().set_meta("cloud_"+k,false)
	var tolerance := true
	if area_id == "fungal_dropwell":
		anchor = "foot"
		foot = v(nodes[anchor])
		tolerance = choose(Vector2.LEFT)
		if tolerance:
			advance(2.0)
			tolerance = near_branch(Vector2.UP) and str(edge.target) == "low"
			advance(4.0)
			tolerance = tolerance and foot.y < v(nodes["foot"]).y - 3.0
		ok = ok and tolerance
	print("LADDER_APPROACH ",area_id," ",tolerance)
	print("AREA_AUDIT ",area_id," ","PASS" if ok else "FAIL"," edges_traversed=",motions," elevation=",max_y-min_y," layers=",layers.size()," doors=",book.get("doors",[]).size())
	get_tree().quit(0 if ok else 1)

func door_tour() -> void:
	# 通过真正的 change_scene_to_file 连续过门，逐个核对落脚点。仅 headless 验证时执行。
	var itinerary := PackedStringArray()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--itinerary="): itinerary = arg.trim_prefix("--itinerary=").split(",")
	var step := int(get_tree().get_meta("cloud_step",0))
	if step>0:
		var want: String = str(get_tree().get_meta("cloud_want",""))
		if anchor != want or not foot.is_equal_approx(v(nodes[anchor])):
			print("DOOR_TOUR FAIL ",area_id," ",anchor," ",want)
			get_tree().quit(1)
			return
	if step >= itinerary.size():
		print("DOOR_TOUR PASS transfers=",step," last=",area_id," node=",anchor)
		get_tree().quit()
		return
	for d in book.get("doors",[]):
		if str(d.to) == itinerary[step]:
			get_tree().set_meta("cloud_step",step+1)
			get_tree().set_meta("cloud_want",str(d.entry))
			anchor = str(d.at)
			foot = v(nodes[anchor])
			trigger()
			return
	print("DOOR_TOUR FAIL no door ",area_id," -> ",itinerary[step])
	get_tree().quit(1)


func draw_effects() -> void:
	var o := cam_origin()
	# A stopped ore line brings a pair of company inspectors to the public queue.
	if area_id == "snow_spindle" and flag("strike"):
		for p in [Vector2(1535,892),Vector2(1549,891)]:
			effects.draw_colored_polygon(PackedVector2Array([p+Vector2(-4,-23),p+Vector2(3,-23),p+Vector2(6,-7),p+Vector2(3,-5),p+Vector2(4,0),p+Vector2(1,0),p+Vector2(-1,-5),p+Vector2(-3,0),p+Vector2(-5,0)]),Color8(64,58,75))
			effects.draw_rect(Rect2(p+Vector2(-3,-29),Vector2(5,6)),Color8(167,147,147))
			effects.draw_rect(Rect2(p+Vector2(-5,-30),Vector2(9,3)),Color8(70,67,84))
			effects.draw_line(p+Vector2(-2,-22),p+Vector2(2,-19),Color8(173,159,142),1)
	if area_id.begins_with("fungal"):
		var count := 21 if area_id == "fungal_bellworks" else 7
		for i in count:
			var t := elapsed*(1.5+float(i%4)*0.6)
			var x := fposmod(i*79.7 + sin(elapsed*0.33+i)*5-o.x*0.61,484)
			var y := fposmod(i*i*13.3-t-o.y*0.57,275)
			var q := o + Vector2(x,y).round()
			var c := Color8(255,213,184,185) if i%3==0 else Color8(255,215,225,160)
			effects.draw_rect(Rect2(q,Vector2.ONE),c)
			if i%5==0 and sin(elapsed+i)>0.32: effects.draw_rect(Rect2(q-Vector2.ONE,Vector2(3,3)),Color8(244,185,170,42))
	for fx in book.get("effects",[]):
		var p := v(fx.p)
		if not Rect2(o-Vector2(160,150),VIEW+Vector2(320,300)).has_point(p): continue
		match str(fx.kind):
			"fan":
				var radius := float(fx.get("radius",29))
				var rot := 0.17 if flag("fanoff") else elapsed*1.9
				for i in 6:
					var axis := Vector2.from_angle(rot+TAU*i/6)
					var n := axis.orthogonal()
					effects.draw_colored_polygon(PackedVector2Array([p+axis*4,p+axis*radius+n*4,p+axis*(radius-3)+n*radius*0.32,p+axis*7+n*3]),Color8(117,108,132))
				effects.draw_circle(p,4,Color8(178,165,178))
			"fog":
				if not flag("fanoff"): continue
				for i in 5:
					var q := p+Vector2(sin(elapsed*0.22+i)*19+i*24,cos(elapsed*0.19+i)*5+i%3*3)
					effects.draw_set_transform(q,0,Vector2(3.6,0.7))
					effects.draw_circle(Vector2.ZERO,5,Color8(220,208,227,68))
				effects.draw_set_transform(Vector2.ZERO)
			"lamp","grow","heater","ore":
				var lit := not flag("poweroff")
				if fx.kind=="grow": lit = lit and not flag("coldheat")
				if fx.kind=="heater": lit = flag("coldheat")
				if fx.kind=="ore": lit = not flag("strike")
				var wh := v(fx.get("size",[15,7]))
				if wh.x < 20 or fx.kind=="ore":
					effects.draw_rect(Rect2(p-wh/2,wh),Color8(245,216,165,150) if lit else Color8(64,57,77,202))
				elif fx.kind=="heater" and lit:
					# Only heated cracks and reflected steam change colour. Preserve the room artwork.
					for i in 3:
						var q := p + Vector2(i*6-5,0)
						effects.draw_line(q+Vector2(0,5),q+Vector2(3,-3),Color8(237,175,138,140),2)
					effects.draw_line(p+Vector2(-13,10),p+Vector2(9,10),Color8(241,190,143,120),2)
				elif fx.kind!="heater" and not lit:
					var q := p-wh/2
					effects.draw_colored_polygon(PackedVector2Array([q+Vector2(5,0),q+Vector2(wh.x-6,0),q+Vector2(wh.x,5),q+wh,q+Vector2(0,wh.y),q+Vector2(0,5)]),Color8(50,46,65,155))
					if fx.kind=="grow":
						for j in 5:
							var stem := q+Vector2(11+j*16,wh.y-1)
							effects.draw_polyline(PackedVector2Array([stem,stem+Vector2(2,-10),stem+Vector2(8,-6)]),Color8(99,86,91),2)
			"scanner":
				effects.draw_rect(Rect2(p,Vector2(3,7)),Color8(140,208,173) if allowed("work" if area_id=="snow_orefold" else "scanned") else Color8(199,114,131))
			"lift":
				var amplitude := float(fx.get("travel",62))
				var y := (sin(elapsed*0.20)*0.5+0.5)*amplitude if not flag("poweroff") else amplitude
				var q := p+Vector2(0,round(y))
				effects.draw_line(p+Vector2(-14,-133),q+Vector2(-14,0),Color8(91,79,99),2)
				effects.draw_line(p+Vector2(13,-133),q+Vector2(13,0),Color8(103,91,108),2)
				effects.draw_colored_polygon(PackedVector2Array([q+Vector2(-19,-2),q+Vector2(18,-2),q+Vector2(17,13),q+Vector2(10,23),q+Vector2(-9,23),q+Vector2(-18,15)]),Color8(59,55,79))
				effects.draw_polyline(PackedVector2Array([q+Vector2(-18,1),q+Vector2(16,1),q+Vector2(15,11),q+Vector2(9,20)]),Color8(149,136,159),2)
				effects.draw_line(q+Vector2(-14,12),q+Vector2(14,12),Color8(100,88,105),3)
