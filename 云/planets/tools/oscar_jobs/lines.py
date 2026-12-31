"""把 docs/奥斯卡商业城/打工台词.md 抄进 planets/data/oscar_mall_jobs.json：python -B -m oscar_jobs.lines（在 planets/tools 里跑）。
作者只改 md。每单谁来、几块肉、给多少钱这些数在下面，不在 md 里。"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
MD, OUT = ROOT / "docs/奥斯卡商业城/打工台词.md", ROOT / "planets/data/oscar_mall_jobs.json"

BOSS = {"第一单开头": "open", "剩 6 块以上": "many", "剩 3～5 块": "some", "剩 2 块": "two", "剩 1 块": "one", "掉光了": "none", "没抖够就端出去": "table"}
HERON = {"第一单开头，小声": "open", "每次有人举牌之后": "ask", "对方买下": "sold", "举过了头，小声": "back"}
WHO = {"兔子女仆": "hare", "犀牛保安": "rhino", "企鹅跑腿": "penguin", "蜗牛会计": "snail", "猫头鹰": "owl", "蜈蚣": "centipede", "山羊": "goat", "鸭子": "duck", "蜥蜴": "lizard", "蛤蟆": "toad", "长颈鹿": "giraffe", "蜗牛": "snail"}
LOTS = {"大奥斯卡用过的牙签": "toothpick", "一只空箱子": "box", "奥斯卡坐过的椅子": "chair", "奥斯卡亲手写的欠条": "note"}

RULES = {
    "canteen": {"orders": [{"who": "hare", "meat": 5}, {"who": "rhino", "meat": 7}, {"who": "penguin", "meat": 8}, {"who": "snail", "meat": 9}], "pay": [85, 70, 50, 35, 25, 15]},   # 碗里 0、1、2、3、4、5 块以上各给多少
    "shoes": {"orders": ["owl", "centipede", "goat", "lizard"], "pay": 75},                                                                            # 按位算，几只脚都一个价
    "auction": {"orders": [{"who": "toad", "lot": "toothpick", "start": 900, "stay": [5, 5]}, {"who": "giraffe", "lot": "box", "start": 1200, "stay": [3, 6]}, {"who": "owl", "lot": "chair", "start": 1000, "stay": [3, 6]}, {"who": "snail", "lot": "note", "start": 1500, "stay": [3, 6]}], "share": 2},   # share 提成是成交价的百分之几；start 起拍价；stay 买家最少、最多跟几回
}


def three(cells): return dict(zip(("zh", "en", "fr"), (c.strip() for c in cells)))


def rows(text):
    for line in text.splitlines():
        if line.startswith("|") and not re.match(r"^\|[-\s|]+\|?$", line): yield [c.strip() for c in line.strip().strip("|").split("|")]


def key(table, label): return next((v for k, v in table.items() if label.startswith(k)), None)


def part(text, head):
    m = re.search(rf"^#+ {re.escape(head)}.*?$(.*?)(?=^#|\Z)", text, re.S | re.M); assert m, head; return m[1]


def main():
    text = MD.read_text("utf8"); one, two, three_ = [text[text.index(a):(text.index(b) if b else None)] for a, b in (("## 一、", "## 二、"), ("## 二、", "## 三、"), ("## 三、", None))]
    tips = lambda s: [three(g) for g in zip(*[iter(re.findall(r"`([^`]+)`", next(l for l in s.splitlines() if l.startswith("提示"))))] * 3)]
    talk = lambda s, names: {key(WHO, r[0]): {n: three(c.split("<br>")) for n, c in zip(names, r[1:]) if "<br>" in c} for r in list(rows(s))[1:]}
    a, b, c = tips(one), tips(two), tips(three_)
    out = {"_": "tools/oscar_jobs/lines.py 从 docs/奥斯卡商业城/打工台词.md 抄来的，别手改",
           "leave": {"zh": "离开", "en": "Leave", "fr": "Partir"},
           "canteen": {**RULES["canteen"], "tip": {"shake": a[0], "serve": a[1]}, "boss": {BOSS[r[0]]: three(r[1:]) for r in list(rows(part(one, "经理")))[1:]}, "who": talk(part(one, "来打饭的人"), ("hello", "meat", "soup"))},
           "shoes": {**RULES["shoes"], "tip": {"rub": b[0]}, "who": talk(two, ("hello", "half", "done"))},
           "auction": {**RULES["auction"], "tip": {"bid": c[0]}, "heron": {HERON[r[0]]: three(r[1:]) for r in list(rows(part(three_, "拍卖师")))[1:]}, "lot": {key(LOTS, r[0]): three(r) for r in list(rows(part(three_, "拍品")))[1:]},
                       "who": {key(WHO, r[0]): {"won": three(r[2].split("<br>"))} for r in list(rows(part(three_, "买家")))[1:]}}}
    def look(o, at=""):
        if isinstance(o, dict):
            assert None not in o, at
            if "zh" in o: assert set(o) == {"zh", "en", "fr"} and all(o.values()), (at, o)
            else: [look(v, f"{at}/{k}") for k, v in o.items()]
    look(out); OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", "utf8"); print(OUT.name, "写好了")


if __name__ == "__main__": main()
