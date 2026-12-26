extends Control
## 剧情的界面：说话人头顶的对话框、屏幕中下方的旁白小字、拿到东西的小提示、点选（递工具 / 听管道）、章节结束卡。
## story_runner.gd 建它（放在关卡 UI 层里），level_forest.gd 的 _input 在剧情播放时把按键 / 点击转给 handle_input。
##
## 对话框：名字 + 打字效果；按确认（空格 / 回车 / Z / E / 鼠标左键）：第一下补全打字，第二下下一句。
##   框跟着说话人头顶（anchor 每帧给屏幕坐标），框下面一个小尖角指着说话人；出屏幕就贴边。
##   文字宽过 MAX_W 就自动换行（中文一个字 14 像素 = 一格，MAX_W 是 14 的倍数，不会半个字出框）。
##   打完以后右下角一个很小的三角慢慢闪：可以按了。
## 自动（--story_auto）：auto_delay 秒以后自己补全并下一句。instant = true（跳节拍）时什么都不显示、立刻返回。
## 补写台词（剧本 "added": true）：正文用柔和的蓝色 ADDED_C（say 的 added 参数，story_runner 按 mark_added 决定）。
## murmur：晨小声自言自语（不锁人、不用按键，几秒后自己消失；真的对话一来就让位）。
## 说话音效（11-08 作者「开始加说话音效，22小鹿，23蛇女，25老鼠首领」；「老鼠首领」作者确认 = 森林里自称首领的兔子 rabbit）：
##   say / murmur 的 voice 参数 = 说话人 id；VOICES 里有它就在打字时每 VOICE_EVERY 个字「哔」一声（标点、空格不出声，
##   音高随机抖一点，同一时间只响一声）。补全打字 / 关框立刻停。素材：dmochas dialogue bleeps pack 的 bleep022/023/025
##   （用的 ogg 版：wav 版是 32 位浮点，拷进 audio/sfx/voice/ 改了名）。没列进 VOICES 的人（晨等）照旧不出声。
## 点选：选中的物件亮一档、上下浮 1 像素、头顶显示名字；←/→ 换的时候一声轻响（sfx）；确认后它闪一下 + 一声确认音，
##   停一小会儿再往下播。鼠标点到哪个选哪个，点在别处 = 确认现在选中的那个（键盘 E / 空格 / 回车 / Z 一样）。
## 屏幕边上的小箭头（edge_arrow）：主线下一个地方在屏幕外时指过去（level_forest.gd 每帧给）。
## 菜单（第三 / 四版）：
##   choose_item(物品, 「只是看看」) —— 道具选择条：屏幕下方一排背包物品的图标 + 最后一格「只是看看」；选中的那格亮边、
##     图标上下浮 1 像素、上面显示名字。返回物品 id，选「只是看看」/ Esc 返回 ""。
##   choose_line(几句话) —— 对话选项：屏幕下方列出晨的 2~3 个回答，选中的那句亮、前面一个小三角。返回第几句。
##   两个都是：←/→ 或 ↑/↓ 换（轻响），E / 空格 / 回车 / Z / 鼠标点 确定（确认音 + 闪一下）。自动玩时 auto_i 那个。

signal advanced
signal picked(i: int)
signal menu_done(i: int)

const MAX_W := 196.0                 # 正文最宽（14 个汉字）
const CPS_ZH := 14.0
const CPS_EN := 30.0
const BOX_BG := Color(0.02, 0.05, 0.04, 0.78)
const BOX_EDGE := Color(0.5, 0.6, 0.55, 0.35)
const NARR_Y := 206.0
const NARR_W := 440.0               # 旁白最宽（左右各留 20），超过就换行
const NARR_LINE := 18.0             # 旁白一行多高
const HINT_TEX := preload("res://art/level1/hint_arrow.png")
const CHEN_SKIN := preload("res://scripts/chen.gd")
const ADDED_C := Color("#8fb8e0")       # 补写台词的蓝
const MURMUR_TIME := 3.5
## 对话那一带（11-04）：屏幕上从这里往下归对话框 / 选项 / 旁白 / 拿到东西的提示——三句对话选项最上面一行 186、
## 旁白 NARR_Y 206、拿到东西的提示 224、道具选择条 224 起。叠在画面上的小游戏面板一律在这条线以上结束
## （scripts/overlay_layout.gd 的 panel_pos / HintLabel 照这个摆）。
const BAND_TOP := 184.0
const VOICES := {"deer": "voice_deer", "miluo": "voice_miluo", "rabbit": "voice_rabbit"}   # 说话人 id → audio/sfx/voice/<名>.ogg
const VOICE_EVERY := 2               # 每几个字响一声
const VOICE_DB := -8.0
const VOICE_PITCH := 0.06            # 音高随机 ±
const VOICE_QUIET := "，。、！？；：…—「」『』（）《》“”‘’,.!?;:'\"()-~～ \n\t"

var auto_delay := -1.0               # >= 0：自动推进（每句停这么久）
var sfx: Callable                    # func(name, db, pitch)：选择 / 确认的声音（level_forest._sfx）
var avoid: Callable                  # func() -> Array[Rect2]：画面里的人占的屏幕矩形（story_runner），选项躲开它们
var chooser_rect: Callable           # func() -> Rect2：晨的屏幕矩形（story_runner.chen_screen_rect），选项躲人时贴着晨
var panel_rect: Callable             # func() -> Rect2：开着的小游戏面板（story_runner.mech_panel_rect），对话框不落进去
var keep_clear: Callable             # func() -> Rect2：小游戏里要一直看得见的人（兔子舞步：兔子 + 头顶箭头），对话框挪到它上面
var _murmur_t := 0.0
# 菜单（道具选择条 / 对话选项）
var _menu_kind := ""                 # "" / "items" / "lines"
var _menu_opts: Array = []           # items：[{id, icon, name}]（最后一个 id = "" 是「只是看看」）；lines：[String]
var _menu_sel := 0
var _menu_age := 0.0
var _menu_auto := -1
var _menu_done := false
var _menu_root: Control
var _menu_items: Array[Control] = []
var _menu_name: Label
var _edge: Control
var _edge_side := 0
var _edge_a := 0.0
var instant := false
var top_limit := 4.0                 # 框最高到哪（黑边在的时候往下挪）

var _box: PanelContainer
var _name: Label
var _text: Label
var _tail: Control
var _more: ColorRect
var _anchor: Callable
var _voice: AudioStreamPlayer
var _voice_stream: AudioStream      # 这句话用的音（null = 不出声）
var _voice_at := 0                  # 已经处理到第几个字
var _voice_n := 0                   # 出声字计数
var _typing := false
var _chars := 0.0
var _cps := 14.0
var _open := false                   # 在等确认
var _rename_lock := false            # 说话人改名的渐变还没播完：确认键吞掉，不让翻到下一句
var _age := 0.0
var _narr: Label
var _narr_t := 0.0
var _narr_wait := false
var _toast: HBoxContainer
var _toast_icon: TextureRect
var _toast_label: Label
var _toast_tw: Tween
# 点选
var _pick_on := false
var _pick_opts: Array = []           # [{label, rect: Callable → Rect2（屏幕坐标，空 = 没有物件）}]
var _pick_sel := 0
var _pick_age := 0.0
var _pick_auto := -1
var _pick_arrow: TextureRect
var _pick_label: Label
var _pick_row: BoxContainer        # 一排放得下就横排，放不下就竖着一列
var _pick_btns: Array[Button] = []
# 结束卡
var _end: Control
var _t := 0.0


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme = UITheme.get_theme()
	_box = PanelContainer.new()
	_box.add_theme_stylebox_override("panel", UITheme.box(BOX_BG, BOX_EDGE, 1, Vector4(7, 4, 7, 5)))
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.visible = false
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.add_child(v)
	_name = _mk_label(UITheme.ACCENT)
	v.add_child(_name)
	_text = _mk_label(UITheme.TEXT)
	_text.add_theme_constant_override("line_spacing", 2)
	_text.visible_characters_behavior = TextServer.VC_CHARS_AFTER_SHAPING     # 打字时不重新排版（行不跳）
	v.add_child(_text)
	add_child(_box)
	_voice = AudioStreamPlayer.new()
	_voice.bus = "SFX" if AudioServer.get_bus_index("SFX") >= 0 else "Master"
	_voice.volume_db = VOICE_DB
	add_child(_voice)
	_more = ColorRect.new()
	_more.size = Vector2(3, 1)
	_more.color = UITheme.TEXT_DIM
	_more.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_more)
	_more.visible = false
	_tail = Control.new()
	_tail.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tail.draw.connect(_draw_tail)
	_tail.size = Vector2(5, 3)
	add_child(_tail)
	_tail.visible = false

	_narr = _mk_label(Color("#c5d3ca"))
	_narr.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_narr.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART     # 11-04 作者「字又到外面了」：长旁白换行，不出屏
	_narr.size = Vector2(NARR_W, 16)
	_narr.position = Vector2((480.0 - NARR_W) / 2.0, NARR_Y)
	_narr.add_theme_color_override("font_shadow_color", Color(0.0, 0.03, 0.02, 0.8))
	_narr.add_theme_constant_override("shadow_offset_x", 0)
	_narr.add_theme_constant_override("shadow_offset_y", 1)
	_narr.modulate.a = 0.0
	add_child(_narr)

	_toast = HBoxContainer.new()
	_toast.add_theme_constant_override("separation", 4)
	_toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toast.modulate.a = 0.0
	_toast_icon = TextureRect.new()
	_toast_icon.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	_toast_icon.custom_minimum_size = Vector2(16, 16)
	_toast_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toast.add_child(_toast_icon)
	_toast_label = _mk_label(UITheme.TEXT)
	_toast.add_child(_toast_label)
	add_child(_toast)

	_pick_arrow = TextureRect.new()
	_pick_arrow.texture = HINT_TEX
	_pick_arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pick_arrow.visible = false
	add_child(_pick_arrow)
	_pick_label = _mk_label(UITheme.TEXT)
	_pick_label.add_theme_color_override("font_shadow_color", Color(0.0, 0.03, 0.02, 0.8))
	_pick_label.add_theme_constant_override("shadow_offset_x", 0)
	_pick_label.add_theme_constant_override("shadow_offset_y", 1)
	_pick_label.visible = false
	add_child(_pick_label)
	_pick_row = BoxContainer.new()
	_pick_row.add_theme_constant_override("separation", 6)
	_pick_row.visible = false
	add_child(_pick_row)


