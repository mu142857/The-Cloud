extends Node2D
## 480×270 像素。地形、地下支路和搜查光束都用 route.gd 的世界坐标。
const FONT := preload("res://fonts/PixelFont_ui.ttf")
const SKY := preload("res://art/sand_look/out/sky.png")
const FAR := preload("res://art/sand_look/out/far.png")
const RIDGE := preload("res://art/sand_look/out/ridge_a.png")
const LOW := preload("res://art/sand_look/out/ridge_b.png")
const LAND := preload("res://art/sand_look/out/ground.png")
const SHIP := preload("res://art/jing/新/镇/飞船.png")
const CRASH := preload("res://art/newlook/tether/残骸_后.png")
const COLUMN := preload("res://art/jing/新/路/石柱.png")
const ARCH := preload("res://art/jing/新/路/断拱.png")
const WRECK := preload("res://art/jing/新/路/旧船.png")
const TOWER := preload("res://art/jing/新/壁纸/风塔.png")
const TOWN := preload("res://art/jing/新/镇/后一.png")
const DISC := preload("res://art/newlook/drone/机身.png")
const EYE := preload("res://art/newlook/drone/眼.png")
const INK := Color("301f2c")
const IRON := Color("594052")
const RUST := Color("995338")
const BRASS := Color("dc8750")
const SUN := Color("ffda89")
const JADE := Color("87f5ce")
const PARCH := Color("fff0c6")
const RED := Color("ff4429")
var main: Node2D
const ROUTE := preload("res://scripts/wilds/route.gd")
var route: ROUTE
var fg := Node2D.new()
var cam := Vector2.ZERO
var time := 0.0
var stage := 0
var edge := PackedInt32Array()
var lamps: Array = []

func setup(game: Node2D) -> void:
	main = game
	route = game.route
	fg.z_index = 7
	add_child(fg)
	fg.draw.connect(_front)
	var im := LAND.get_image()
	if im.is_compressed(): im.decompress()
	# 按整条地面图的上沿取样，画出来的沙土正好在脚下。
	for x in im.get_width():
		var y := 210
		while y < 269 and im.get_pixel(x,y).a < 0.45: y += 1
		edge.append(y)

func refresh() -> void:
	cam = main.origin
	stage = route.stage
	time = main.clock
	lamps.clear()
	for q in route.hazards:
		if q.stage == stage and not q.clear and q.time >= 0:
			for lamp in route.patrol(q):
				if absf(lamp[1] - cam.x - 240) < 415: lamps.append([lamp,q.lock])
	queue_redraw()
	fg.queue_redraw()

func box(x: float,y: float,w: float,h: float,c: Color) -> void:
	draw_rect(Rect2(roundf(x),roundf(y),roundf(w),roundf(h)),c)

func line(x: float,y: float,u: float,v: float,c: Color,width := 1.0) -> void:
	draw_line(Vector2(x,y).round(),Vector2(u,v).round(),c,width)

func image_at(tex: Texture2D, x: float, base: float, size := 1.0, color := Color.WHITE) -> void:
	var dim := (tex.get_size()*size).round()
	draw_texture_rect(tex,Rect2(Vector2(x - dim.x / 2,base - dim.y).round(),dim),false,color)

func layer(tex: Texture2D, speed: float, dy: float, tint: Color) -> void:
	# 原图两头轮廓高度不同，隔一张翻过来接，不在屏幕中途露出一条竖边。
	var offset := roundi(cam.x * speed)
	var tile := floori(float(offset)/tex.get_width())
	var x := -posmod(offset, tex.get_width())
	while x < 480:
		var flip := posmod(tile,2) == 1
		draw_set_transform(cam + Vector2(x + (tex.get_width() if flip else 0),roundf(dy)),0,Vector2(-1 if flip else 1,1))
		draw_texture(tex,Vector2.ZERO,tint)
		x += tex.get_width()
		tile += 1
	draw_set_transform(cam)

