extends Node2D
## 新区域测试场景。坐标均为主层原生像素；路面、梯子、门口与美术使用同一份 walk.json。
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
var cam := Camera2D.new()
var size_px := VIEW
var elapsed := 0.0
var facing := 1
var active_move := false
var transferring := false
var marker := Node2D.new()
var effects := Node2D.new()

func v(p) -> Vector2:
	return Vector2(float(p[0]),float(p[1]))

func _ready() -> void:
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
	return key == "" or key == "always" or flag(key)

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
		get_tree().set_meta("cloud_"+k,not flag(k))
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
		trigger(e.keycode == KEY_Q)
		get_viewport().set_input_as_handled()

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
	active_move = old.distance_to(foot) > 0.01
	if absf(old.x-foot.x) > 0.01: facing = 1 if foot.x > old.x else -1
	elapsed += dt
	sync_view()

func cam_origin() -> Vector2:
	var target := foot-Vector2(200,203)
	return target.clamp(Vector2.ZERO,(size_px-VIEW).max(Vector2.ZERO)).round()

func sync_view() -> void:
	var origin := cam_origin()
	cam.position = origin + VIEW/2
	cam.force_update_scroll()
	for i in layers.size(): layers[i].position = origin - (origin*ratios[i]).round()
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
		for xy in e.get("points",[]):
			var point := v(xy)
			min_y = minf(min_y,point.y)
			max_y = maxf(max_y,point.y)
			ok = ok and Rect2(Vector2.ZERO,size_px).grow(1).has_point(point)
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
		get_tree().set_meta("cloud_"+k,false)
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
	var section := itinerary[step].split("#",false,1)
	for d in book.get("doors",[]):
		if str(d.to) == section[0] and (section.size()==1 or str(d.at)==section[1]):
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
	for item in book.get("effects",[]):
		var p := v(item.p)
		if not Rect2(o-Vector2(100,100),VIEW+Vector2(200,200)).has_point(p): continue
		var wh := v(item.get("size",[16,3]))
		match str(item.kind):
			"ration_water","assay_water":
				var wet := flag("publicwater") if item.kind == "ration_water" else not flag("publicwater")
				var q := (p-wh/2).round()
				if wet:
					effects.draw_colored_polygon(PackedVector2Array([q+Vector2(1,1),q+Vector2(wh.x-3,0),q+Vector2(wh.x,1),q+Vector2(wh.x-3,wh.y),q+Vector2(4,wh.y)]),Color8(136,158,150))
					var offset := roundf((0.5+0.5*sin(elapsed*0.6))*wh.x*0.22)
					effects.draw_line(q+Vector2(2+offset,1),q+Vector2(wh.x*0.54+offset,1),Color8(211,199,162),1)
				else:
					effects.draw_line(q+Vector2(4,wh.y),q+Vector2(wh.x-4,wh.y),Color8(145,106,91),1)
			"sifting":
				for j in 12:
					var age := fposmod(elapsed*(0.16+float(j%5)*0.016)+j*0.177,1)
					var pos := p+Vector2(wh.x*(age*0.5+0.13*sin(age*5+j)),wh.y*age)
					effects.draw_rect(Rect2(pos.round(),Vector2(2 if j%5==0 else 1,1)),Color8(184,130,99,roundi(120*(1-age))))
