extends Node2D
## 只画搜查单位。地面、前景、视差、居民和风都是原地图自己的。
const PATROL := preload("res://scripts/wilds/patrol.gd")
const ROUTE := preload("res://scripts/wilds/route.gd")
const PIXEL := preload("res://scripts/steal_text.gd")
const BEAM := preload("res://scripts/drone_beam.gdshader")
const INK := Color("211416")
const PAPER := Color("fff0ce")
const GOLD := Color("ffc570")
var main: Node2D
var route: ROUTE
var fleet: Array[PATROL] = []
var dog: Texture2D
var mast: Texture2D
var mother: Texture2D
var overhead := Node2D.new()
var overlay := Node2D.new()
var cone := ColorRect.new()
var pressure := 0.0

func _sprite(id: String) -> Texture2D:
	var path := "res://art/newlook/west/"+id+".png"
	# 本地画完新动作时，编辑器可能还在用上一版帧数。导出包只用导入的纹理。
	if OS.has_feature("editor") and FileAccess.file_exists(path):
		var atlas := Image.new()
		if atlas.load_png_from_buffer(FileAccess.get_file_as_bytes(path))==OK:
			return ImageTexture.create_from_image(atlas)
	return load(path)

func setup(host: Node2D) -> void:
	main = host
	route = host.route
	dog = _sprite("hound")
	mast = _sprite("watch")
	mother = _sprite("carrier")
	z_index = main.area.chen_z-1
	overhead.z_index = main.area.chen_z+12
	overhead.draw.connect(_deck)
	main.add_child(overhead)
	main.ui.add_child(overlay)
	overlay.draw.connect(_hud)
	for i in 4:
		var craft := PATROL.new()
		main.add_child(craft)
		craft.setup(main)
		fleet.append(craft)
	cone.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cone.size = Vector2(240,150)
	cone.z_index = main.area.chen_z+2
	var shader := ShaderMaterial.new()
	shader.shader = BEAM
	shader.set_shader_parameter("glow",Vector3(0.62,0.43,0.16))
	shader.set_shader_parameter("glow_low",Vector3(0.42,0.26,0.13))
	shader.set_shader_parameter("half_low",64.0)
	shader.set_shader_parameter("half_top",6.0)
	shader.set_shader_parameter("veil",0.50)
	var roof := PackedFloat32Array()
	roof.resize(121)
	shader.set_shader_parameter("roof",roof)
	cone.material = shader
	cone.hide()
	main.add_child(cone)

func refresh(dt: float) -> void:
	var flying := {}
	var nearest := INF
	var lead := -1
	for q in route.hazards:
		for lamp in route.patrol(q):
			if absf(lamp[1]-main.area.origin.x-240)>650: continue
			var id := 0 if q.kind == "s" else 1+int(lamp[6])
			flying[id] = [q,lamp]
			var d := absf(lamp[1]-main.player.position.x)+(0.0 if lamp[4] else 520.0)
			if d < nearest:
				nearest = d
				lead = id
	for i in fleet.size():
		var unit := fleet[i]
		if not flying.has(i):
			unit.park()
			continue
		if i == lead and unit.visible: unit.press = pressure
		unit.follow_lamp(flying[i][0],flying[i][1],dt,i==lead)
	pressure = fleet[lead].press if lead>=0 else 0.0
	var q := route.hazards[2]
	cone.visible = route.stage == 1 and route.beam_on(q)
	if cone.visible:
		var aim := roundf(route.scan(q))
		var lens := Vector2(q.x+roundf(route.gaze(q)*5)-3,roundf(route.floor_at(q.x))-97)
		cone.position = Vector2(aim-120,lens.y)
		var mat := cone.material as ShaderMaterial
		var land := PackedFloat32Array()
		for i in 121: land.append(route.floor_at(aim-120+i*2))
		mat.set_shader_parameter("land",land)
		mat.set_shader_parameter("lens",lens)
		mat.set_shader_parameter("aim",aim)
		mat.set_shader_parameter("ground_y",route.floor_at(aim))
		mat.set_shader_parameter("clock",main.clock)
	queue_redraw()
	overhead.queue_redraw()
	overlay.queue_redraw()