func _draw() -> void:
	if main == null: return
	var x := cam.x
	var dusk := smoothstep(0, route.end_x, x)
	var shade := Color.WHITE.lerp(Color("ec9584"),dusk)
	var tint := shade.lerp(Color("976c86"),main.danger * 0.62)
	draw_set_transform(cam)
	draw_texture(SKY, Vector2(-roundi(17*dusk),0),tint)
	layer(FAR,0.07, -cam.y*0.1,tint)
	# 远处的镇子随路程慢慢靠近。
	var town_size := 0.059 + pow(dusk,5.0)*0.26
	image_at(TOWN,396+sin(x/950)*48,186-cam.y*0.15,town_size,Color(0.87,0.58,0.52,0.84))
	for j in 7:
		var tx := 396+sin(x/950)*48+sin(j*12)*450*town_size
		box(tx,180-cam.y*0.15-(80+j%3*32)*town_size,2,1,SUN)
	layer(RIDGE,0.18,8-cam.y*0.25,tint)
	# 近中景分别是飞船残片、石林、采石吊臂与桥拱。
	var shift := x*0.46
	for i in range(floori(shift/310)-1,floori(shift/310)+3):
		var px := i*310-shift + sin(13.0*i)*52
		var y := 245 - cam.y*0.48
		var k := 0.78+0.22*sin(i*4.31)
		var theme := clampi(floori((i*310.0/0.46-190)/3060),0,11)
		if theme < 2:
			if i != 0: image_at(WRECK if i%3==0 else TOWER,px,y,k,tint)
		elif theme < 5:
			image_at(COLUMN if i%3!=0 else ARCH,px,y,k*(0.52 if i%2==0 else 0.81),tint)
			if i%2 == 1: image_at(COLUMN,px+82,y,0.41,tint)
		elif theme < 10:
			image_at(ARCH if i%3==1 else COLUMN,px,y,k*0.54,tint)
			_crane(px+45,y,113 + posmod(i*37,72))
		else:
			image_at(ARCH,px,y,k,tint)
			if i%2: image_at(TOWER,px+136,y,1.05,tint)
	layer(LOW,0.68,10-cam.y*0.62,tint)
	box(0,0,480,270,Color(0.25,0.11,0.22,main.danger * 0.36))
	draw_set_transform(Vector2.ZERO)
	_land()
	_details()
	for q in route.hazards:
		if absf(q.x-x-240)>750: continue
		var y: float = route.floor_at(q.x)
		match q.kind:
			"j": _tripwire(q.x,y)
			"g": _gate(q.x,y,q.progress)
			"c":
				if q.time >= 0 and q.time < 8.5 and not q.clear: _carrier(q.x+146-q.time*28,q.time)
			"b","e":
				if q.time < 0 or q.clear: _tower(q.x,y,false,false,INK)
	for item in lamps:
		_guard(item[0],item[1])

func _crane(x: float,y: float,h: float) -> void:
	var c := Color("73413b")
	for j in [-1,1]:
		line(x+20*j,y,x+5*j,y-h,c,5)
		line(x+13*j,y-h*0.34,x-8*j,y-h*0.7,c,3)
	line(x-39,y-h+40,x+96,y-h-22,c,6)
	line(x-39,y-h+40,x+2,y-h-37,c,2)
	line(x+2,y-h-37,x+96,y-h-22,c,2)
	box(x-2,y-h-37,4,45,c)
	var sway := sin(time*1.2+x)*4
	line(x+96,y-h-22,x+96+sway,y-h+28,c)
	box(x+81+sway,y-h+27,30,18,c)
	for j in 3: box(x+84+sway+8*j,y-h+28,3,14,BRASS.darkened(0.35))

func _land() -> void:
	var first := floori(cam.x/4)*4
	for x in range(first,first+488,4):
		var top := roundi(route.floor_at(x+2))
		var base := top
		var span := false
		for mouth in route.tunnels:
			if absf(x-mouth) <= 296:
				base += roundi(route.TUNNEL*smoothstep(295.0,108.0,absf(x-mouth)))
				span = true
				break
		var bridge: bool = x > route.START + route.SPAN*10 and x < route.end_x - 360
		if bridge and not span:
			_plank(x,top)
			continue
		if span:
			if base-top > 30: box(x,top,4,base-top,Color("503040"))
			_plank(x,top)
		var u := posmod(x,1440)
		var h := 270-edge[u]
		box(x,base+h-1,4,106,Color("47232d"))
		var progress := clampf((x - route.START) / float(route.SPAN), 0.0, 11.0)
		draw_texture_rect_region(LAND,Rect2(x,base,4,h),Rect2(u,edge[u],4,h),Color.WHITE.lerp(Color("c87560"),progress/17.0))
		if span and posmod(x,64)==0 and base-top>66:
			box(x,top+22,3,6,SUN)
			draw_circle(Vector2(x+1,top+25),12,Color(1,0.64,0.27,0.09))

