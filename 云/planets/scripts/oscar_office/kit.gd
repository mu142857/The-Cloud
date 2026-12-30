extends RefCounted
## 见习律师事务所的图、尺寸和声音。图和 office.json 都由 tools/oscar_office_export.py 写出来，位置别在脚本里另写一份。
## 用的时候：const KIT := preload("res://planets/scripts/oscar_office/kit.gd")

const ART := "res://planets/art/oscar/office/"

static var _data := {}
static var _art := {}


static func data() -> Dictionary:
	if _data.is_empty():
		var read: Variant = JSON.parse_string(FileAccess.get_file_as_string(ART + "office.json"))
		_data = read if read is Dictionary else {}
	return _data


## 刚画出来、还没导入的图也能看。
static func art(name: String) -> Texture2D:
	if not _art.has(name):
		var path := ART + name + ".png"
		if ResourceLoader.exists(path):
			_art[name] = load(path)
		else:
			_art[name] = ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(path)))
	return _art[name]


## 先找这间屋子自己的声音，没有就用全游戏共用的。都没有返回 null，不出声。
static func sound(name: String) -> AudioStream:
	for path: String in [ART + "sfx/" + name + ".wav", "res://audio/sfx/" + name + ".wav"]:
		if ResourceLoader.exists(path):
			return load(path)
	return null


## 一张排好格子的图里第 i 格。
static func cell(info: Dictionary, i: int) -> Rect2:
	var w := int(info.cell[0])
	var h := int(info.cell[1])
	var cols := int(info.cols)
	return Rect2(i % cols * w, i / cols * h, w, h)


static func at(info: Dictionary) -> Vector2:
	return Vector2(info.at[0], info.at[1])


static func sprite(name: String, info := {}, where := Vector2.INF) -> Sprite2D:
	var s := Sprite2D.new()
	s.centered = false
	s.texture = art(name)
	if info.has("cell"):
		s.region_enabled = true
		s.region_rect = cell(info, 0)
	if where != Vector2.INF:
		s.position = where
	elif info.get("at") is Array and not (info.at[0] is Array):
		s.position = at(info)
	return s
