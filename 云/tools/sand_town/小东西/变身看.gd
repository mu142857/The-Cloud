extends SceneTree
## 拿真的变身算法把每件小东西变一遍。变身看.py 调它：每件一行 = 原图、变好的样子、中间三步
const M := preload("res://octo_mimic.gd")
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var sheet := Image.load_from_file(a[0]); sheet.convert(Image.FORMAT_RGBA8)
	var o: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a[1]))
	var fs := Vector2i(int(o.frame[0]), int(o.frame[1])); var k := int((o.anims.curl.frames as Array)[-1]); var n := sheet.get_width() / fs.x
	var ball := Image.create_empty(M.CW, M.CH, false, Image.FORMAT_RGBA8)
	ball.blit_rect(sheet, Rect2i(Vector2i(k % n, k / n) * fs, fs), Vector2i(M.FX - int(o.anchor[0]), M.FY - int(o.anchor[1])))
	var files := a.slice(3)
	var out := Image.create_empty(M.CW * 5, M.CH * files.size(), false, Image.FORMAT_RGBA8)
	for i in files.size():
		var im := Image.load_from_file(files[i]); im.convert(Image.FORMAT_RGBA8); im = im.get_region(im.get_used_rect())
		var raw := im.get_size(); var t: Image = M._on_canvas(M.resize(im.duplicate())); var st: Array = M.morph(ball, t, 100 + i * 37)
		var u := t.get_used_rect().size; var e: Vector2i = M.eye_spot(t, 11, 4)
		out.blit_rect(im, Rect2i(Vector2i.ZERO, raw), Vector2i(M.FX - raw.x / 2, M.CH * i + M.FY + 1 - raw.y))
		for j in 4: out.blit_rect([t, st[1], st[2], st[3]][j], Rect2i(0, 0, M.CW, M.CH), Vector2i(M.CW * (j + 1), M.CH * i))
		print("件 ", files[i].get_file().get_basename(), " 原 ", raw, " 变成 ", u, " 眼睛 ", "两只" if e.x >= 0 else ("一只" if M.eye_spot(t, 4, 4).x >= 0 else "放不下"))
	out.save_png(a[2]); quit()
