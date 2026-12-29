"""大喝水的滤网左耳。第一排翻起的铜环，第二排是管箍和被抽出来的销钉。"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / "AI Oscar"))
from oscarkit.canvas import Canvas

dst = ROOT / "planets/art/newlook/drinker/滤网扣.png"
assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT / "art/手改清单.json").read_text())["files"]
c = Canvas(100, 32)
ink = dict(k="291616", d="4d271e", b="88422a", r="c06432", a="f19942",
           y="ffca69", h="fff2b4", s="6b4031", m="996049", t="cb9363")


def paint(col, row, x, y, lines):
    for j, line in enumerate(lines):
        for i, v in enumerate(line):
            if v != ".":
                px, py = col * 20 + x + i, row * 16 + y + j
                c.rect(px, py, px, py, ink[v])


# 轴心 (14,13)，卧倒时贴着过滤网，竖起来时最亮的地方是左肩。
paint(0, 0, 4, 10, [
    "..mmttss...",
    ".tsddkksms.",
    "mbd.sss.dsd",
    "dkbmmmmbddk",
    ".kkkkkkkkk.",
])
paint(1, 0, 2, 7, [
    "...ayaatb....",
    ".aarkkkbrb...",
    "yrd.....krb..",
    "rd.......dbd.",
    "bb.......krd.",
    ".brraaaarrbb.",
    "..dkbbbbdddk.",
    "....kkkkkkk..",
])
paint(2, 0, 1, 4, [
    ".....yhya.....",
    "...yhyrrark...",
    "..yaa...kark..",
    ".yrk.....kak..",
    "hrd......krb..",
    "yb.......kak..",
    "rbk.....krak..",
    "krak...kaabd..",
    ".bayaayyaabb..",
    "..dbbrrrbdkk..",
    "....kkkkkk....",
])
paint(3, 0, 4, 0, [
    "....hhyya...",
    "..yhyrrrak..",
    ".hyb....kak.",
    ".ya......rbk",
    "hak......krk",
    "yrk......krk",
    "arb......kak",
    "krb......yrk",
    ".bya....yak.",
    "..byaaaaar..",
    "...dbryabk..",
    ".....rayak..",
    "......kbab..",
    ".......kkdd.",
])
for i in range(4):
    paint(i, 0, 12, 11, ["..ts.", ".ahab", "srrdk", ".bdkk", "..k.."])
    paint(i, 1, 0, 4, [
        "..mttttttttmmssssd..",
        ".tbsbssdddddddddddk.",
        "mdkkkkkkkkkkkkkkkkdk",
        "sdkkdkkkdkdkdkkdkddk",
        "dsddkkkdkkdkkkdkkdkk",
        ".bkksddddddddddkkdk.",
        "..dkksbbbsbsddkkk...",
        "....kkkkkkkkkkk.....",
    ])
    for j in range(i, 3):
        paint(i, 1, 3 + 5*j, 5, [".ya.", "ahab", "arbd", ".dk."])
paint(4, 1, 3, 5, [".ya.", "ahab", "arbd", ".dk.", ".rb.", ".bd.", ".dk."])
c.save(dst)