func _draw() -> void:
	var q := route.hazards[2]
	var t := fposmod(q.time,6.45)
	var f := 9
	if q.time>=0 and route.stage==1:
		if t<3.15: f = roundi(3+route.gaze(q)*3)
		if t>=3.15: f = 7 if t<3.28 else 10 if t>5.68 and t<6.09 else 11 if t>=6.09 else 9
	var y := roundf(route.floor_at(q.x))
	draw_texture_rect_region(mast,Rect2(q.x-37,y-129,74,132),Rect2((f%6)*74,floori(f/6.0)*132,74,132))
	var h := route.hazards[1]
	if h.time<0 or h.time>=ROUTE.DOG: return
	var x := route.dog_at(h)
	var foot := Vector2(x,route.floor_at(x)).round()
	var dir := route.dog_way(h)
	var sniff := route.sniffing(h)
	var frame := (12 if sniff else 0)+posmod(floori(h.time*(9 if sniff else 16)),12)
	draw_set_transform(foot,0,Vector2(-dir,1))
	draw_ellipse_shadow()
	draw_texture_rect_region(dog,Rect2(-54,-64,108,66),Rect2((frame%6)*108,floori(frame/6.0)*66,108,66))
	var c := Color("ffb452").lerp(Color("ff4822"),h.lock)
	for i in 24:
		var a := fposmod(h.time*1.7+i*0.618,1.0)
		var u := -82.0+48*a
		var v := -3.0-absf(sin(i*31.0))*17*sin(a*PI)
		draw_rect(Rect2(roundf(u),roundf(v),2,1),Color(c,sin(a*PI)*0.78))
	draw_set_transform(Vector2.ZERO)

func draw_ellipse_shadow() -> void:
	for j in 4: draw_rect(Rect2(-38+4*j,j,75-8*j,1),Color(INK,0.48-j*0.08))

func _deck() -> void:
	var q := route.hazards[3]
	var t: float = q.time
	if t<0 or t>7.5: return
	var pos := route.carrier(t).round()
	var frame := 0
	for i in 3:
		var age := t-ROUTE.DROP-ROUTE.GAP*i
		if age> -0.43 and age<0.7:
			# 图集从左向右排，放艇从右向左。先半开，艇完全离开后再关。
			frame = (2-i)*2+(2 if age> -0.19 and age<0.49 else 1)
	overhead.draw_texture_rect_region(mother,Rect2(pos-Vector2(168,0),Vector2(336,114)),Rect2((frame%2)*336,floori(frame/2.0)*114,336,114))
	for i in 3:
		var age := t-ROUTE.DROP-ROUTE.GAP*i
		if absf(age-0.05)>0.48: continue
		var mouth := pos+Vector2((1-i)*55,96)
		var k := 1.0-absf(age-0.05)/0.48
		overhead.draw_rect(Rect2(mouth-Vector2(roundf(k*18),0),Vector2(roundf(k*36),1)),GOLD)
		for j in 15:
			var f := fposmod(t*2.1+j*0.61,1.0)
			var at := mouth+Vector2(sin(j*4.1)*(15+14*f),f*34)
			overhead.draw_rect(Rect2(at.round(),Vector2(1,2)),Color(GOLD,k*(1-f)))

func caption(s: String, y: int, color: Color, alpha: float, letters := -1) -> void:
	if s.is_empty(): return
	var font := PIXEL.font()
	var width := ceili(font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x)
	var x := floori((480-width)*0.5)
	overlay.draw_rect(Rect2(x-7,y-13,width+14,18),Color(INK,alpha*0.91))
	overlay.draw_string(font,Vector2(x,y),s if letters<0 else s.left(letters),HORIZONTAL_ALIGNMENT_LEFT,-1,14,Color(color,alpha))

func _hud() -> void:
	if main.death>0:
		if main.death<0.82: caption(main.line("caught"),138,PAPER,1.0)
		return
	if main.finished:
		caption(main.line("end"),134,GOLD,1.0)
		return
	if main.speaking!="":
		var age: float = main.radio_time
		var alpha := smoothstep(0,0.12,age)*(1-smoothstep(2.31,2.62,age))
		var baseline := 119 if main.player.position.y-main.area.origin.y>167 else 68
		caption(main.line(main.speaking),baseline,GOLD,alpha,int(age*32))
	if main._retry>0: caption(main.line("saved" if main._saved else "error"),30,GOLD,minf(1,main._retry*3))
	if main.tip!="": caption(main.line(main.tip),252,PAPER,1.0)
	if main.alarm>0.0:
		var p: Vector2 = (main.player.position-main.area.origin-Vector2(15,71)).round()
		overlay.draw_rect(Rect2(p,Vector2(30,4)),INK)
		overlay.draw_rect(Rect2(p+Vector2.ONE,Vector2(roundf(main.alarm*28),2)),Color("ff6842"))
