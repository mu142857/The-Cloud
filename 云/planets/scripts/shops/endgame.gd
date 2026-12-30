extends RefCounted
## 豆子的残局。每一步都得吃掉一颗，吃到只剩一颗。没有计时，也没有输，走岔了就悔棋。
## 作者 2026-12-29：「这东西不就是来刷钱的吗……不如打开是象棋残局，关卡就几个，越往后面越难，奖励也越多，但是可以领完」
## 题目在 data/endgame.json。走法和 tools/endgame_make.py 是同一套，改一边要改另一边，改完跑它验题。
## 画在柜台面板上（town.gd 的 _draw 里调 draw），文字、边框都用它的。
const N := 5
const EMPTY := "·"
const KINDS := "兵车炮马象帅"           # pieces.png 里的顺序，后面两格是影子、圈
const SHADOW := 6
const RING := 7
const CELL := 30
const SPACE := 34
const EDGE := 18
const FRAME := Rect2(50,8,380,240)
const AT := Vector2(61,38)
const SIDE := 250                       # 右边一栏的左沿
const STEP: Array[Vector2i] = [Vector2i(0,-1),Vector2i(-1,0),Vector2i(1,0),Vector2i(0,1)]
const CHIPS := {"兵":Color("b8795a"),"车":Color("a85a4a"),"炮":Color("bd9258"),"马":Color("a86d50"),"象":Color("b3986c"),"帅":Color("6fa9b3")}
const TOOLS := ["undo","reset","hint","leave"]
const KEYS := {"undo":"X","reset":"R","hint":"H","leave":"Esc"}
# 依次为中、英、法
const TEXT := {
	"title":["豆子 · 残局","Bean · Last Piece","Haricot · La dernière"],
	"level":["第 %d 局","Board %d","Partie %d"],
	"prize":["%d 元","%d","%d"],
	"claimed":["已领","Paid","Payé"],
	"left":["还剩 %d 颗","%d pieces left","Reste %d pièces"],
	"undo":["悔一步","Undo","Annuler"],
	"reset":["重摆","Reset","Recommencer"],
	"hint":["看一步 (%d)","Hint (%d)","Indice (%d)"],
	"leave":["离开","Leave","Partir"],
	"rule":["每一步都得吃掉一颗。吃到只剩一颗就赢。","Every move must take a piece. Leave just one.","Chaque coup prend une pièce. N'en laisse qu'une."],
	"idle":["这颗眼下吃不着谁。","It can't take anything yet.","Elle ne peut rien prendre."],
	"stuck":["谁也吃不着谁了。退几步看看。","No moves left. Take a few back.","Plus aucun coup. Reviens en arrière."],
	"no_hint":["吃碗面，或者找焦叔买本棋谱，才看得出来。","Eat some noodles or buy the tinker's old book.","Mange des nouilles ou achète le vieux livre."],
	"rewound":["前面就走岔了。退到这儿，再这么走。","It went wrong earlier. Go from here.","L'erreur était avant. Repars d'ici."],
	"hinted":["先走这颗。","Move this one.","Joue celle-ci."],
	"won":["解开了！这局归你。  +%d 元","Solved! You earned %d.","Résolu ! Tu gagnes %d."],
	"again":["又解开了。这局的钱领过啦。","Solved again. Already paid.","Encore résolu. Déjà payé."],
	"open":["%d 颗棋子，解开赢 %d 元。","%d pieces. Solve it for %d.","%d pièces. Gain : %d."],
	"done":["这局的钱领过了。想再下一遍也行。","Already paid. Play again for fun.","Déjà payé. Rejoue pour le plaisir."],
	"locked":["先把前一局解开。","Solve the one before it first.","Résous d'abord la précédente."],
	"help":["←→ 选局    空格 开始    X 返回","←→ Pick    Space Play    X Back","←→ Choisir    Espace Jouer    X Retour"],
	"empty":["没了没了！我爹的棋谱就抄到这儿。","That's all! My dad's book stops here.","C'est fini ! Le livre de papa s'arrête là."],
	"兵":["兵：往前、往左、往右走一格。","Soldier: one step up, left or right.","Soldat : un pas en haut, à gauche ou à droite."],
	"车":["車：横着竖着走多远都行，中间不能有子。","Cart: any distance in a straight line, path clear.","Char : tout droit, chemin libre."],
	"炮":["炮：直着打，中间正好隔一颗。","Cannon: straight line, jumping exactly one piece.","Canon : tout droit, par-dessus une seule pièce."],
	"马":["马：直一格再斜一格。直着那格有子就迈不开。","Horse: one straight, then one diagonal. The first must be empty.","Cheval : un pas droit, puis un en diagonale. Le premier doit être vide."],
	"象":["象：斜着走两格，中间不能有子。","Elephant: two steps diagonally, path clear.","Éléphant : deux pas en diagonale, chemin libre."],
	"帅":["帅：往四边走一格。谁也不能吃它。","General: one step any side. It can't be taken.","Général : un pas, quatre côtés. Imprenable."]
}
static var _levels: Array = []

