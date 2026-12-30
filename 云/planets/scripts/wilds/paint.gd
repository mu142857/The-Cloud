extends Node2D
## 只画搜查单位。地面、前景、视差、居民和风都是原地图自己的。
const PIXEL_TURN := preload("res://planets/scripts/pixel_turn.gd")
const PIXEL_DRAW := preload("res://planets/scripts/pixel_draw.gd")
const PATROL := preload("res://planets/scripts/wilds/patrol.gd")
const ROUTE := preload("res://planets/scripts/wilds/route.gd")
const PIXEL := preload("res://planets/scripts/steal_text.gd")
const BEAM := preload("res://planets/scripts/drone_beam.gdshader")
const CRAB := preload("res://planets/art/newlook/west/crab.png")
const LID := preload("res://planets/art/newlook/west/lid.png")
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
var extension := 0.0

func _sprite(id: String) -> Texture2D:
	var path := "res://planets/art/newlook/west/"+id+".png"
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
	extension = move_toward(extension,1.0 if main.offer_lid() else 0.0,dt*5.5)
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
	var t := fposmod(q.time,ROUTE.EYE_CYCLE)
	var f := 9
	if q.time>=0 and route.stage==1:
		if t<ROUTE.SHUT: f = roundi(3+route.gaze(q)*3)
		elif t<ROUTE.SHUT+0.10: f = 7
		elif t<ROUTE.SHUT+0.18: f = 8
		elif t>=ROUTE.WIND_UP: f = 10 if t<ROUTE.WIND_UP+0.42 else 11
	var y := roundf(route.floor_at(q.x))
	draw_texture_rect_region(mast,Rect2(q.x-37,y-129,74,132),Rect2((f%6)*74,floori(f/6.0)*132,74,132))
	if route.stage==1 and q.time>=0 and t>=ROUTE.SHUT:
		# 镜头右侧三枚铜灯从下到上依次预热，最后眼皮抬起。
		var dx := -2 if f==10 else -4 if f==11 or f==7 else -3 if f==8 else 0
		for i in 3:
			var lamp := Vector2(q.x+16+dx,y-97-i*4)
			var lit := t>=ROUTE.SHUT+0.30+1.1*i
			draw_rect(Rect2(lamp-Vector2(3,1),Vector2(6,3)),Color("82402a") if lit else INK)
			if lit:
				draw_rect(Rect2(lamp-Vector2(2,1),Vector2(4,2)),GOLD)
				draw_rect(Rect2(lamp,Vector2(2,1)),PAPER)
	_crab(q,t)
	var h := route.hazards[1]
	if h.time<0 or h.time>=ROUTE.DOG: return
	# 疾跑刮出的沙印留下来，铜鼻复查时能看清它在追什么。
	for i in h.marks.size():
		var px: float = h.marks[i]
		var ground := Vector2(px,route.floor_at(px)+1+i%2*2).round()
		var opacity := 1.0-smoothstep(5.5,6.3,h.time)
		draw_rect(Rect2(ground-Vector2(5,0),Vector2(9,2)),Color(INK,0.70*opacity))
		draw_rect(Rect2(ground-Vector2(3,-2),Vector2(5,1)),Color(GOLD,0.82*opacity))
		for j in 3:
			draw_rect(Rect2(ground+Vector2(j*3-4,-1-j%2),Vector2(2,1)),Color(INK,opacity))
	var x := route.dog_at(h)
	var foot := Vector2(x,route.floor_at(x)).round()
	var dir := route.dog_way(h)
	var sniff := route.sniffing(h)
	var crouch: bool = h.time>=ROUTE.CROUCH and h.time<ROUTE.LEAP
	var flight := route.flight(h)
	var frame := (12 if sniff or crouch else 0)+posmod(floori(h.time*(9 if sniff else 18)),12)
	if flight>0 and flight<1: frame = 2 if flight<0.55 else 7
	draw_set_transform(foot,0,Vector2(-dir,1))
	draw_ellipse_shadow()
	# 落脚点留在地上。起扑后身体腾空，刹住时从后爪扬起沙雾。
	var burst: float = h.time-(route.reach_lid if route.chase == ROUTE.LEAP else ROUTE.LAND)
	if burst>0 and burst<0.5:
		for i in 24:
			var a := burst*2.0
			var spread := Vector2((i%9-4)*(4+10*a),-absf(sin(i*5.0))*29*sin(PI*a))
			draw_rect(Rect2(spread.round(),Vector2(3,2)),Color(GOLD,0.78*(1-a)))
	var rise := roundf((40 if route.chase == ROUTE.LEAP else 17)*4*flight*(1.0-flight))
	draw_set_transform(foot-Vector2(0,rise),0,Vector2(-dir,1))
	draw_texture_rect_region(dog,Rect2(-54,-64,108,66),Rect2((frame%6)*108,floori(frame/6.0)*66,108,66))
	var c := Color("ffb452").lerp(Color("ff4822"),1.0 if crouch or sniff else h.lock)
	if crouch or sniff:
		var lens := Vector2(-43,-16 if sniff else -20)
		for r in [11,7,4]: PIXEL_DRAW.disc(self,lens,r,Color(c,0.16+0.08*sin(h.time*22)))
		draw_rect(Rect2(lens-Vector2(2,1),Vector2(4,2)),PAPER)
	for i in 24:
		var a := fposmod(h.time*1.7+i*0.618,1.0)
		var u := (-106.0 if flight>0 and flight<1 else -82.0)+48*a
		var v := -3.0-absf(sin(i*31.0))*17*sin(a*PI)
		draw_rect(Rect2(roundf(u),roundf(v),2,1),Color(c,sin(a*PI)*0.78))
	draw_set_transform(Vector2.ZERO)

