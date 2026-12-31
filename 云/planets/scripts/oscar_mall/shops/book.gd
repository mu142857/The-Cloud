extends RefCounted
## 金融街九家店的台词、价钱、牌子上的字，都在 data/oscar_mall_shops.json（tools/oscar_shops/book.py 出的，改字改那边的表）。
## 每句三个依次是 中、英、法。用的时候：const BOOK := preload("res://planets/scripts/oscar_mall/shops/book.gd")
const DATA := "res://planets/data/oscar_mall_shops.json"
const ART := "res://planets/art/oscar/shops/"
const BAG := "res://planets/art/oscar/bag/"
const LANGS := ["zh", "en", "fr"]
const CLOSERS := "，。？！、…」”：；"

static var _all := {}
static var _pics := {}


static func all() -> Dictionary:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return _all


static func shop(id: String) -> Dictionary:
	return all().shops[id]


static func thing(id: String) -> Dictionary:
	return all().things[id]


## 这套字里弯引号和省略号有一个汉字那么宽，英文、法文里换成直的。
static func line(row: Array) -> String:
	var i := maxi(0, LANGS.find(I18n.lang))
	var s := str(row[i])
	return s if i == 0 else s.replace("’", "'").replace("“", "\"").replace("”", "\"").replace("…", "...")


static func word(id: String) -> String:
	return line(all().words[id])


static func cash(n: int) -> String:
	var s := str(absi(n))
	var i := s.length() - 3
	while i > 0:
		s = s.insert(i, ",")
		i -= 3
	return ("-" if n < 0 else "") + s


## 刚画出来、还没导入的图也能看。
static func pic(path: String) -> Texture2D:
	if not _pics.has(path):
		_pics[path] = load(path) if ResourceLoader.exists(path) else ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(path)))
	return _pics[path]


static func wide(s: String, size := 14) -> float:
	return ceilf(UITheme.font().get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x)


## 折行。折成几行定了以后，把宽收到刚好还是这么多行：不让最后剩一两个字单独一行。
static func fold(s: String, w: float) -> PackedStringArray:
	var out := _lines(s, w)
	while out.size() > 1 and w > 24.0:
		var next := _lines(s, w - 2.0)
		if next.size() != out.size() or widest(next) > w - 2.0:
			break
		out = next
		w -= 2.0
	return out


static func widest(rows: PackedStringArray) -> float:
	var w := 0.0
	for r in rows:
		w = maxf(w, wide(r))
	return w


## 标点不放行首；西文按词。
static func _lines(s: String, w: float) -> PackedStringArray:
	var bits := PackedStringArray()
	if UITheme.has_han(s):
		var was_latin := false
		for ch in s:
			var latin := ch.unicode_at(0) < 0x2e80 and ch != " " and ch not in "“”’…—"
			if not bits.is_empty() and (ch == " " or ch in CLOSERS or latin and was_latin):
				bits[-1] += ch
			else:
				bits.append(ch)
			was_latin = latin
	else:
		for one in s.split(" ", false):
			bits.append(one + " ")
	var out := PackedStringArray([""])
	for b in bits:
		if out[-1] != "" and wide((out[-1] + b).strip_edges(false)) > w:
			out.append("")
		out[-1] += b
	for i in out.size():
		out[i] = out[i].strip_edges(false)
	return out
