#!/usr/bin/env python3
"""屏保只打包用得到的东西（2026-12-24）。
从 scenes/screensaver.tscn 和 scripts/screensaver.gd 的 SCENES 出发，顺着文件里写的 res:// 路径和类名一路找下去
（场景、脚本、shader、图、json）；路径里带 % 的（运行时拼出来的）就把那个文件夹整个算上。不带声音。
把结果写进 export_presets.cfg 里「Windows 屏保」那个预设的 export_files。屏保里加了新场景以后重跑一遍：
    python3 tools/screensaver_export_list.py
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = (".tscn", ".gd", ".gdshader", ".tres", ".gdshaderinc")
SKIP = ("res://audio/",)


def real(p):
    return os.path.join(ROOT, p[len("res://"):])


def main():
    todo = ["res://scenes/screensaver.tscn", "res://scripts/hero.gd"]
    seen = set()
    names = {}                      # class_name -> 脚本：脚本里直接写类名的（GameSettings、Hero…）也要带上
    for f in os.listdir(os.path.join(ROOT, "scripts")):
        if f.endswith(".gd"):
            m = re.search(r"^class_name\s+(\w+)", open(os.path.join(ROOT, "scripts", f), encoding="utf-8").read(), re.M)
            if m:
                names[m.group(1)] = "res://scripts/" + f
    while todo:
        p = todo.pop()
        if p in seen or p.startswith(SKIP):
            continue
        if os.path.isdir(real(p)):
            for d, _, fs in os.walk(real(p)):
                for f in fs:
                    if not f.endswith((".import", ".uid", ".py", ".md")) and "_preview" not in d:
                        todo.append("res://" + os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/"))
            continue
        if not os.path.isfile(real(p)):
            continue
        seen.add(p)
        if not p.endswith(TEXT):
            continue
        src = open(real(p), encoding="utf-8").read()
        for m in re.findall(r'res://[^"\'\s\)\]]+', src):
            if "%" in m:
                m = m[:m.index("%")]
                m = m[:m.rindex("/")]
            todo.append(m.rstrip("/"))
        if p.endswith(".gd"):
            for w in set(re.findall(r"\b[A-Z]\w+\b", src)):
                if w in names:
                    todo.append(names[w])
    files = sorted(seen)
    res = [f for f in files if not f.endswith(".json")]
    other = [f[len("res://"):] for f in files if f.endswith(".json")]
    cfg = os.path.join(ROOT, "export_presets.cfg")
    s = open(cfg, encoding="utf-8").read()
    a = s.index('name="Windows 屏保"')
    b = s.index("export_files=", a)
    e = s.index("\n", b)
    s = s[:b] + "export_files=PackedStringArray(%s)" % ", ".join('"%s"' % f for f in res) + s[e:]
    b = s.index("include_filter=", a)
    e = s.index("\n", b)
    s = s[:b] + 'include_filter="%s"' % ", ".join(other) + s[e:]
    open(cfg, "w", encoding="utf-8").write(s)
    size = sum(os.path.getsize(real(f)) for f in files)
    print("%d 个文件，原文件一共 %.1f MB" % (len(files), size / 1e6))


if __name__ == "__main__":
    main()