func _mk_label(c: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", 14)
	l.add_theme_color_override("font_color", c)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


# ======================================================================= 对话
## 说一句：等到玩家按确认（第二下）才返回。anchor：func() -> Vector2，说话人头顶的屏幕坐标。
## rename_to：这句话打完字以后，名字那一栏渐变成 rename_to（11-08 作者：兔子说自己是首领，名字「兔子」→「兔子首领王」，
## 渐变播完之前不能翻到下一句）
func say(who_name: String, name_color: Color, text: String, anchor: Callable, added := false, typing_sec := 0.0, layout_peer := "", voice := "", rename_to := "") -> void:
	if instant:
		return
	_murmur_t = 0.0
	if voice == "chen" and hero_portrait:
		# 主角开口：不在头顶出框，直接切到立绘和对话框（见下面「主角说话」）
		close_box()
		_hero_show(who_name, name_color, text, added)
		_open = true
		_typing = true
		_age = 0.0
		await advanced
		return
	_hero_hide()
	_show_line(who_name, name_color, text, anchor, added, layout_peer)
	_set_voice(voice)
	if typing_sec > 0.0:
		_cps = maxf(1.0, float(_text.get_total_character_count()) / typing_sec)
	_typing = true
	_open = true
	_age = 0.0
	if rename_to != "" and rename_to != who_name:
		_rename_lock = true
		_rename(rename_to)                   # 不等：自己跑，播完解锁
	await advanced


## 名字渐变：等字打完、停一下，旧名字 4 档淡出 → 换字（框按新名字重新量宽、摆位置）→ 新名字 4 档淡入，带一下亮色再回原色
func _rename(to: String) -> void:
	while _open and _typing:
		await get_tree().process_frame
	await get_tree().create_timer(0.45).timeout
	if not _open:
		_rename_lock = false
		return
	var col: Color = _name.get_theme_color("font_color")
	var tw := create_tween()
	tw.tween_method(func(v: float): _name.modulate.a = ceilf((1.0 - v) * 4.0) / 4.0, 0.0, 1.0, 0.5)
	await tw.finished
	_name.text = to
	_box.size = Vector2.ZERO
	_box.reset_size()
	_place_box()
	_name.add_theme_color_override("font_color", col.lerp(Color(1.0, 0.93, 0.62), 0.7))
	var tw2 := create_tween()
	tw2.tween_method(func(v: float): _name.modulate.a = floorf(v * 4.0) / 4.0, 0.0, 1.0, 0.6)
	tw2.tween_interval(0.35)
	tw2.tween_callback(func(): _name.add_theme_color_override("font_color", col))
	tw2.tween_interval(0.2)
	await tw2.finished
	_rename_lock = false


## 小声自言自语：不等按键，几秒后自己消失；正在对话时不说
func murmur(who_name: String, name_color: Color, text: String, anchor: Callable, added := false, voice := "") -> void:
	if instant or _open or _pick_on:
		return
	_show_line(who_name, name_color, text, anchor, added)
	_set_voice(voice)
	_typing = true
	_murmur_t = MURMUR_TIME
	_age = 0.0


func _show_line(who_name: String, name_color: Color, text: String, anchor: Callable, added: bool, layout_peer := "") -> void:
	_anchor = anchor
	_text.add_theme_color_override("font_color", ADDED_C if added else UITheme.TEXT)
	_name.text = who_name
	_name.modulate.a = 1.0                   # 上一句的改名渐变被打断时别留着半透明
	_name.visible = who_name != ""
	_name.add_theme_color_override("font_color", name_color)
	_text.text = text
	# 宽度：一行放得下就按字宽，放不下就固定 MAX_W 自动换行
	var w := 0.0
	for line in (text + "\n" + layout_peer).split("\n"):
		w = maxf(w, UITheme.font().get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x)
	if w > MAX_W:
		_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_text.custom_minimum_size = Vector2(MAX_W, 0)
	else:
		_text.autowrap_mode = TextServer.AUTOWRAP_OFF
		_text.custom_minimum_size = Vector2.ZERO
	if layout_peer != "":
		var height := maxf(_line_layout_height(text, MAX_W), _line_layout_height(layout_peer, MAX_W))
		_text.custom_minimum_size = Vector2(minf(ceilf(w), MAX_W), height)
	_text.visible_characters = 0
	_chars = 0.0
	_cps = CPS_ZH if I18n.is_zh() else CPS_EN
	_box.visible = true
	_tail.visible = true
	_more.visible = false
	_box.size = Vector2.ZERO
	_box.reset_size()
	_box.modulate.a = 0.0
	create_tween().tween_property(_box, "modulate:a", 1.0, 0.15)
	_place_box()


func _set_voice(who: String) -> void:
	_voice_at = 0
	_voice_n = 0
	_voice_stream = null
	if VOICES.has(who):
		var p := "res://audio/sfx/voice/%s.ogg" % VOICES[who]
		if ResourceLoader.exists(p):
			_voice_stream = load(p)


## 打字推进到 shown 个字：新出来的字里每 VOICE_EVERY 个「出声字」哔一声
func _voice_tick(shown: int) -> void:
	if _voice_stream == null:
		return
	var t := _text.text
	var beep := false
	while _voice_at < shown and _voice_at < t.length():
		if not VOICE_QUIET.contains(t[_voice_at]):
			if _voice_n % VOICE_EVERY == 0:
				beep = true
			_voice_n += 1
		_voice_at += 1
	if beep:
		_voice.stream = _voice_stream
		_voice.pitch_scale = 1.0 + randf_range(-VOICE_PITCH, VOICE_PITCH)
		_voice.play()


func _voice_stop() -> void:
	_voice_stream = null
	if _voice != null:
		_voice.stop()


static func _line_layout_height(value: String, width: float) -> float:
	var font := UITheme.font()
	var breaks := TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND | TextServer.BREAK_ADAPTIVE
	var layout := font.get_multiline_string_size(value, HORIZONTAL_ALIGNMENT_LEFT, width, 14, -1, breaks)
	var line_height := font.get_height(14)
	var count := maxi(1, roundi(layout.y / line_height))
	return ceilf(layout.y) + 2.0 * (count - 1)


func close_box() -> void:
	_hero_hide()
	_voice_stop()
	_open = false
	_box.visible = false
	_tail.visible = false
	_more.visible = false


func is_open() -> bool:
	return _open or _narr_wait


## 现在有没有字在显示（对话框、选项、道具条、点选、旁白、自言自语）：小游戏的按键提示 / 字幕这时候让开
func showing() -> bool:
	return _hero_on or _open or _narr_wait or _pick_on or _menu_kind != "" or _murmur_t > 0.0 \
		or (_narr != null and _narr.visible and _narr.modulate.a > 0.05)


func is_typing() -> bool:
	return _typing


## 确认键 / 点击：在打字就补全，打完了就下一句
func confirm() -> bool:
	if _closeup_wait:
		_closeup_wait = false
		return true
	if _pick_on:
		_pick_choose(_pick_sel)
		return true
	if _murmur_t > 0.0 and not _open:
		return false
	if not _open:
		if _narr_wait:
			_narr_wait = false
			return true
		return false
	if _typing:
		_typing = false
		_text.visible_characters = -1
		_voice_stop()
		if _hero_on:
			_hero_finish()
		return true
	if _rename_lock:
		return true                          # 名字还在渐变：吞掉这一下
	if _hero_on:
		_hero_keep = 0.12                    # 他紧接着还有一句的话立绘不闪一下；这一小会儿没人接就收掉
	_open = false
	_box.visible = false
	_tail.visible = false
	_more.visible = false
	advanced.emit()
	return true


func _place_box() -> void:
	_box.reset_size()
	var a: Vector2 = _anchor.call() if _anchor.is_valid() else Vector2(240, 60)
	var sz := _box.size
	var x := clampf(round(a.x - sz.x / 2.0), 6.0, 474.0 - sz.x)
	var y := roundf(a.y - 5.0 - sz.y)
	y = clampf(y, top_limit, 230.0 - sz.y)
	if panel_rect.is_valid():
		var pr: Rect2 = panel_rect.call()
		if pr.size.x > 0.0 and pr.intersects(Rect2(x, y, sz.x, sz.y + 3.0)):
			# 面板下面那一带（BAND_TOP 起）归对话框；放不下就贴着面板上沿外面
			var below := maxf(BAND_TOP, pr.end.y + 2.0)
			if below + sz.y <= 268.0:
				y = below
			elif pr.position.y - 3.0 - sz.y >= top_limit:
				y = pr.position.y - 3.0 - sz.y
	if keep_clear.is_valid():
		# 11-08 作者「挡住兔子，跳舞就看不清」：框挪到它上面（顶到 top_limit 为止），上面放不下就放到它下面
		var kr: Rect2 = keep_clear.call()
		if kr.size.x > 0.0 and kr.intersects(Rect2(x, y, sz.x, sz.y + 3.0)):
			y = maxf(top_limit, kr.position.y - 4.0 - sz.y)
			if kr.intersects(Rect2(x, y, sz.x, sz.y + 3.0)):
				y = minf(kr.end.y + 2.0, 268.0 - sz.y)
	var xy := _dodge_cards(Rect2(x, y, sz.x, sz.y + 3.0))
	x = xy.x
	y = xy.y
	_box.position = Vector2(x, y)
	# 小尖角：框下沿、对着说话人（框贴边时尖角还在框里）
	var tx := clampf(round(a.x) - 2.0, x + 3.0, x + sz.x - 8.0)
	_tail.position = Vector2(tx, y + sz.y)
	_tail.visible = _box.visible and a.y - 5.0 >= y + sz.y - 1.0
	_more.position = Vector2(x + sz.x - 8.0, y + sz.y - 4.0)


## 11-05 夜测（第一段飞行，挑纪念品）：右上角的说明卡（cockpit_keepsake.gd，宽 236）把晨头上的话框盖掉一半（「小鹿塞给我的。」）。
## 话框碰到开着的说明卡：先往卡左边让，左边放不下就放到卡下面。
func _dodge_cards(r: Rect2) -> Vector2:
	var kc := get_node_or_null("keepsake_choice")
	if kc == null or not (kc is CanvasItem) or not (kc as CanvasItem).visible:
		return r.position
	for c in kc.get_children():
		if not (c is Panel) or not (c as Panel).visible or (c as Panel).modulate.a < 0.1 or (c as Panel).size.x < 100.0:
			continue
		var pr := Rect2((c as Panel).global_position, (c as Panel).size).grow(3.0)
		if not pr.intersects(r):
			continue
		var nx := pr.position.x - r.size.x
		if nx >= 6.0:
			return Vector2(roundf(nx), r.position.y)
		var ny := pr.end.y
		if ny + r.size.y <= 230.0:
			return Vector2(r.position.x, roundf(ny))
	return r.position


func _draw_tail() -> void:
	# 5×3 的像素尖角，挂在框下沿：5、3、1，两边一格框边色
	var rows := [5, 3, 1]
	for i in rows.size():
		var w: int = rows[i]
		var x0: int = (5 - w) / 2
		_tail.draw_rect(Rect2(x0, i, w, 1), BOX_BG)
		_tail.draw_rect(Rect2(x0, i, 1, 1), BOX_EDGE)
		_tail.draw_rect(Rect2(x0 + w - 1, i, 1, 1), BOX_EDGE)


# ======================================================================= 主角说话
## 作者 12-25：「从这里开始主角，就是换成我们的章鱼……他说话的时候，直接切换到立绘和对话框，就可以」。
## 主角（say 的 voice == "chen"）的每一句：画面压暗，左边是会动的半身立绘（scripts/hero_talk.gd），底下一条横着的对话框，字在框里一个个蹦出来。
## 作者 12-26：「立绘不应该是全身，而是半身，放在左边，有一半身体是被对话框遮住的」——
##   立绘站在对话框后面：腰带往下（大衣下摆、垂着的那只手、触手腿）都在框后面，框的上沿就是切口，所以不悬空、也看不见切口。
##   框后面那一截不画（_hero_clip 裁掉），免得透过半透明的框看见一团腿压在字底下。手抬起来时从框后面伸出来，放下去就回到框后面。
##   立绘的一个像素 = 屏幕上整数个像素（_hero_fit 照窗口大小算），窗口不是 720p 的整数倍时也不糊、不出现宽窄不一的像素。
##   话长了框往上长，立绘跟着往上让，嘴不会被框盖住；帽子顶到屏幕上沿就不再让。
## 字还是 12-24 定的那种不太工整的字（scripts/hero_words.gd，「字打出来不能那么工整，应该稍微的乱一点点」），只是现在放在框里。
## 不淡入淡出，直接切。连着说几句时立绘不收（_hero_keep）；别人一开口、对话结束就收掉，回到游戏画面。
## 确认键和别人的台词一样：第一下把这句补完，第二下下一句。自己小声嘀咕（murmur）、头顶的小气泡（bark）不切立绘，免得走着路被打断。
## 情绪和动作：剧本那一步写了 "mood" / "act" 就用（story_runner 放进 hero_hint）；没写就看这句话的标点猜一个（_hero_guess）。
## hero_portrait = false（--chen_old）：主角还是晨原来的样子，照旧在头顶出框。
const HERO_DIM := Color(0.035, 0.02, 0.05, 0.66)
const HERO_X := 10.0                         # 立绘左边（它的图左边留了 11 像素空，手臂荡到最左也不会出屏幕）
const HERO_SCALE := 0.95                     # 立绘一个像素最多占这么多（480×270 里的单位）；实际取不超过它的整数屏幕像素
const HERO_CUT := 190.0                      # 立绘从上往下第几行压在框的上沿：腰带下面一点
const HERO_HAT := -10.0                      # 帽顶在立绘里的第几行（帽子比图的上边高）
const HERO_TOP := 3.0                        # 帽顶最高到屏幕哪里
const HERO_BOX_X := 14.0
const HERO_BOX_W := 452.0
const HERO_BOX_BOTTOM := 263.0
const HERO_BOX_MIN := 74.0                   # 框最矮这么高（名字 + 两行）：一两行的话立绘不上下跳
const HERO_TEXT_W := 424.0
const HERO_BG := Color(0.07, 0.04, 0.08, 0.9)
const HERO_EDGE := Color(0.76, 0.56, 0.5, 0.55)

var hero_portrait := CHEN_SKIN.hero_skin()
var hero_hint: Array = []                    # [情绪, 动作]，只管下一句
var _hero_on := false
var _hero_keep := 0.0
var _hero_len := 0.0                         # 这一句念完要多久（自动播放时等它）
var _hero_root: Control
var _hero_talk: HeroTalk
var _hero_words: HeroWords
var _hero_box: Panel
var _hero_name: Label
var _hero_clip: Control
var _hero_more: ColorRect


func _hero_build() -> void:
	_hero_root = Control.new()
	_hero_root.name = "HeroSay"
	_hero_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_hero_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hero_root.visible = false
	add_child(_hero_root)
	move_child(_hero_root, 0)
	var dim := ColorRect.new()
	dim.color = HERO_DIM
	dim.position = Vector2(-40, -40)             # 镜头抖的时候边上不露
	dim.size = Vector2(560, 350)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hero_root.add_child(dim)
	_hero_clip = Control.new()                   # 只画框上沿以上的部分
	_hero_clip.clip_contents = true
	_hero_clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hero_clip.position = Vector2(-40, -40)
	_hero_root.add_child(_hero_clip)
	_hero_talk = HeroTalk.new()
	_hero_talk.ground = false
	_hero_clip.add_child(_hero_talk)
	_hero_box = Panel.new()
	_hero_box.add_theme_stylebox_override("panel", UITheme.box(HERO_BG, HERO_EDGE, 1))
	_hero_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hero_root.add_child(_hero_box)
	_hero_name = _mk_label(UITheme.ACCENT)
	_hero_box.add_child(_hero_name)
	_hero_words = HeroWords.new()
	_hero_words.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_hero_box.add_child(_hero_words)
	_hero_more = ColorRect.new()
	_hero_more.size = Vector2(3, 3)
	_hero_more.color = UITheme.TEXT_DIM
	_hero_more.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hero_box.add_child(_hero_more)


## 没写情绪的台词：照标点猜。只用不拿花、不亮刀的那几种动作（递花、闻花、压过来是有戏的时候才用的）
static func _hero_guess(text: String) -> Array:
	var t := text.strip_edges()
	if t.begins_with("…") or t.begins_with("..."):
		return ["sad", "nod"]
	if t.contains("？") or t.contains("?"):
		return ["calm", "shrug"]
	if t.contains("！") or t.contains("!"):
		return ["wide", "nod"]
	return ["calm", "nod"]


func _hero_show(who_name: String, name_color: Color, text: String, added: bool) -> void:
	if _hero_root == null:
		_hero_build()
	var how: Array = hero_hint if hero_hint.size() == 2 else _hero_guess(text)
	hero_hint = []
	if not HeroTalk.MOOD.has(how[0]):
		how[0] = "calm"
	if not HeroTalk.ACTS.has(how[1]):
		how[1] = "nod"
	_hero_on = true
	_hero_keep = 0.0
	_hero_root.visible = true
	_hero_bark(false)
	_hero_name.text = who_name
	_hero_name.visible = who_name != ""
	_hero_name.add_theme_color_override("font_color", name_color)
	_hero_talk.say(text.replace("\n", ""), how[0], how[1])
	_hero_words.modulate = ADDED_C.lerp(Color.WHITE, 0.35) if added else Color.WHITE
	_hero_words.say(text, how[0], HERO_TEXT_W)
	_hero_len = text.length() * _hero_talk.char_sec()
	# 框贴着屏幕下沿，多高看这句话排了几行；话长了往上长
	var top := 22.0 if _hero_name.visible else 8.0
	var h := maxf(HERO_BOX_MIN, top + _hero_words.lines * HeroWords.LINE + 12.0)
	var y := maxf(8.0, HERO_BOX_BOTTOM - h)
	_hero_box.position = Vector2(HERO_BOX_X, y)
	_hero_box.size = Vector2(HERO_BOX_W, h)
	_hero_name.position = Vector2(12, 4)
	_hero_words.position = Vector2(13, top)
	_hero_more.position = Vector2(HERO_BOX_W - 10.0, h - 8.0)
	_hero_more.visible = false
	_hero_fit(y)


## 立绘摆在框后面：HERO_CUT 那一行压在框的上沿（box_y），框后面的不画。
## 一个立绘像素 = 整数个屏幕像素，位置也落在屏幕像素上（窗口最大化时一个单位是 3.7 个屏幕像素这种，不这样算就糊）。
func _hero_fit(box_y: float) -> void:
	var px := maxf(0.01, get_viewport().get_stretch_transform().get_scale().y)      # 一个单位几个屏幕像素
	var k := maxf(1.0, floorf(HERO_SCALE * px + 0.001))
	var sc := k / px
	var at := Vector2(HERO_X, maxf(HERO_TOP - HERO_HAT * sc, box_y - HERO_CUT * sc))
	at = (at * px).round() / px
	_hero_clip.size = Vector2(560, box_y + 1.0 - _hero_clip.position.y)      # 多留一个单位压在框边底下，不露缝
	_hero_talk.scale = Vector2.ONE * sc
	_hero_talk.position = at - _hero_clip.position


## 这句话直接补完：字全出来，嘴合上
func _hero_finish() -> void:
	_hero_talk.said = maxf(_hero_talk.said, _hero_len + 0.01)
	_hero_words.shown = 9999.0


func _hero_hide() -> void:
	if not _hero_on:
		return
	_hero_on = false
	_hero_keep = 0.0
	_hero_root.visible = false
	_hero_talk.shut_up()
	_hero_bark(true)


## 立绘开着时，别人头顶的小气泡（story_bark.gd，和本节点并排）先藏起来，免得和对话框叠字
func _hero_bark(on: bool) -> void:
	var b := get_parent().get_node_or_null("StoryBark") if get_parent() != null else null
	if b is CanvasItem:
		(b as CanvasItem).modulate.a = 1.0 if on else 0.0


func _hero_tick(delta: float) -> void:
	if not _hero_on:
		return
	if not _open:
		_hero_keep -= delta
		if _hero_keep <= 0.0:
			_hero_hide()
		return
	if _typing:
		_hero_words.shown = _hero_talk.said / _hero_talk.char_sec() + 1.0
		if not _hero_talk.talking():
			_typing = false
			_hero_words.shown = 9999.0
	# 说话时看着屏幕外的你，说完眼睛自己到处看
	if _typing:
		_hero_talk.gaze_at(Vector2(200, 96) + Vector2(sin(_t * 0.9) * 40.0, 0))
	else:
		_hero_talk.gaze_free()
	_hero_more.visible = not _typing and fmod(_t, 1.0) < 0.6


# ======================================================================= 旁白 / 小提示
## 屏幕中下方一行小字。停 hold 秒（或按确认）就返回；字自己再留一会儿慢慢淡掉。
func narr(text: String, hold: float) -> void:
	if instant:
		return
	_narr.text = text
	# 换行以后往上长（最后一行还在 NARR_Y），不往对话框那边掉
	_narr.size = Vector2(NARR_W, 16)
	var lines := maxi(1, _narr.get_line_count())
	_narr.position.y = NARR_Y - float(lines - 1) * NARR_LINE
	_narr.modulate.a = 0.0
	_narr_t = hold + 2.2
	var tw := create_tween()
	tw.tween_property(_narr, "modulate:a", 1.0, 0.35)
	_narr_wait = true
	var t := 0.0
	var limit := hold if auto_delay < 0.0 else minf(hold, auto_delay + 0.2)
	while _narr_wait and t < limit:
		if not is_inside_tree():
			return                                # 换场景 / 跳节拍时已经不在树里了
		await StoryState.frame(get_tree())
		t += get_process_delta_time()
	_narr_wait = false


## 选项 / 点选一出来，屏幕下面还在慢慢淡的旁白和小提示（「记进了日记」）马上淡掉
## （夜测 11-01：「预计航程：多了一点。」压在燃料选项底下、「记进了日记」压在来客册选项第三行上，字叠在一起）
## 点选 / 选项要出来了：旁白和「拿到东西」的提示让开。11-04 --qa_live：原来 0.2 秒淡出，这 0.2 秒里旁白（y 206）、
## 提示（y 224）和选项（y 204 起）叠在一起；选项就在那一带，所以直接收掉
func _fade_narr_now() -> void:
	if _narr_t > 0.0 or _narr.modulate.a > 0.01:
		_narr_t = 0.0
		_narr.modulate.a = 0.0
	if _toast.modulate.a > 0.01:
		if _toast_tw != null and _toast_tw.is_valid():
			_toast_tw.kill()
		_toast.modulate.a = 0.0


func toast(icon: Texture2D, text: String) -> void:
	if instant:
		return
	_toast_icon.texture = icon
	_toast_icon.visible = icon != null
	_toast_label.text = text
	_toast.reset_size()
	var w := UITheme.font().get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + (20.0 if icon != null else 0.0)
	# 下面那一带被占着（选项开着、驾驶舱挑纪念品的托板和按键提示）：提示放到屏幕上方（11-04 --qa_live 查出来的叠字）
	var low_busy := menu_open() or picking() or has_node("keepsake_choice") or has_node("debris_steer")
	_toast.position = Vector2(round(240.0 - w / 2.0), 6.0 if low_busy else NARR_Y + 18.0)
	if _toast_tw != null and _toast_tw.is_valid():
		_toast_tw.kill()
	_toast_tw = create_tween()
	_toast_tw.tween_property(_toast, "modulate:a", 1.0, 0.25)
	_toast_tw.tween_interval(1.8)
	_toast_tw.tween_property(_toast, "modulate:a", 0.0, 0.6)


# ======================================================================= 点选
## options：[{label: String, rect: Callable（→ 屏幕 Rect2；Rect2() = 场景里没有这个物件）, node: Sprite2D 或 null}]。返回选了第几个。
## auto_pick >= 0：自动玩时过一会儿自己选它。
func pick(options: Array, auto_pick := -1) -> int:
	_hero_hide()
	if instant:
		return maxi(0, auto_pick)
	_pick_opts = options
	_pick_sel = 0
	_kbd_mouse = _last_mouse                 # 选项刚出来：鼠标没真的挪过，就不抢选中（停在那里的光标、手搭在触控板上的抖动）
	_pick_age = 0.0
	_pick_auto = auto_pick
	_pick_on = true
	_fade_narr_now()
	var all_in_scene := true
	for o in options:
		var r: Rect2 = (o["rect"] as Callable).call()
		if r.size == Vector2.ZERO:
			all_in_scene = false
	for b in _pick_btns:
		b.queue_free()
	_pick_btns.clear()
	_pick_row.visible = not all_in_scene
	if not all_in_scene:
		# 场景里没有这些物件：下面一排按钮（字长、一排超出屏幕就竖着排）
		var row_w := 0.0
		for o in options:
			row_w += UITheme.font().get_string_size(str(o["label"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 18.0
		_pick_row.vertical = row_w > 460.0
		_pick_row.add_theme_constant_override("separation", 3 if _pick_row.vertical else 6)
		for i in options.size():
			var b := Button.new()
			b.text = str(options[i]["label"])
			b.focus_mode = Control.FOCUS_NONE
			b.pressed.connect(_pick_choose.bind(i))
			b.mouse_entered.connect(func(): _pick_sel = i)
			_pick_row.add_child(b)
			_pick_btns.append(b)
		_pick_row.reset_size()
	var i: int = await picked
	return i


var _pick_done := false


func _set_sel(i: int) -> void:
	if i == _pick_sel:
		return
	_pick_sel = i
	if sfx.is_valid():
		sfx.call("ui_click", -14.0, 1.35)


func _pick_choose(i: int) -> void:
	if not _pick_on or _pick_done:
		return
	_pick_done = true
	_pick_sel = i
	if sfx.is_valid():
		sfx.call("tick", -5.0, 1.0)
	# 选中的那个闪一下，停一小会儿再往下
	var n: Sprite2D = _pick_opts[i].get("node", null)
	if n != null and is_instance_valid(n):
		n.modulate = Color(1.9, 1.9, 1.9, n.modulate.a)
	await get_tree().create_timer(0.35, false).timeout
	_pick_restore()
	_pick_on = false
	_pick_done = false
	_pick_arrow.visible = false
	_pick_label.visible = false
	_pick_row.visible = false
	picked.emit(i)


## 选中的物件：亮一档、上下浮 1 像素；别的恢复
func _pick_light() -> void:
	for k in _pick_opts.size():
		var n: Sprite2D = _pick_opts[k].get("node", null)
		if n == null or not is_instance_valid(n):
			continue
		if not n.has_meta("pick_y"):
			n.set_meta("pick_y", n.position.y)
		var base_y: float = n.get_meta("pick_y")
		if k == _pick_sel:
			if not _pick_done:
				n.modulate = Color(1.4, 1.4, 1.4, n.modulate.a)
			n.position.y = base_y - (1.0 if fmod(_t, 0.8) < 0.4 else 0.0)
		else:
			n.modulate = Color(1, 1, 1, n.modulate.a)
			n.position.y = base_y


func _pick_restore() -> void:
	for o in _pick_opts:
		var n: Sprite2D = o.get("node", null)
		if n == null or not is_instance_valid(n):
			continue
		n.modulate = Color(1, 1, 1, n.modulate.a)
		if n.has_meta("pick_y"):
			n.position.y = n.get_meta("pick_y")
			n.remove_meta("pick_y")


func _update_pick(delta: float) -> void:
	_pick_age += delta
	if _pick_auto >= 0 and auto_delay >= 0.0:
		if _pick_age > 0.5:
			_set_sel(_pick_auto)
		if _pick_age > 1.0:
			_pick_choose(_pick_auto)
			return
	if _pick_row.visible:
		_pick_row.position = Vector2(round(240.0 - _pick_row.size.x / 2.0), minf(NARR_Y - 4.0, round(262.0 - _pick_row.size.y)))
		for i in _pick_btns.size():
			_pick_btns[i].modulate = Color(1.25, 1.25, 1.25) if i == _pick_sel else Color(0.8, 0.8, 0.8)
		return
	_pick_light()
	var r: Rect2 = (_pick_opts[_pick_sel]["rect"] as Callable).call()
	var bob := 1.0 if fmod(_t, 1.0) < 0.5 else 0.0
	_pick_arrow.visible = true
	_pick_arrow.position = Vector2(round(r.get_center().x - 2.0), round(r.position.y - 6.0 - bob))
	var lbl := str(_pick_opts[_pick_sel]["label"])
	_pick_label.visible = lbl != ""
	if _pick_label.text != lbl:
		_pick_label.text = lbl
		_pick_label.reset_size()
	var w := UITheme.font().get_string_size(lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	_pick_label.position = Vector2(clampf(round(r.get_center().x - w / 2.0), 4.0, 476.0 - w), round(r.position.y - 26.0))


func picking() -> bool:
	return _pick_on


## 下面那排点选按钮开着：鼠标点击要留给按钮自己（关卡别吞掉）
func pick_buttons_shown() -> bool:
	return _pick_on and _pick_row.visible


## 点选的判定框：最少 24×24
static func _grow_min(r: Rect2) -> Rect2:
	var c := r.get_center()
	var s := Vector2(maxf(r.size.x + 4.0, 24.0), maxf(r.size.y + 4.0, 24.0))
	return Rect2(c - s / 2.0, s)


# ======================================================================= 菜单：道具选择条 / 对话选项
func choose_item(items: Array, look_label: String, auto_i := -1) -> String:
	var opts: Array = items.duplicate()
	opts.append({"id": "", "icon": null, "name": look_label})
	if instant:
		return str(opts[clampi(auto_i, 0, opts.size() - 1)]["id"]) if auto_i >= 0 else ""
	_open_menu("items", opts, auto_i)
	var i: int = await menu_done
	return str(opts[i]["id"])


func choose_line(lines: Array, auto_i := -1) -> int:
	if instant:
		return maxi(0, auto_i)
	_open_menu("lines", lines, auto_i)
	var i: int = await menu_done
	return i


func menu_open() -> bool:
	return _menu_kind != ""


func _open_menu(kind: String, opts: Array, auto_i: int) -> void:
	_hero_hide()                             # 主角的立绘还没收：选项一出来就让开
	_fade_narr_now()
	_menu_kind = kind
	_menu_opts = opts
	_menu_sel = 0
	_kbd_mouse = _last_mouse
	_menu_age = 0.0
	_menu_auto = auto_i
	_menu_done = false
	if _menu_root != null:
		_menu_root.queue_free()
	_menu_items.clear()
	_menu_root = Control.new()
	_menu_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_menu_root)
	_menu_name = _mk_label(UITheme.TEXT)
	_menu_name.add_theme_color_override("font_shadow_color", Color(0.0, 0.03, 0.02, 0.8))
	_menu_name.add_theme_constant_override("shadow_offset_x", 0)
	_menu_name.add_theme_constant_override("shadow_offset_y", 1)
	_menu_root.add_child(_menu_name)
	if kind == "items":
		# 一排放不下就分几排（从下往上），「只是看看」在最后一排的最后
		var n := opts.size()
		var slot := 20.0
		var gap := 2.0
		var look_w := UITheme.font().get_string_size(str(opts[n - 1]["name"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 10.0
		var per_row := maxi(1, int((460.0 - look_w) / (slot + gap)))
		var rows := int(ceil(float(n - 1) / per_row)) if n > 1 else 1
		var row_y := 224.0 - (rows - 1) * (slot + gap)
		var i := 0
		for r in rows:
			var cnt := mini(per_row, n - 1 - r * per_row)
			var last := r == rows - 1
			var total := cnt * (slot + gap) + (look_w if last else -gap)
			var x := roundf(240.0 - total / 2.0)
			var y := row_y + r * (slot + gap)
			var k := 0
			while k < cnt or (last and k == cnt):
				var is_look := last and k == cnt
				var idx := n - 1 if is_look else i
				var p := Panel.new()
				p.mouse_filter = Control.MOUSE_FILTER_IGNORE
				var w := look_w if is_look else slot
				p.position = Vector2(x, y)
				p.size = Vector2(w, slot)
				_menu_root.add_child(p)
				p.set_meta("idx", idx)
				x += w + gap
				k += 1
				if not is_look:
					i += 1
		# 按 opts 的顺序排好（导航、点击都按这个）
		var panels: Array = []
		for c in _menu_root.get_children():
			if c is Panel:
				panels.append(c)
		panels.sort_custom(func(a, b): return int(a.get_meta("idx")) < int(b.get_meta("idx")))
		for idx in n:
			var p: Panel = panels[idx]
			if idx < n - 1:
				var tr := TextureRect.new()
				tr.texture = opts[idx]["icon"]
				tr.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
				tr.set_anchors_preset(Control.PRESET_FULL_RECT)
				tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
				p.add_child(tr)
			else:
				var l := _mk_label(UITheme.TEXT_DIM)
				l.text = str(opts[idx]["name"])
				l.position = Vector2(5, 2)
				p.add_child(l)
			_menu_items.append(p)
	else:
		var WIDTH := 308.0
		const GAP := 3.0
		# 选项文字固定缩进一格；箭头是单独的小 label 放在缩进里，选中才显示——换选项时文字不跳
		var indent := ceilf(UITheme.font().get_string_size(UITheme.MARK + " ", HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x)
		# 11-08 作者：只有一个选项（第一关问背包）也要在屏幕正中，不然看不出要点；框收窄到字宽
		var single := opts.size() == 1
		if single:
			WIDTH = minf(WIDTH, ceilf(UITheme.font().get_string_size(str(opts[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x) + indent + 2.0)
		var row_heights: Array[float] = []
		var height := 0.0
		for option in opts:
			var l := _mk_label(UITheme.TEXT_DIM)
			l.text = str(option)
			l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			var row_height := maxf(16.0, _line_layout_height(l.text, WIDTH - indent))
			row_heights.append(row_height)
			height += row_height + GAP
			var arrow := _mk_label(UITheme.TEXT)
			arrow.text = UITheme.MARK
			arrow.position = Vector2(-indent, 0)
			arrow.visible = false
			l.add_child(arrow)
			l.set_meta("arrow", arrow)
			_menu_items.append(l)
		var xy := Vector2(roundf(240.0 - WIDTH / 2.0), roundf(135.0 - height / 2.0)) if single \
			else _menu_dodge(120.0, 240.0 - height, WIDTH, height)
		for i in _menu_items.size():
			var l: Label = _menu_items[i]
			l.position = xy + Vector2(indent, 0)
			l.size = Vector2(WIDTH - indent, row_heights[i])
			var bg := ColorRect.new()
			bg.color = Color(BOX_BG, 0.85)
			bg.position = xy - Vector2(4, 1)
			bg.size = Vector2(WIDTH + 8, row_heights[i] + 2)
			bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
			l.set_meta("bg", bg)
			_menu_root.add_child(bg)
			_menu_root.add_child(l)
			xy.y += row_heights[i] + GAP
	_menu_style()


## 11-05 夜测：选项框压在人身上（晨站在 x 200 上下，选项从 x 120 摆到 y 240）。按顺序试：原位 → 晨右边紧挨着 →
## 晨左边紧挨着 → 晨头顶上方。11-05 作者看图：躲人时要贴着晨（选的人），别滑到画面另一头（收音机那次跑到弥洛右边）：
## 左右两边框边离晨最多 MENU_DODGE_MAX，中间有别人挡着、放不下就改头顶。头顶也放不下就原位（总比出屏幕好）。
## 挑物品那一排图标（choose_item）不躲人（作者定的），不走这里。
const MENU_DODGE_GAP := 8.0
const MENU_DODGE_MAX := 24.0         # 框边离晨最远多少像素


func _menu_dodge(x0: float, y: float, widest: float, h: float) -> Vector2:
	if not avoid.is_valid():
		return Vector2(x0, y)
	var rs: Array = avoid.call()
	var w := widest + 12.0
	var band := func(x: float, yy: float) -> Rect2:
		return Rect2(x - 4.0, yy - 1.0, w, h)
	var hit := func(r: Rect2) -> bool:
		for p in rs:
			if (p as Rect2).grow(2.0).intersects(r):
				return true
		return false
	if not hit.call(band.call(x0, y)):
		return Vector2(x0, y)
	var c := Rect2()
	if chooser_rect.is_valid():
		c = chooser_rect.call()
	if c.size.x < 0.5:
		return Vector2(x0, y)             # 晨不在画面里：没有可贴的人，原位
	var x_max := 474.0 - widest - 8.0
	# 右边：框左边离晨 GAP..MAX
	var g := MENU_DODGE_GAP
	while g <= MENU_DODGE_MAX:
		var xr := roundf(c.end.x + g + 4.0)
		if xr <= x_max and not hit.call(band.call(xr, y)):
			return Vector2(xr, y)
		g += 4.0
	# 左边：框右边离晨 GAP..MAX
	g = MENU_DODGE_GAP
	while g <= MENU_DODGE_MAX:
		var xl := roundf(c.position.x - g - w + 4.0)
		if xl >= 10.0 and not hit.call(band.call(xl, y)):
			return Vector2(xl, y)
		g += 4.0
	# 头顶：框底离晨头顶 GAP，横着对准晨
	var yu := roundf(c.position.y - MENU_DODGE_GAP - h)
	if yu >= top_limit + 36.0:
		var xc := clampf(roundf(c.get_center().x - w / 2.0 + 4.0), 10.0, maxf(x_max, 10.0))
		return Vector2(xc, yu)
	return Vector2(x0, y)


func _menu_style() -> void:
	for i in _menu_items.size():
		var on := i == _menu_sel
		if _menu_kind == "items":
			var p: Panel = _menu_items[i]
			p.add_theme_stylebox_override("panel", UITheme.box(Color(0.06, 0.1, 0.09, 0.9),
				UITheme.ACCENT if on else Color(0.3, 0.4, 0.35, 0.9), 1))
		else:
			var l: Label = _menu_items[i]
			(l.get_meta("arrow") as Label).visible = on
			l.add_theme_color_override("font_color", UITheme.TEXT if on else UITheme.TEXT_DIM)
	if _menu_kind == "items":
		var o: Dictionary = _menu_opts[_menu_sel]
		_menu_name.text = str(o["name"])
		_menu_name.visible = str(o["id"]) != ""
		var p: Control = _menu_items[_menu_sel]
		var w := UITheme.font().get_string_size(_menu_name.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
		_menu_name.position = Vector2(clampf(round(p.position.x + p.size.x / 2.0 - w / 2.0), 4.0, 476.0 - w), p.position.y - 18.0)
	else:
		_menu_name.visible = false


func _menu_set(i: int) -> void:
	if i == _menu_sel:
		return
	_menu_sel = i
	_menu_style()
	if sfx.is_valid():
		sfx.call("ui_click", -14.0, 1.35)


func _menu_choose(i: int) -> void:
	if _menu_kind == "" or _menu_done:
		return
	_menu_done = true
	_menu_set(i)
	var it: Control = _menu_items[i]
	if _menu_kind == "lines":
		if sfx.is_valid():
			sfx.call("choice_ring", -9.0, 1.0)
		_line_chosen_fx(i)
		await get_tree().create_timer(0.38, false).timeout
	else:
		if sfx.is_valid():
			sfx.call("tick", -5.0, 1.0)
		it.modulate = Color(1.8, 1.8, 1.8)
		await get_tree().create_timer(0.3, false).timeout
	_menu_kind = ""
	if _menu_root != null:
		_menu_root.queue_free()
		_menu_root = null
	menu_done.emit(i)


## 11-08 作者「每次选择一个对话选项的时候，我都希望有一个音效和视觉触发」：
## 选中的那句：字先亮到发白再回落、底框染一层晨的紫红；一道细光从左扫到右；箭头那里荡开两圈像素水波；
## 几粒 1 像素的光点从这一行往上飘、一闪一闪地淡掉。没选的几句同时淡出。
## 特效挂在对话界面自己身上（不挂 _menu_root），菜单关了以后水波和光点还会再飘一小会儿，叠在晨开口的那句上。
const CHOICE_FX_SEC := 0.95
const CHOICE_FX_C := Color("#f2d6ea")        # 比 ACCENT 亮的粉白：水波、扫光、光点


func _line_chosen_fx(i: int) -> void:
	var it: Label = _menu_items[i]
	var bg: ColorRect = it.get_meta("bg")
	var row := Rect2(bg.position, bg.size)
	# 没选的淡出
	for j in _menu_items.size():
		if j == i:
			continue
		var other: Label = _menu_items[j]
		var tw0 := create_tween().set_parallel()
		tw0.tween_property(other, "modulate:a", 0.0, 0.22)
		tw0.tween_property(other.get_meta("bg"), "modulate:a", 0.0, 0.22)
	# 选中的：字亮到发白再回落，底框染紫红
	it.modulate = Color(2.2, 2.0, 2.2)
	var tw := create_tween().set_parallel()
	tw.tween_property(it, "modulate", Color(1.25, 1.2, 1.25), 0.3).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_property(bg, "color", Color(UITheme.ACCENT.darkened(0.55), 0.9), 0.12)
	# 水波 + 扫光 + 光点：一个只负责画的 Control，进度 0→1 用 tween 推
	var fx := Control.new()
	fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fx.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(fx)
	var arrow: Label = it.get_meta("arrow")
	var center := (it.position + arrow.position + Vector2(4.0, row.size.y / 2.0 - 1.0)).round()
	var sparks: Array = []
	for k in 9:
		sparks.append({
			"x": row.position.x + randf_range(6.0, row.size.x - 6.0),
			"y": row.position.y + randf_range(2.0, row.size.y - 2.0),
			"rise": randf_range(8.0, 20.0),
			"t0": randf_range(0.0, 0.25),
			"tw": randf_range(9.0, 16.0),
		})
	var state := {"p": 0.0}
	fx.draw.connect(func() -> void:
		var p: float = state["p"]
		var t := p * CHOICE_FX_SEC
		# 两圈水波（第二圈晚 0.12 秒、小一点）
		for w in [[0.0, 22.0], [0.12, 15.0]]:
			var q := clampf((t - float(w[0])) / 0.6, 0.0, 1.0)
			if q > 0.0 and q < 1.0:
				var r := lerpf(2.0, float(w[1]), 1.0 - pow(1.0 - q, 3.0))
				fx.draw_arc(center, roundf(r), 0.0, TAU, 40, Color(CHOICE_FX_C, (1.0 - q) * 0.85), 1.0, false)
		# 扫光：一条 5 像素宽的亮带从左扫到右，只在这一行里
		var s := clampf(t / 0.3, 0.0, 1.0)
		if s < 1.0:
			var x := roundf(lerpf(row.position.x - 5.0, row.end.x, s * s * (3.0 - 2.0 * s)))
			var band := Rect2(x, row.position.y, 5.0, row.size.y).intersection(row)
			if band.size.x > 0.0:
				fx.draw_rect(band, Color(CHOICE_FX_C, 0.28 * sin(PI * s)))
				fx.draw_rect(Rect2(band.position.x + band.size.x / 2.0, band.position.y, 1.0, band.size.y).intersection(row),
					Color(CHOICE_FX_C, 0.55 * sin(PI * s)))
		# 光点：往上飘、闪、淡
		for sp in sparks:
			var u := clampf((t - float(sp["t0"])) / (CHOICE_FX_SEC - float(sp["t0"])), 0.0, 1.0)
			if u <= 0.0 or u >= 1.0:
				continue
			var a := (1.0 - u) * (0.55 + 0.45 * sin(t * float(sp["tw"])))
			var pos := Vector2(float(sp["x"]), float(sp["y"]) - float(sp["rise"]) * (1.0 - pow(1.0 - u, 2.0))).round()
			fx.draw_rect(Rect2(pos, Vector2.ONE), Color(CHOICE_FX_C, a))
			if u < 0.35:
				# 刚冒出来时带个小十字，更像星光
				fx.draw_rect(Rect2(pos + Vector2(-1, 0), Vector2.ONE), Color(CHOICE_FX_C, a * 0.4))
				fx.draw_rect(Rect2(pos + Vector2(1, 0), Vector2.ONE), Color(CHOICE_FX_C, a * 0.4))
				fx.draw_rect(Rect2(pos + Vector2(0, -1), Vector2.ONE), Color(CHOICE_FX_C, a * 0.4))
				fx.draw_rect(Rect2(pos + Vector2(0, 1), Vector2.ONE), Color(CHOICE_FX_C, a * 0.4))
	)
	var ftw := create_tween()
	ftw.tween_method(func(v: float) -> void:
		state["p"] = v
		fx.queue_redraw(), 0.0, 1.0, CHOICE_FX_SEC)
	ftw.tween_callback(fx.queue_free)


func _menu_input(event: InputEvent) -> bool:
	var n := _menu_opts.size()
	if event is InputEventKey and event.pressed and not event.echo:
		var k: int = event.keycode
		if k in [KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_Z, KEY_E]:
			_menu_choose(_menu_sel)
		elif k in [KEY_LEFT, KEY_A, KEY_UP, KEY_W]:
			_kbd_mouse = _last_mouse
			_menu_set((_menu_sel + n - 1) % n)
		elif k in [KEY_RIGHT, KEY_D, KEY_DOWN, KEY_S]:
			_kbd_mouse = _last_mouse
			_menu_set((_menu_sel + 1) % n)
		elif k == KEY_ESCAPE and _menu_kind == "items":
			_menu_choose(n - 1)
		return true
	if event is InputEventMouseMotion:
		if not _mouse_awake(event.position):
			return false
		var hi := _menu_at(event.position)
		if hi >= 0:
			_menu_set(hi)
		return false
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var ci := _menu_at(event.position)
		_menu_choose(ci if ci >= 0 else _menu_sel)          # 点在别处 = 确定现在选中的那个
		return true
	return event is InputEventKey


## 11-06 作者：鼠标停在选项边缘，音效连续不断（--qa_live 量到抖 2 秒响 241 次）。两项的判定框各往外多 2 像素、行距只有 18，交界处两个都算中，
## 循环里先选上一项再选下一项，鼠标每动一下就响两声。现在一个位置只算一个结果：文字选项按行距接成一条（不留缝、不重叠）；
## 再留一点粘性：鼠标还在选中那项外面 MENU_STICK 像素以内就不换，手抖、压在交界线上也不会来回切。点击用同一个判定，点到的就是亮着的那项。
const MENU_STICK := 3.0
## 11-08 作者「我选选选为什么变得迟钝了」：鼠标停在选项上（选项常常正好弹在光标底下），手搭着触控板一抖就发一条 1 像素的 MouseMotion，
## hover 立刻把选中抢回光标下那项——键盘刚按的 ↓ 被抵消，看起来像按了没反应、要按好几下。现在：键盘换过选项（或选项刚弹出来）以后，
## 鼠标离开那时的位置 MOUSE_WAKE 像素以内的移动不算；真的挪开了，hover 再接管。
const MOUSE_WAKE := 6.0
const NO_MOUSE := Vector2(-9999, -9999)
var _last_mouse := NO_MOUSE          # 最近一次鼠标事件的位置（_input 里记）
var _kbd_mouse := NO_MOUSE           # 键盘换选项 / 选项弹出时鼠标在哪；NO_MOUSE = hover 照常


## 鼠标在哪：所有鼠标事件都记（不吞），剧情外挪过鼠标也算——选项弹出时就知道光标停在哪
func _input(event: InputEvent) -> void:
	if event is InputEventMouse:
		_last_mouse = (event as InputEventMouse).position


func _mouse_awake(p: Vector2) -> bool:
	if _kbd_mouse == NO_MOUSE:
		return true
	if p.distance_to(_kbd_mouse) < MOUSE_WAKE:
		return false
	_kbd_mouse = NO_MOUSE
	return true


func _menu_rect(i: int) -> Rect2:
	var c: Control = _menu_items[i]
	if _menu_kind == "lines":
		var gut: float = -(c.get_meta("arrow") as Control).position.x   # 箭头那格缩进也算在点击范围里
		return Rect2(c.position.x - gut - 2.0, c.position.y - 1.0, c.size.x + gut + 4.0, c.size.y + 2.0)
	return Rect2(c.position - Vector2(2, 2), c.size + Vector2(4, 4))


## 鼠标在哪一项上；不在任何一项上 = -1
func _menu_at(p: Vector2) -> int:
	if _menu_sel >= 0 and _menu_sel < _menu_items.size() and _menu_rect(_menu_sel).grow(MENU_STICK).has_point(p):
		return _menu_sel
	var best := -1
	var best_d := INF
	for i in _menu_items.size():
		var r := _menu_rect(i)
		if r.has_point(p):
			var d := r.get_center().distance_squared_to(p)
			if d < best_d:
				best_d = d
				best = i
	return best


# ======================================================================= 画的特写
var _closeup_wait := false


## 屏幕中间展开一张图（纸张展开：高度一档一档拉开，背景压暗），停 sec 秒或按确认提前收起
func closeup(tex: Texture2D, sec: float) -> void:
	if instant or tex == null:
		return
	var dim := ColorRect.new()
	dim.color = Color(0.0, 0.02, 0.01, 0.0)
	dim.size = Vector2(480, 270)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)
	var k := maxi(1, mini(int(400.0 / tex.get_width()), int(220.0 / tex.get_height())))
	var full := tex.get_size() * k
	var tr := TextureRect.new()
	tr.texture = tex
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_SCALE
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(tr)
	var cy := 128.0
	var set_h := func(h: float):
		h = maxf(2.0, roundf(h / 2.0) * 2.0)
		tr.size = Vector2(full.x, h)
		tr.position = (Vector2(240.0 - full.x / 2.0, cy - h / 2.0)).round()
	set_h.call(2.0)
	create_tween().tween_property(dim, "color:a", 0.6, 0.3)
	if sfx.is_valid():
		sfx.call("page_turn", -6.0, 1.0)
	for i in 7:                                   # 展开：七档
		await get_tree().create_timer(0.05, false).timeout
		set_h.call(full.y * float(i + 1) / 7.0)
	_closeup_wait = true
	var t := 0.0
	while _closeup_wait and t < sec:
		await StoryState.frame(get_tree())
		t += get_process_delta_time()
	_closeup_wait = false
	for i in 5:                                   # 收起
		await get_tree().create_timer(0.04, false).timeout
		set_h.call(full.y * float(4 - i) / 5.0)
	var tw := create_tween()
	tw.tween_property(dim, "color:a", 0.0, 0.25)
	await tw.finished
	tr.queue_free()
	dim.queue_free()


# ======================================================================= 屏幕边上的引导箭头
## side：-1 左边、1 右边、0 不画；y：屏幕 y
func edge_arrow(side: int, y: float) -> void:
	if _edge == null:
		_edge = Control.new()
		_edge.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_edge.size = Vector2(5, 9)
		_edge.draw.connect(_draw_edge)
		add_child(_edge)
	if side != 0:
		if side != _edge_side:
			_edge_side = side
			_edge.queue_redraw()
		_edge.position = Vector2(5.0 if side < 0 else 470.0, round(clampf(y, 30.0, 230.0)))
	var want := 0.0 if side == 0 else 0.35 + 0.2 * sin(_t * 2.6)
	_edge_a = move_toward(_edge_a, want, get_process_delta_time() * 1.5)
	_edge.modulate.a = _edge_a
	_edge.visible = _edge_a > 0.01


func _draw_edge() -> void:
	# 5×9 的像素三角，指向屏幕外
	for i in 5:
		var h := 9 - i * 2
		var x := i if _edge_side > 0 else 4 - i
		_edge.draw_rect(Rect2(x, i, 1, h), Color(0.88, 0.95, 0.9, 1.0))


# ======================================================================= 输入（level_forest 在剧情播放时转过来）
func handle_input(event: InputEvent) -> bool:
	if _menu_kind != "":
		return _menu_input(event)
	var is_confirm := false
	if event is InputEventKey and event.pressed and not event.echo:
		var k: int = event.keycode
		if k in [KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_Z, KEY_E]:
			is_confirm = true
		elif _pick_on and not _pick_opts.is_empty() and k in [KEY_LEFT, KEY_A, KEY_UP]:
			_kbd_mouse = _last_mouse
			_set_sel((_pick_sel + _pick_opts.size() - 1) % _pick_opts.size())
			return true
		elif _pick_on and not _pick_opts.is_empty() and k in [KEY_RIGHT, KEY_D, KEY_DOWN]:
			_kbd_mouse = _last_mouse
			_set_sel((_pick_sel + 1) % _pick_opts.size())
			return true
	elif event is InputEventMouseMotion and _pick_on and not _pick_row.visible and _mouse_awake(event.position):
		# 两个点选物件的判定框叠在一起时同样不来回切（见 _menu_at）：还在选中那个的框里就不换，否则取第一个中的
		var sel_ok: bool = _pick_sel >= 0 and _pick_sel < _pick_opts.size() \
				and _grow_min((_pick_opts[_pick_sel]["rect"] as Callable).call()).grow(MENU_STICK).has_point(event.position)
		if not sel_ok:
			for i in _pick_opts.size():
				var r: Rect2 = (_pick_opts[i]["rect"] as Callable).call()
				if _grow_min(r).has_point(event.position):
					_set_sel(i)
					break
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if _pick_on:
			if _pick_row.visible:
				return false          # 按钮自己处理
			for i in _pick_opts.size():
				var r: Rect2 = (_pick_opts[i]["rect"] as Callable).call()
				if _grow_min(r).has_point(event.position):
					_pick_choose(i)
					return true
			_pick_choose(_pick_sel)       # 点在别处 = 确认现在选中的那个
			return true
		is_confirm = true
	if is_confirm:
		return confirm()
	return false


# ======================================================================= 结束卡
## hint：过 3.5 秒在下面淡出一行小字（全剧终：「按任意键回到标题」，和 level_forest 结束卡 3 秒后才收按键对上）
func end_card(main_text: String, sub_text: String, parent: Node, hint := "") -> void:
	_end = Control.new()
	_end.set_anchors_preset(Control.PRESET_FULL_RECT)
	_end.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_end.theme = UITheme.get_theme()
	_end.modulate.a = 0.0
	var l := Label.new()
	l.text = main_text
	l.add_theme_font_size_override("font_size", 28)
	l.add_theme_color_override("font_color", Color("#b9cdc1"))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.size = Vector2(480, 32)
	l.position = Vector2(0, 112)
	_end.add_child(l)
	var s := Label.new()
	s.text = sub_text
	s.add_theme_font_size_override("font_size", 14)
	s.add_theme_color_override("font_color", Color("#6f877b"))
	s.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	s.size = Vector2(480, 16)
	s.position = Vector2(0, 150)
	_end.add_child(s)
	if hint != "":
		var h := Label.new()
		h.text = hint
		h.add_theme_font_size_override("font_size", 14)
		h.add_theme_color_override("font_color", Color("#4f6359"))
		h.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		h.size = Vector2(480, 16)
		h.position = Vector2(0, 236)
		h.modulate.a = 0.0
		_end.add_child(h)
		var ht := create_tween()
		ht.tween_interval(3.5)
		ht.tween_property(h, "modulate:a", 1.0, 1.5).set_trans(Tween.TRANS_SINE)
	parent.add_child(_end)
	create_tween().tween_property(_end, "modulate:a", 1.0, 2.0).set_trans(Tween.TRANS_SINE)


func _process(delta: float) -> void:
	_t += delta
	_hero_tick(delta)
	if _open and _hero_on:
		_age += delta
		if auto_delay >= 0.0 and _age >= auto_delay + (_hero_len if auto_delay >= 1.0 else 0.0):      # 自动播放：等他把这句念完再翻（快进式的自测不等）
			if _typing:
				confirm()
			confirm()
	elif _open:
		_age += delta
		if _typing:
			_chars += _cps * delta
			var total := _text.get_total_character_count()
			_text.visible_characters = mini(int(_chars), total)
			_voice_tick(_text.visible_characters)
			if _text.visible_characters >= total:
				_typing = false
				_text.visible_characters = -1
		_more.visible = _box.visible and not _typing and fmod(_t, 1.0) < 0.6
		if auto_delay >= 0.0 and _age >= auto_delay:
			if _typing:
				confirm()
			confirm()
		if _box.visible:
			_place_box()
	elif _murmur_t > 0.0:
		# 自言自语：打字、停一会儿、自己淡掉
		_murmur_t -= delta
		_chars += _cps * delta
		_text.visible_characters = mini(int(_chars), _text.get_total_character_count())
		_voice_tick(_text.visible_characters)
		if _box.visible:
			_place_box()
		_box.modulate.a = clampf(_murmur_t / 0.5, 0.0, 1.0)
		if _murmur_t <= 0.0:
			close_box()
	if _narr_t > 0.0:
		_narr_t -= delta
		if _narr_t <= 0.6:
			_narr.modulate.a = maxf(0.0, _narr_t / 0.6)
	if _pick_on:
		_update_pick(delta)
	if _menu_kind != "":
		_menu_age += delta
		if _menu_auto >= 0 and auto_delay >= 0.0 and not _menu_done:
			if _menu_age > 0.4:
				_menu_set(clampi(_menu_auto, 0, _menu_opts.size() - 1))
			if _menu_age > 0.8:
				_menu_choose(clampi(_menu_auto, 0, _menu_opts.size() - 1))
		if _menu_kind == "items" and not _menu_items.is_empty():
			# 选中的那格图标上下浮 1 像素
			for i in _menu_items.size():
				var p: Control = _menu_items[i]
				if p.get_child_count() > 0 and p.get_child(0) is TextureRect:
					(p.get_child(0) as Control).position.y = -1.0 if (i == _menu_sel and fmod(_t, 0.8) < 0.4) else 0.0