var panel: Node2D
var level := 0
var board := ""
var past: Array[String] = []
var trail: Array = []                   # 和 past 对着：那一步从哪到哪，悔棋时照原路滑回去
var cursor := 0
var picked := -1
var aims: Array[int] = []
var clue: Array[int] = []
var note := ""
var won := false
var slide := {}                         # a → b，who 在走，ate 是正要被吃的那颗
var chips: Array = []
var clock := 0.0
var _dead := {}                         # 查过没有解的局面
var _pieces: Texture2D
var _slab: Texture2D

static func levels() -> Array:
	if _levels.is_empty():
		_levels = JSON.parse_string(FileAccess.get_file_as_string("res://planets/data/endgame.json")).levels
	return _levels

static func pay(k: int) -> int:
	return int(levels()[k].pay)

static func count(b: String) -> int:
	return N*N-b.count(EMPTY)

static func layout(k: int) -> String:
	return "".join(PackedStringArray(levels()[k].board))

# ---------------------------------------------------------------- 走法
static func _at(b: String, p: Vector2i) -> String:
	return b[p.y*N+p.x] if p.x>=0 and p.x<N and p.y>=0 and p.y<N else ""

static func targets(b: String, i: int) -> Array[int]:
	var who := b[i]
	var me := Vector2i(i%N,floori(float(i)/N))
	var reach: Array[Vector2i] = []
	match who:
		"车","炮":
			for d in STEP:
				var p := me+d
				var seen := 0
				while _at(b,p)!="":
					if _at(b,p)!=EMPTY:
						seen += 1
						if seen==(1 if who=="车" else 2):
							reach.append(p)
							break
					p += d
		"兵","帅":
			for d in STEP:
				if who=="帅" or d.y<=0: reach.append(me+d)
		"马":
			for d in STEP:
				if _at(b,me+d)!=EMPTY: continue
				for side: int in [-1,1]: reach.append(me+d*2+Vector2i(d.y,d.x)*side)
		"象":
			for d: Vector2i in [Vector2i(-1,-1),Vector2i(1,-1),Vector2i(-1,1),Vector2i(1,1)]:
				if _at(b,me+d)==EMPTY: reach.append(me+d*2)
	var out: Array[int] = []
	for p in reach:
		if not _at(b,p) in ["",EMPTY,"帅"]: out.append(p.y*N+p.x)
	return out

static func after(b: String, from: int, to: int) -> String:
	var next := b
	next[to] = b[from]
	next[from] = EMPTY
	return next

static func stuck(b: String) -> bool:
	for i in N*N:
		if b[i]!=EMPTY and not targets(b,i).is_empty(): return false
	return true

## 这个局面往下走的第一步，走不通就是空的。最多十颗子，记住死路以后一下就查完。
func answer(b: String) -> Array[int]:
	if _dead.has(b): return []
	for i in N*N:
		if b[i]==EMPTY: continue
		for to in targets(b,i):
			var next := after(b,i,to)
			if count(next)==1 or not answer(next).is_empty(): return [i,to]
	_dead[b] = true
	return []

# ---------------------------------------------------------------- 操作
func start(host: Node2D, k: int) -> void:
	panel = host
	level = k
	_pieces = load("res://planets/art/endgame/pieces.png")
	_slab = load("res://planets/art/endgame/board.png")
	reset()

func t(key: String) -> String:
	return TEXT[key][panel.main.lang]

func reset() -> void:
	board = layout(level)
	past.clear()
	trail.clear()
	slide = {}
	won = false
	note = ""
	_drop()
	clue.clear()
	for i in N*N:
		if board[i]!=EMPTY:
			cursor = i
			break

func _drop() -> void:
	picked = -1
	aims.clear()

func _click(pitch := 1.35) -> void:
	panel.main.people.law.sfx("ui_click",pitch,-8.0)

func undo() -> void:
	if won or past.is_empty(): return
	board = past.pop_back()
	var step: Array = trail.pop_back()
	slide = {"a":step[1],"b":step[0],"who":board[step[0]],"ate":"","t":0.0}
	cursor = step[0]
	note = ""
	_drop()
	clue.clear()
	_click(1.1)

