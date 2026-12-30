extends RefCounted
## 奥斯卡星地铁的站名、票价、车票和钱。2026-12-29。
## 站台现在是试乘：不读、不写正篇的存档和钱包。钱是一笔演示余额，关掉游戏就没了。
## 以后接真钱包，只改 money() 和 pay() 这两个函数，别处都不碰钱。
## 用的时候：const FARE := preload("res://planets/scripts/oscar_metro/fare.gd")
## 坐车入口：FARE.ride(self, "central", "law")。站名只有 central / visit / law / terminal 四个。

const TRAIN := "res://planets/scenes/oscar_metro.tscn"
const SCENES := {
	"central": "res://planets/scenes/oscar_central.tscn",
	"visit": "res://planets/scenes/oscar_visit.tscn",
	"law": "res://planets/scenes/oscar_law.tscn",
	"terminal": "res://planets/scenes/oscar_terminal_platform.tscn",
}
const NAMES := {
	"terminal": ["Star Terminal", "折跃站", "Terminal stellaire"],
	"central": ["Financial Street", "金融街", "Rue de la Finance"],
	"visit": ["Visiting Hall", "探监区", "Parloir"],
	"law": ["Law Street", "法务街", "Rue des Avocats"],
}
## docs/奥斯卡总站.md 的试价表，双向一个价。
const PRICES := {
	"central-terminal": 30, "law-terminal": 40, "terminal-visit": 100,
	"central-law": 90, "central-visit": 100, "law-visit": 100,
}
const DEMO_MONEY := 300

static var _demo := DEMO_MONEY
## 手里的票：{from, to, price, owed}，没票是空的。
static var ticket := {}
## 正在坐的这一程：{from, to, trial}。车厢场景开场读走。
static var trip := {}


const ART := "res://planets/art/oscar/metro/"


## 刚画出来、还没导入的图也能看。
static func art(name: String) -> Texture2D:
	var path := ART + name + ".png"
	if ResourceLoader.exists(path):
		return load(path) as Texture2D
	return ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(path)))


static func sound(name: String) -> AudioStream:
	var path := ART + "sfx/" + name + ".wav"
	return load(path) if ResourceLoader.exists(path) else null


static func stop_name(id: String) -> String:
	return I18n.row_text(NAMES[id])


static func open_stop(id: String) -> bool:
	return SCENES.has(id)


static func price(from: String, to: String) -> int:
	var pair := [from, to]
	pair.sort()
	return PRICES.get("-".join(pair), 0)


## 中文写「元」，英文法文只写数，和镇上的店一样。
static func cash(n: int) -> String:
	return ("%d 元" if I18n.lang == "zh" else "%d") % n


static func money() -> int:
	return _demo


## 唯一扣钱的地方。amount 是负数就是退钱。不够就不扣，返回 false；owe = true 时先欠着，余额变成负的。
static func pay(amount: int, owe := false) -> bool:
	if amount > _demo and not owe:
		return false
	_demo -= amount
	return true


## 换一张要补多少（手里那张没用过的票原价抵掉）。
static func due(from: String, to: String) -> int:
	return price(from, to) - int(ticket.get("price", 0))


static func buy(from: String, to: String, owe := false) -> bool:
	if not open_stop(to) or from == to or not pay(due(from, to), owe):
		return false
	ticket = {"from": from, "to": to, "price": price(from, to), "owed": owe}
	return true


## 在这一站能用的票要去哪，没有就是空的。
static func ticket_to(from: String) -> String:
	return str(ticket.get("to", "")) if ticket.get("from", "") == from else ""


## 上车时用掉。
static func punch(from: String) -> String:
	var to := ticket_to(from)
	if to != "":
		ticket = {}
	return to


## 从一站坐到另一站。换场景成功返回 true；失败时什么都不变。
static func ride(at: Node, from: String, to: String, trial := false) -> bool:
	if from == to or not SCENES.has(from) or not SCENES.has(to):
		return false
	trip = {"from": from, "to": to, "trial": trial}
	if at.get_tree().change_scene_to_file(TRAIN) == OK:
		return true
	trip = {}
	return false