func _plank(x: int,y: int) -> void:
	box(x,y,4,9,RUST if x%16 else INK)
	box(x,y,4,2,BRASS)
	box(x,y+9,4,5,INK)
	if x%96==0:
		box(x-5,y-33,10,52,INK)
		box(x-5,y-33,8,3,BRASS)
		line(x,y-29,x+48,y-21,INK,2)
		line(x+48,y-21,x+96,y-29,INK,2)
		line(x,y+12,x+52,y+69,INK,5)
		line(x+96,y+12,x+44,y+69,INK,5)
		if route.depth(x)==0: box(x-4,y+12,8,95,INK)

func _details() -> void:
	if cam.x < 260:
		image_at(SHIP,96,210)
		image_at(CRASH,42,211)
		for i in 22:
			var a := fposmod(time*0.22 + i*0.043,1.0)
			var s := 5.0+a*27
			box(67-a*63+sin(a*9+time)*6,174-154*a,s,s*0.75,Color(0.25,0.15,0.19,(1-a)*0.54))
			box(67+i%9*3,191-fposmod(time*21+i*7,41),1,2,SUN)
	for i in range(floori(cam.x/178)-1,floori(cam.x/178)+5):
		var x := i*178
		if x < 285: continue
		var y: float = route.floor_at(x)
		var section := floori((x - route.START) / float(route.SPAN))
		if i%4==0 and section < 10:
			image_at(CRASH if section < 2 else TOWER,x,y+4,0.64,Color("bd8174"))
		image_at(main.area.props[posmod(i,6)],x,y+2)
		if section < 10:
			for j in range(7):
				var u := x-43+sin(i*3+j*7.5)*24
				var v: float = route.floor_at(u)
				line(u,v,u+cos(j)*5-3+sin(time+i),v-j*1.5-2,IRON if j%2 else RUST,2)
	for pos in route.tunnels:
		if absf(cam.x+240-pos)>655: continue
		var x: float = pos - 327
		var y: float = route.floor_at(x)
		box(x-1,y-44,3,45,INK)
		box(x-10,y-46,21,18,INK)
		line(x-5,y-40,x,y-35,JADE,2)
		line(x,y-35,x+5,y-40,JADE,2)
	for n in range(1,route.STAGES.size()):
		var x: int = route.START + n*route.SPAN
		if absf(x-cam.x-240) > 330: continue
		var y: float = route.floor_at(x)
		var c := JADE if n<=stage else SUN
		box(x-4,y-68,7,70,INK)
		box(x-7,y-63,15,18,IRON)
		box(x-5,y-60,11,11,c)
		draw_circle(Vector2(x,y-55),19+sin(time*4)*2,Color(c,0.13))
		for i in 12: box(x+2+i*2,y-43+sin(i*0.46-time*4)*2,2,10-i%3,RUST if i<8 else BRASS)
		line(x+20,y-68,x+24,y-64,c,2)
		line(x+24,y-64,x+20,y-60,c,2)
	if cam.x > route.end_x-1100:
		image_at(TOWN,route.end_x+168,214,0.65,Color("fda36e"))
		image_at(COLUMN,route.end_x+130,274,1.03,Color("683e59"))
		image_at(ARCH,route.end_x+32,283,1.1,Color("754959"))

func _tripwire(x: float,y: float) -> void:
	for d in [-1,1]:
		box(x+12*d-2,y-17,5,21,INK)
		box(x+12*d-2,y-17,5,4,RED)
	box(x-12,y-11,24,2,SUN)
	box(x-3,y-15,6,7,Color(RED,0.65+sin(7*time)*0.32))

func _gate(x: float,y: float,k: float) -> void:
	box(x+3,y-153,10,154,IRON)
	box(x-24,y-155,65,9,INK)
	for i in 5: box(x-13+i*6,y-120-98*k,4,121,INK)
	for i in 4: box(x-17,y-110+i*32-98*k,38,5,RUST)
	box(x-58,y-34,6,36,INK)
	draw_arc(Vector2(x-55,y-30),13,0,TAU,18,BRASS,3)
	line(x-55,y-30,x-55+12*cos(k*TAU*3),y-30+12*sin(k*TAU*3),SUN,3)
	if k < 1:
		box(x-74,y-54,38,4,INK)
		box(x-73,y-53,36*k,2,JADE)

