extends Node2D
## 车里的乘客，2026-12-30 换到新车厢。去或离开法务街的车上是作者画的兜帽律师（art/home_train/passengers.png，形状一格没改，读成档位重新打光）；
## 别的车上是站台那几位动物。装箱在 tools/oscar_car/bake.py，谁坐哪张椅子也写在那里，游戏读 car.json。
## 车往哪边开，人就往反方向仰，刹车时往前冲（outside.gd 的 pull，照加速度算），最快那段细细地抖（shake）；晃的先后也跟着反。车停着的时候都慢慢停下来，不会一直晃。
const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
## 倒的时候整行挪：[从图的第几行起, 挪几格]，头肩挪得多，坐着的地方和脚不动。
const BENDS := [[0, 2], [34, 1], [56, 0]]
const BEAT := "0000000000001111111111110000000000000111111111111000000222222222222222000000011111111111000000000003333333330000000111111111100000000222222222"
## 拄杖那位打瞌睡：头往前掉几格
const NOD := [0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 3, 1, 0, 0]

var lawyers := false
var clock := 0.0                     # 晃的钟，跟着车速走
var time := 0.0
var crew := 0
var way := 1
var pull := 0.0
var shake := 0.0
var _car := {}
var _mine := {}
var _tex: Texture2D


func setup(from: String, to: String, car: Dictionary) -> void:
	lawyers = from == "law" or to == "law"
	crew = 0 if from == "central" else 1
	_car = car
	_mine = car["law" if lawyers else "zoo"]
	_tex = FARE.art("car/" + ("folk_law" if lawyers else "folk_zoo"))


## 空着的地方，给主角坐：人该坐在的 x。靠窗那张长椅一直是空的。
func free_seats() -> Array:
	return _car.bench


## 地上的影子：[中点, 半宽]。
func shadows() -> Array:
	var out := []
	for one: Dictionary in _mine.people:
		if int(one.crew) == (0 if lawyers else crew):
			out.append([one.at[0] + one.cell[2] * 0.5, 22.0])
	return out


## 晃到第几格（共 16 格）。
func frame() -> int:
	return posmod(way * int(clock * 10.0), 16)


func step(delta: float, speed: float) -> void:
	time += delta
	clock += delta * (0.12 + 0.88 * speed) if speed > 0.02 else 0.0
	queue_redraw()


## 挪几格：most 是最多的那行。倒得轻时只挪一半。
static func lean(most: int, force: float) -> int:
	return int(roundf(most * clampf(force, -1.0, 1.0)))


## 各人抖得不一样，有人坐得稳。先后也错开，不会一车人一起跳
func _loose(one: Dictionary) -> float:
	return 0.35 + 0.25 * sin(one.at[0] * 1.7 + time * 3.1)


func _draw() -> void:
	paint(self)


## 玻璃里的映像也用它画，所以写成画到哪个节点上都行。
func paint(on: Node2D) -> void:
	on.draw_texture_rect_region(_tex, Rect2(0, 128, _car.w, 104), Rect2(0, _mine.back, _car.w, 104))
	for one: Dictionary in _mine.people:
		if int(one.crew) != (0 if lawyers else crew):
			continue
		var cell := Rect2(one.cell[0], one.cell[1], one.cell[2], one.cell[3])
		if lawyers:
			cell.position.x += frame() * cell.size.x
			if one.nod > 1:
				cell.position.y += NOD[int(time * 4.0) % NOD.size()] * cell.size.y
		else:
			cell.position.x += BEAT[int(time * 10.0 + one.at[0]) % BEAT.length()].to_int() * cell.size.x
		for i in BENDS.size():
			var top: float = BENDS[i][0]
			var tall: float = (BENDS[i + 1][0] if i + 1 < BENDS.size() else cell.size.y) - top
			on.draw_texture_rect_region(_tex, Rect2(one.at[0] + lean(BENDS[i][1], pull + shake * _loose(one)), one.at[1] + top, cell.size.x, tall), Rect2(cell.position + Vector2(0, top), Vector2(cell.size.x, tall)))
	if lawyers:                                                   # 报纸，隔几秒翻一页
		var p: Array = _mine.paper
		var page := fposmod(time * 0.9, 4.2)
		var f := 1 + int(page * 8.0) if page < 1.0 else 0
		on.draw_texture_rect_region(_tex, Rect2(p[0] + lean(1, pull + shake * 0.5), p[1], p[4], p[5]), Rect2(p[2] + f * p[4], p[3], p[4], p[5]))
	on.draw_texture_rect_region(_tex, Rect2(0, 128, _car.w, 104), Rect2(0, _mine.front, _car.w, 104))
