extends RefCounted
## 律师袍，2026-12-30：招过没有、有没有袍子、穿没穿。整个奥斯卡星问的都是这里，用的时候：
##   const ROBE := preload("res://planets/scripts/oscar_robe.gd")
## 存在正篇存档里 "oscar" 这一个键下面，别的键一个不动；老存档没有这个键，就当没招过。
## 命令行：--robe 直接有袍子、穿着；--hire 当成没招过，再演一遍。带这两个和自测都不碰存档。
const SAVE := preload("res://planets/scripts/save.gd")
const ART := "res://planets/art/oscar/robe/"
## 兜帽哪一款，要换只改这一个字母："C" 戴上兜帽、摘掉礼帽；"B" 兜帽放在背后、礼帽照戴。两种图都在 ART 里，tools/oscar_robe.py 出的。
const HOOD := "C"

static var hired := false             # 招聘那段演完了
static var owned := false             # 有袍子
static var worn := false              # 穿着
static var _awake := false
static var _dry := false              # 只活在这次开游戏里，不读不写
static var _art := {}


## 第一次用到的时候从存档里读一遍。
static func wake() -> void:
	if _awake:
		return
	_awake = true
	for arg in OS.get_cmdline_user_args():
		var name := arg.get_slice("=", 0)
		if name in ["--robe", "--hire"] or name.ends_with("test") or name.begins_with("--probe"):
			_dry = true
		if name == "--robe":
			hired = true
			owned = true
			worn = true
	if _dry:
		return
	var mine: Variant = SAVE.read().get("oscar")
	if mine is Dictionary:
		hired = bool(mine.get("hired", false))
		owned = bool(mine.get("robe", false))
		worn = owned and bool(mine.get("worn", false))


## 写之前重新读一遍，oscar 下面别人加的东西也留着。
static func keep() -> void:
	if _dry:
		return
	var had: Variant = SAVE.read().get("oscar")
	var mine: Dictionary = had if had is Dictionary else {}
	mine.merge({"hired": hired, "robe": owned, "worn": worn}, true)
	if not SAVE.write({"oscar": mine}):
		push_warning("律师袍没存上")


static func wear(on: bool) -> void:
	if not owned or worn == on:
		return
	worn = on
	keep()


## robe（和 hero.png 一样排）、robe_sit（坐着的，下摆长一截）、robe_small（走路那一行）、robe_ball（团起来）。没导入的图也能看。
static func art(name: String) -> Texture2D:
	if not _art.has(name):
		var path := ART + name + "_" + HOOD + ".png"
		_art[name] = load(path) if ResourceLoader.exists(path) else ImageTexture.create_from_image(Image.load_from_file(ProjectSettings.globalize_path(path)))
	return _art[name]