func _carrier(x: float,t: float) -> void:
	var y := cam.y + 32.0 - maxf(0,t-5.0)*26
	var shape := PackedVector2Array()
	for a in [Vector2(-172,-35), Vector2(-146,-11), Vector2(-102,1), Vector2(-64,13), Vector2(71,13), Vector2(120,0), Vector2(160,-22), Vector2(174,-45)]:
		shape.append((Vector2(x,y)+a).round())
	draw_colored_polygon(shape,INK)
	box(x-118,y-27,229,21,IRON)
	for j in 12:
		box(x-113+j*19,y-26,2,20,RUST)
		box(x-110+j*19,y-13,11,3,RED if j%3==0 else BRASS)
	box(x-66,y+1,133,9,Color("170f23"))
	for i in 3:
		var open := absf(t-i*1.88)<0.52
		box(x-60+i*43,y+6,35,3,SUN if open else RUST)
	for j in [-1,1]:
		box(x+j*129-12,y-12,24,7,BRASS)
		for i in 7: box(x+j*129-10+3*i,y-4,2,6+int(sin(i*5+time*28)*3),SUN)

func _tower(x: float,y: float,opened: bool,warn: bool,c: Color) -> void:
	var h := y-113
	for d in [-1,1]:
		line(x+17*d,y,x+5*d,h,INK,5)
		line(x+13*d,y-24,x-9*d,y-68,IRON,3)
		box(x+d*18-9,y-6,18,7,INK)
	for i in 4: box(x-10,y-28-i*17,21,3,RUST)
	box(x-24,h-9,48,19,INK)
	box(x-19,h-14,38,28,IRON)
	box(x-12,h-17,24,34,RUST)
	draw_circle(Vector2(x,h),13,INK)
	if opened:
		draw_circle(Vector2(x,h),10,c)
		draw_circle(Vector2(x+4*sin(time*3),h+3),5,INK)
		box(x-6,h-6,3,3,PARCH)
	else: box(x-12,h-1,24,3,SUN if warn else JADE)
	for i in 3: box(x-8+7*i,h-24,4,4,RED if warn and sin(time*24)>0.0 else BRASS)

func _hound(x: float,y: float,d: float,c: Color) -> void:
	draw_set_transform(Vector2(x,y).round(),0,Vector2(d,1))
	var t := time*17
	for i in 4:
		var h := -19+i%2*30
		var bend := sin(t+i*1.57)
		var knee := h+8*bend
		var foot := h+14*cos(t+i*1.57)
		var lift := minf(0,bend*8)
		line(h,-21,knee,-11+lift,INK,5)
		line(knee,-11+lift,foot,lift,IRON,3)
		box(foot-3,lift-3,9,3,INK)
		box(knee-1,lift-13,3,3,BRASS)
	var body := -27+roundf(1.6*sin(t*2))
	line(-18,body,-34,body-9,INK,3)
	line(-34,body-9,-44,body-10+sin(t/3)*5,IRON,3)
	box(-25,body-4,45,14,INK)
	for i in 5:
		box(-23+i*8,body-9+i%2,7,13,RUST)
		box(-22+i*8,body-8+i%2,5,2,BRASS)
	box(11,body-10,18,20,INK)
	line(13,body-4,7,body-22,INK,5)
	box(21,body,16,8,IRON)
	box(20,body-5,11,4,c)
	box(33,body,5,5,c)
	for i in 3: box(23+i*4,body+8,2,3,SUN)
	draw_set_transform(Vector2.ZERO)

func _guard(lamp: Array,lock: float) -> void:
	var x := roundf(lamp[1])
	var y: float = roundf(route.floor_at(x))
	var c := SUN.lerp(RED,lock)
	if lamp[0]=="dog":
		_hound(x,y,lamp[2],c)
	elif lamp[0]=="eye":
		_tower(x,y,lamp[4],lamp[5],c)
	else:
		var s := 0.62 if lamp[0]=="small" else 1.0
		var dim := Vector2(124,86)*s
		var target := Rect2(Vector2(x,y-lamp[2]).round()-Vector2(62,56)*s,dim)
		var eye_i := clampi(roundi(7+(main.player.position.x-x)/30.0),0,14)
		var row := clampi(roundi(lock*5),0,5)
		draw_texture_rect_region(EYE,target,Rect2(124*eye_i,86*row,124,86))
		draw_texture_rect_region(DISC,target,Rect2(124*posmod(int(time*9),4),258,124,86))
		if lamp[4]:
			draw_circle(Vector2(x,y-lamp[2]),15*s,Color(c,0.22))
			box(x-3,y-lamp[2]-2,6,4,c)