func act() -> void:
	if won:
		panel.leave_board()
		return
	if picked>=0 and cursor in aims:
		_take(picked,cursor)
		return
	if picked==cursor or board[cursor]==EMPTY:
		_drop()
		note = ""
		return
	picked = cursor
	aims = targets(board,cursor)
	note = t("idle") if aims.is_empty() else ""
	_click(1.6)

func _take(from: int, to: int) -> void:
	past.append(board)
	trail.append([from,to])
	slide = {"a":from,"b":to,"who":board[from],"ate":board[to],"t":0.0}
	board = after(board,from,to)
	_drop()
	clue.clear()
	note = ""
	if count(board)==1:
		won = true
		var paid: Dictionary = panel.ledger.solve(level,pay(level))
		note = t("won") % pay(level) if paid.ok else t("again")
		if paid.ok:
			panel.main.save_soon()
	elif stuck(board): note = t("stuck")

func hints() -> int:
	var b: Dictionary = panel.ledger.book()
	return int(b.get("manual",false) and not b.get("peek_%d" % level,false))+int(b.get("fed",false))

func hint() -> void:
	if won or not clue.is_empty(): return
	if hints()<1:
		note = t("no_hint")
		return
	var b: Dictionary = panel.ledger.book()
	if b.get("manual",false) and not b.get("peek_%d" % level,false): b["peek_%d" % level] = true
	else: b.fed = false
	panel.main.eco.changed.emit()
	panel.main.save_soon()
	note = t("hinted")
	_drop()
	while answer(board).is_empty() and not past.is_empty():
		undo()
		note = t("rewound")
	clue = answer(board)
	if not clue.is_empty(): cursor = clue[0]
	_click(1.6)

func key(k: Key) -> void:
	match k:
		KEY_ESCAPE, KEY_F: panel.leave_board()
		KEY_R:
			reset()
			_click(1.1)
		KEY_H: hint()
		KEY_X, KEY_BACKSPACE:
			if won: panel.leave_board()
			elif picked>=0:
				_drop()
				note = ""
			elif past.is_empty(): panel.leave_board()
			else: undo()
		KEY_E, KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_Z: act()
		KEY_LEFT, KEY_A: _move(-1,0)
		KEY_RIGHT, KEY_D: _move(1,0)
		KEY_UP, KEY_W: _move(0,-1)
		KEY_DOWN, KEY_S: _move(0,1)

func _move(dx: int, dy: int) -> void:
	_hover(clampi(floori(float(cursor)/N)+dy,0,N-1)*N+clampi(cursor%N+dx,0,N-1))

func _hover(i: int) -> void:
	if i==cursor: return
	cursor = i
	if note==t("idle"): note = ""
	_click()

func tool_rect(i: int) -> Rect2:
	return Rect2(SIDE,136+i*20,168,18)

func point(at: Vector2, click: bool) -> void:
	for i in TOOLS.size():
		if click and tool_rect(i).has_point(at):
			match TOOLS[i]:
				"undo":
					_drop()
					undo()
				"reset": key(KEY_R)
				"hint": hint()
				"leave": panel.leave_board()
			return
	var p := (at-AT-Vector2(EDGE,EDGE))/SPACE
	var spot := Vector2i(p.round())
	if spot.x<0 or spot.x>=N or spot.y<0 or spot.y>=N: return
	_hover(spot.y*N+spot.x)
	if click: act()

func tick(dt: float) -> void:
	clock += dt
	if not slide.is_empty():
		slide.t += dt/0.24
		if slide.t>=1.0:
			if slide.ate!="":
				_burst(slide.b,slide.ate)
				panel.main.people.law.sfx("pickup" if won else "cup_set",1.0 if won else 1.15,-3.0)
			slide = {}
	for c: Dictionary in chips:
		c.v.y += 420.0*dt
		c.p += c.v*dt
		c.life -= dt
	chips = chips.filter(func(c): return c.life>0.0)

## 被吃的那颗磕碎，几粒陶渣往两边蹦
func _burst(i: int, who: String) -> void:
	for k in 7:
		var away := Vector2(lerpf(-62.0,62.0,k/6.0)+randf_range(-8,8),randf_range(-115,-60))
		chips.append({"p":spot_at(i)+Vector2(signf(away.x)*8,-2),"v":away,"life":randf_range(0.28,0.44),"c":CHIPS[who].darkened(0.18*(k%3)),"s":1+k%2})