func draw_ellipse_shadow() -> void:
	for j in 4: draw_rect(Rect2(-38+4*j,j,75-8*j,1),Color(INK,0.48-j*0.08))

func _crab(eye: Dictionary,t: float) -> void:
	var x := route.zero.x+route.crab
	var y := route.below(x)
	var slope := (route.below(x+4)-route.below(x-4))/8
	var frame := 0
	if route.scurrying:
		frame = 4+posmod(floori(main.clock*19),8)
	elif route.crab==ROUTE.SHELL:
		if eye.time>=0 and t>ROUTE.SHUT-0.38:
			frame = clampi(1+floori((t-ROUTE.SHUT+0.38)*8),1,3)
	elif route.crab==ROUTE.FORK or route.crab==ROUTE.STAIRS:
		frame = 2 if sin(main.clock*5)<0.65 else 3
	var at := Vector2(x,y).round()
	# 桥下会整体压暗，保留釉面上一点反光，避免它和台阶黏成一块。
	var shade := Color.WHITE.lerp(Color(1.35,1.55,1.60),smoothstep(15,73,y-route.floor_at(x)))
	# 趴在斜坡上：一列一列上下错开，不转，转了边是光滑的。
	var from := 0
	while from<34:
		var down := roundi((from-16.5)*slope)
		var to := from+1
		while to<34 and roundi((to-16.5)*slope)==down: to += 1
		var a := maxi(from,6)
		var b := mini(to,28)
		if b>a: draw_rect(Rect2(at.x-17+a,at.y+down,b-a,2),Color(INK,0.60))
		draw_texture_rect_region(CRAB,Rect2(at.x-17+from,at.y-23+down,to-from,24),Rect2((frame%4)*34+from,floori(frame/4.0)*24,to-from,24),shade)
		from = to

func _lid_label() -> Rect2:
	var width := ceilf(PIXEL.font().get_string_size(main.line("flick"),HORIZONTAL_ALIGNMENT_LEFT,-1,14).x)+12
	var tip: Vector2 = main.player.feet()-main.area.origin
	return Rect2(roundf(clampf(tip.x-35-width*0.5,3,477-width)),roundf(tip.y-68),width,18)

func lid_hit(at: Vector2) -> bool:
	var near: Vector2 = (main.player.feet()-main.area.origin)-Vector2(36,8)
	return _lid_label().grow(4).has_point(at) or near.distance_to(at)<25