func _beam(lamp: Array,lock: float) -> void:
	if not lamp[4]: return
	var x := roundf(lamp[1])
	var y: float = roundf(route.floor_at(x))
	var c := SUN.lerp(RED,lock)
	var left: float = x - lamp[3]
	var right: float = x + lamp[3]
	var top: float = y - lamp[2]
	var points: PackedVector2Array
	if lamp[0] == "dog":
		var d: float = lamp[2]
		left = minf(x,x+lamp[3]*d)
		right = maxf(x,x+lamp[3]*d)
		points = PackedVector2Array([Vector2(x+24*d,y-32),Vector2(x+lamp[3]*d,y-43),Vector2(x+lamp[3]*d,y),Vector2(x+21*d,y-20)])
	else:
		if lamp[0]=="eye": top=y-113
		points = PackedVector2Array([Vector2(x-8,top+6),Vector2(x+8,top+6),Vector2(right,route.floor_at(right)),Vector2(left,route.floor_at(left))])
	fg.draw_colored_polygon(points,Color(c,0.26 + lock*0.29))
	fg.draw_line(points[0],points[3],Color(c,0.72),1)
	fg.draw_line(points[1],points[2],Color(c,0.72),1)
	for j in range(int(left),int(right),3):
		fg.draw_rect(Rect2(j,route.floor_at(j)-1,3,2),Color(c,0.85))
	for i in 16:
		var pos := points[0].lerp(points[3],fposmod(0.16*time+i*0.234,1.0))
		pos = pos.lerp(points[1].lerp(points[2],fposmod(0.16*time+i*0.234,1.0)),fposmod(i*0.618,1.0))
		fg.draw_rect(Rect2(pos.round(),Vector2(1,2)),Color(c,0.75))
	if lock > 0:
		var p: Vector2 = main.player.position - Vector2(0,76)
		fg.draw_rect(Rect2(p.x-16,p.y,32,4),INK)
		fg.draw_rect(Rect2(p.x-15,p.y+1,30*lock,2),RED)

func _caption(s: String,y: int,sz := 12,c := PARCH) -> void:
	var p := Vector2(0,y)
	fg.draw_string_outline(FONT,p,s,HORIZONTAL_ALIGNMENT_CENTER,480,sz,4,INK)
	fg.draw_string(FONT,p,s,HORIZONTAL_ALIGNMENT_CENTER,480,sz,c)

func _front() -> void:
	for item in lamps: _beam(item[0],item[1])
	for a in main.dust:
		var k: float = time-a.z
		for j in 3:
			fg.draw_rect(Rect2(a.x-j*4-k*6,a.y-minf(1,k)*j*7,3,2),Color(SUN,0.42*(1-k*0.5)))
	# 视野边的风沙、近景石块
	fg.draw_set_transform(cam)
	for i in 39:
		var u := fposmod(i*273.53-cam.x*1.26-time*(12+i%9*5),510.0)-10
		var v := 62+fposmod(i*58.3+sin(time+i)*5-cam.y,177.0)
		fg.draw_rect(Rect2(roundf(u),roundf(v),1+i%4,1),Color(SUN,0.36))
	if route.depth(main.player.position.x) < 35:
		for i in 18:
			var u := fposmod(i*131.0-cam.x*1.2,1021.0)-90
			var h := 4+posmod(i*19,28)
			fg.draw_colored_polygon(PackedVector2Array([Vector2(u,271),Vector2(u+18,270-h),Vector2(u+46,268-h),Vector2(u+74,271)]),Color("281d2b"))
	var idx: int = main.lang
	if main.title_time > 0 and not main.finished:
		_caption(route.STAGES[stage][idx],32,16)
		var sub := "%02d  /  %02d" % [stage+1,route.STAGES.size()]
		if stage>0: sub += "   " + main.WORDS["replay" if main.replay else "saved" if main.saved else "failed"][idx]
		_caption(sub,49,12,JADE if main.saved else RED)
	if main.death > 0:
		var k: float = 1.0-main.death/1.15
		fg.draw_rect(Rect2(0,0,480,270),Color(RED,maxf(0,0.55-k*3)))
		fg.draw_rect(Rect2(0,0,480,270),Color(INK,smoothstep(0.0,0.68,k)))
		if k > 0.25: _caption(main.WORDS["death"][idx],138,16)
	elif not main.finished:
		if main.hint != "": _caption(main.WORDS[main.hint][idx],248)
		if stage == 0 and main.player.position.x<590: _caption(main.WORDS["keys"][idx],264,12,SUN)
	if main.flash > 0:
		fg.draw_rect(Rect2(0,0,480,270),Color(INK,main.flash))
	fg.draw_set_transform(Vector2.ZERO)
