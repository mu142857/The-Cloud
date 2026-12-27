extends RefCounted
## 存档：opened 打通了哪些路；economy 包、钱、谁的摊子上少了什么（economy.gd 的 to_save）；kept 地上捡过什么（main.gd 的 KEPT）。写档只走 main.save_game()。以后加东西就在这份 json 里加一个键，别的键原样留着，旧档不用换。
## 写的时候先写到旁边再换名字，写到一半断电也不会把旧的弄坏。

const FILE := "user://the_cloud_save.json"
const VERSION := 1

## 读不出来、坏了、是更新的版本写的，都当没有
static func read(path := FILE) -> Dictionary:
	# 旧版应用名是「云 Steam」。新档优先，原档原地保留，第一次存盘时写到「云」。
	if not FileAccess.file_exists(path) and path in [FILE, "user://sand_west_v2.json"]:
		path = OS.get_user_data_dir().get_base_dir().path_join("云 Steam").path_join(path.get_file())
	if not FileAccess.file_exists(path): return {}
	var j := JSON.new()
	if j.parse(FileAccess.get_file_as_string(path)) != OK or not j.data is Dictionary: return {}
	return j.data if int(j.data.get("version", 0)) <= VERSION else {}

## 只换 part 里有的键
static func write(part: Dictionary, path := FILE) -> bool:
	if FileAccess.file_exists(path):
		var j := JSON.new()
		var good: bool = j.parse(FileAccess.get_file_as_string(path)) == OK and j.data is Dictionary
		if good and int(j.data.get("version", 0)) > VERSION: return false          # 新版本的档，旧版本不去碰
		if not good: DirAccess.rename_absolute(path, path + ".坏的")               # 坏档留着，不直接盖掉
	var all := read(path)
	all.merge(part, true)
	all["version"] = VERSION
	var f := FileAccess.open(path + ".tmp", FileAccess.WRITE)
	if f == null: return false
	f.store_string(JSON.stringify(all, " "))
	f.close()
	return DirAccess.rename_absolute(path + ".tmp", path) == OK