func _lid() -> void:
	if route.stage != 1: return
	if route.tossed < 0 and extension <= 0: return
	var h := route.hazards[1]
	var age: float = h.time-route.tossed if route.tossed >= 0 else -1.0
	if route.after_noise(h) and h.time >= route.reach_lid+0.60:
		# 铜鼻把小盖子吸走。蹲着时先贴上，起步抬头时跟着鼻管走。
		var raised: bool = h.time >= route.turn_end(h)
		var dog_x := route.dog_at(h)
		var gait := posmod(floori(h.time*(18 if raised else 9)),12)
		var nose_y := (-30 if raised else -11)+roundi((1.4 if raised else 3.0)*(cos(gait*TAU/6) if raised else sin(gait*TAU/12)))
		var lid := Vector2(dog_x-49,route.floor_at(dog_x)+nose_y).round()
		var k := smoothstep(0.60,0.74,h.time-route.reach_lid)
		var last := route.palm-ROUTE.REST_X
		lid = Vector2(last,route.floor_at(last)-6).lerp(lid,k).round()
		var frame := 2 if k>0.8 else 1 if k>0.2 else 0
		overhead.draw_texture_rect_region(LID,Rect2(lid-Vector2(12,8),Vector2(24,16)),Rect2(0,16*frame,24,16))
		return
	var palm: float = route.palm if age>=0 else main.player.feet().x
	var shift := 0.0 if age>=0 else (1.0-extension)*24
	var x := route.lid_x(age) if age>=0 else palm-36+shift
	var foot := Vector2(x,route.floor_at(x)).round()
	var height := 0.0
	var start := 0.10
	for i in ROUTE.BOUNCES.size():
		var end: float = ROUTE.BOUNCES[i]
		var u := clampf((age-start)/(end-start),0.0,1.0)
		height += 4*u*(1-u)*[35,14,5][i]
		start = end
		# 在每次落点震出两道弧，盖子还会继续向前蹦。
		var t := (age-end)/0.32
		if t<0 or t>1: continue
		var px := route.lid_x(end)
		var at := Vector2(px,route.floor_at(px)-4).round()
		for side in [-1,1]:
			for ring in 2:
				var radius: float = (9.0+16*t-5*ring)*(1.0-0.20*i)
				var prev := at+Vector2(radius*side,0).round()
				for j in 8:
					var a := (j+1)*0.14
					var next := at+Vector2(radius*side*cos(a),-radius*sin(a)).round()
					PIXEL_TURN.bar(overhead,prev,next,1,Color(PAPER,(1-t)*0.94),1 if j>0 else 0)      # 接头那一格上一段画过了
					prev = next
	overhead.draw_rect(Rect2(foot-Vector2(8,1),Vector2(16,2)),Color(INK,0.52-height/105))
	if age < 0.26 and main.hero.disguised():
		var phase := int(main.clock*6)%3 if age<0 else clampi(int(age*26),0,3)
		var hand := Vector2(palm-34+shift,route.floor_at(palm-24)-14).round()
		overhead.draw_texture_rect_region(LID,Rect2(hand,Vector2(24,16)),Rect2(24,16*phase,24,16))
	var frame := int(maxf(0,age-0.1)*14)%4 if height>0 else 0
	overhead.draw_texture_rect_region(LID,Rect2(foot-Vector2(12,14+roundf(height)),Vector2(24,16)),Rect2(0,16*frame,24,16))

func _deck() -> void:
	_lid()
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
		var baseline := 56 if route.stage!=2 else 91
		caption(main.line(main.speaking),baseline,GOLD,alpha,int(age*32))
	if main._retry>0: caption(main.line("saved" if main._saved else "error"),30,GOLD,minf(1,main._retry*3))
	if main.offer_lid():
		var region := _lid_label()
		overlay.draw_rect(region,Color(INK,0.92))
		overlay.draw_string(PIXEL.font(),region.position+Vector2(6,13),main.line("flick"),HORIZONTAL_ALIGNMENT_LEFT,-1,14,PAPER)
	elif main.tip!="" and not (route.stage==1 and route.tossed>=0 and main.tip in ["wait","sniff"]):
		caption(main.line(main.tip),252,PAPER,1.0)
	if main.tip=="third":
		var wave := route.hazards[3]
		for i in 3:
			var done: bool = wave.time>ROUTE.DROP+ROUTE.GAP*i+0.72
			for lamp in route.patrol(wave):
				if lamp[6]==i and lamp[1]+lamp[3]+10>main.player.feet().x: done = false
			overlay.draw_rect(Rect2(219+i*15,229,12,5),INK)
			overlay.draw_rect(Rect2(220+i*15,230,10,3),GOLD if done else Color("856253"))
	if main.alarm>0.0:
		var p: Vector2 = (main.player.position-main.area.origin-Vector2(15,71)).round()
		overlay.draw_rect(Rect2(p,Vector2(30,4)),INK)
		overlay.draw_rect(Rect2(p+Vector2.ONE,Vector2(roundf(main.alarm*28),2)),Color("ff6842"))