# ---------------------------------------------------------------- 画
func spot_at(i: int) -> Vector2:
	return AT+Vector2(EDGE+i%N*SPACE,EDGE+floori(float(i)/N)*SPACE)

func _stamp(cell: int, at: Vector2, tint := Color.WHITE) -> void:
	if _pieces: panel.draw_texture_rect_region(_pieces,Rect2((at-Vector2(15,14)).round(),Vector2(CELL,CELL)),Rect2(cell*CELL,0,CELL,CELL),tint)

func _piece(who: String, at: Vector2, lift := 0.0, tint := Color.WHITE) -> void:
	_stamp(SHADOW,at+Vector2(lift*0.4,lift*0.3),tint)
	_stamp(KINDS.find(who),at-Vector2(0,lift),tint)

func draw() -> void:
	var p := panel
	p._frame(FRAME)
	p.label(t("title"),63,28,p.trim,190)
	var cash: String = "%d 元" % p.ledger.money()
	var width := mini(94,ceili(p.font.get_string_size(cash,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x))
	p.icon("coin",408-width,22,12)
	p.label(cash,324,28,p.GOLD,94,HORIZONTAL_ALIGNMENT_RIGHT)
	if _slab: p.draw_texture(_slab,AT)
	for i in N*N:
		var who := board[i]
		if not slide.is_empty() and i==slide.b: who = slide.ate if slide.ate!="" else EMPTY
		if who==EMPTY: continue
		_piece(who,spot_at(i),3.0 if i==picked else 0.0)
	for i in aims: _stamp(RING,spot_at(i),Color(1,1,1,0.8+0.2*sin(clock*5.0)))
	if not clue.is_empty() and slide.is_empty():
		# 半透明的那颗慢慢滑过去给她看，到头停一下再来
		var k := smoothstep(0.0,1.0,minf(fposmod(clock,1.7)/1.1,1.0))
		_stamp(RING,spot_at(clue[1]))
		_piece(board[clue[0]],spot_at(clue[0]).lerp(spot_at(clue[1]),k),5.0*sin(k*PI)+2.0,Color(1,1,1,0.62))
	if not slide.is_empty():
		var k := smoothstep(0.0,1.0,slide.t)
		_piece(slide.who,spot_at(slide.a).lerp(spot_at(slide.b),k),7.0*sin(k*PI)+1.0)
	elif not won:
		var c := spot_at(cursor)+Vector2(0,1)
		for sx: int in [-1,1]:
			for sy: int in [-1,1]:
				var q := c+Vector2(sx,sy)*15
				p.draw_rect(Rect2(q.x-(4 if sx>0 else 0),q.y,5,1),p.LIGHT)
				p.draw_rect(Rect2(q.x,q.y-(4 if sy>0 else 0),1,5),p.LIGHT)
	for c: Dictionary in chips:
		p.draw_rect(Rect2(c.p.round(),Vector2(c.s,c.s)),c.c)
	_side()
	p.label(note if note!="" else t("rule"),62,238,p.GOLD if won else p.LIGHT,356,HORIZONTAL_ALIGNMENT_CENTER)

func _side() -> void:
	var p := panel
	var owned: bool = level<p.ledger.cleared()
	p.label(t("level") % (level+1),SIDE,53,p.LIGHT,90)
	p.label(t("claimed") if owned else t("prize") % pay(level),SIDE+78,53,p.muted if owned else p.GOLD,90,HORIZONTAL_ALIGNMENT_RIGHT)
	p.label(t("left") % count(board),SIDE,71,p.muted,168)
	p.draw_rect(Rect2(SIDE,78,168,1),p.seam)
	var who := board[picked if picked>=0 else cursor]
	if who!=EMPTY: p.draw_multiline_string(p.font,Vector2(SIDE,94),t(who),HORIZONTAL_ALIGNMENT_LEFT,168,14,3,p.LIGHT)
	for i in TOOLS.size():
		var r := tool_rect(i)
		var id: String = TOOLS[i]
		var on := id=="leave" or (id=="hint" and not won and hints()>0) or (id in ["undo","reset"] and not past.is_empty() and (id=="reset" or not won))
		p._cut(r,p.highlight if on else p.lining)
		p.label(KEYS[id],int(r.position.x)+7,int(r.position.y)+14,p.trim if on else p.seam,26)
		p.label(t(id) % hints() if id=="hint" else t(id),int(r.position.x)+36,int(r.position.y)+14,p.LIGHT if on else p.muted,128)
