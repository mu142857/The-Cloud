extends Node2D
## 脚边盖住触手尖的草和碎瓦：art/areas/<块>/feet.png，和这一块一样大，画在玩家前面，不跟着视差动。没有这张图的块什么也不做。
## 走到哪块读哪块（后台读），只留脚下这块和左右挨着的。look_octo.gd 建，挂在区域上，换区域跟着一起没了。

const NEAR := 400.0                     # 离块多近开始读
var area: Node2D
var _on := {}                           # 块名 → Sprite2D；还在读的是 null

func tick(feet: Vector2) -> void:
	for b in area.book.get("blocks", []):
		var near: bool = (b.rect as Rect2).grow(NEAR).has_point(feet)
		var path := "%sfeet.png" % b.dir
		if area.stream: path = area.stream.look(path)
		if near and not _on.has(b.id):
			if not ResourceLoader.exists(path): continue
			_on[b.id] = null
			ResourceLoader.load_threaded_request(path)
		elif near and _on[b.id] == null:
			if ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
			var s := Sprite2D.new()
			s.texture = ResourceLoader.load_threaded_get(path)
			s.centered = false
			s.position = b.rect.position
			add_child(s)
			_on[b.id] = s
		elif not near and _on.get(b.id) != null:
			_on[b.id].queue_free()
			_on.erase(b.id)
