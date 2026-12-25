"""踩上去会动的东西（scripts/hang.gd 画）从原图里拆走以后，剩下的那张在 云/art/sand_town/踩上去会动/<区>/抠好的/ 里，路径和原图在 art/sand_town/ 底下的一样。
newlook_art.py 拷图、hang_town.py 看图时都从这儿问。零件（件.json）没拷进游戏的区照旧用原图，不然梯子会凭空不见。集市的不在这儿，在 jishi_art.py。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT.parent / "云/art/sand_town"
REGIONS = ("暗渠", "陶瓦镇", "屋里")
HOME = {"茶铺_gang": ("sand_qu_s2", "gang"), "mian": ("sand_huaishu", "mian"),
        **{h: (b, h) for b, h in (("sand_huaishu", "pi"), ("sand_huaishu", "yan"), ("sand_huaishu", "piao"), ("sand_huaishu", "bank"), ("sand_zhenxi", "che"), ("sand_ji_s2", "bu"), ("sand_ji_s3", "gu"), ("sand_ji_s3", "zhan"), ("sand_ji_s4", "liang2"), ("sand_ji_x4", "cha"), ("sand_qu_x2", "tao"),
           ("sand_huaishu", "gang"), ("sand_huaishu", "liang"), ("sand_huaishu", "tuo"), ("sand_huaishu", "shu"), ("sand_yaopo", "pu"), ("sand_yaopo", "peng"), ("sand_ji_s2", "tang"), ("sand_ji_s3", "guan"), ("sand_ji_s4", "cai"), ("sand_ji_x2", "xin"), ("sand_ji_x3", "bie"), ("sand_qu_s3", "xie"))},
        "药铺_yao": ("sand_ji_x3", "yao")}      # 房子的文件夹 → 在哪一块、叫什么


WHOLE = ("sand_qu_x3", "sand_yaopo", "sand_zhenxi", "sand_ji_x5", "sand_qu_x1", "sand_ji_x2")      # 渠底土_x3 和 sand_qu_x3 要一起换
FOOT = ("两种地二", "两种地", "漏拍空土", "路面打散", "大台阶底下", "脚边石头")      # 都是照游戏里那张接着改的（sand-land）：同一块两个夹里都有，前头的画在后头的上面
BACK = set()      # 打回了的 (夹, 块)，当它没有；审过了从这儿去掉
WAIT = ROOT / "tools/先不换"      # 云/ 里换掉了、还没审过的：这儿存着审过的那版，路径一样。审过了把那张删掉


# 后来在原图上又加了几笔、另存一张的：装的时候用后头这张，原图不盖（那几个加笔的脚本都从原图起，盖了再跑会叠两遍）
LATER = {**{k: f"远景层次/厚度/{v}.png" for k, v in {"背景/逆光/远坡.png": "远坡", "逆光/标杆_镇里/_层/后二.png": "镇_后二", "背景/逆光/远山.png": "远山", "背景/天/接集市/远山_集.png": "远山_集",
             "远景层次/路东.png": "路东"}.items()},      # 远处补了厚度（sand-far）
         **{k: f"远景层次/走片/{k.split('/')[-1]}" for k in ("背景/逆光/沙尘.png", "逆光/陶瓦镇/sand_ganji/背景/沙尘_没有小集市.png", "逆光/集市/背景/远坡_集.png", "逆光/集市/背景/近坡_集.png", "逆光/陶瓦镇/sand_ganji/背景/近坡_东.png")},      # 远景走片（sand-far）：从头走到尾看出来的几处。两张坡是在补了厚度的那版上改的
         "前景/重画/渠底土_x3.png": "整面土/渠底土/渠底土_x3.png",
         "前景/重画/新件/石锚.png": "傍晚走一遍/石锚.png", "前景/重画/新件/石锚_傍晚.png": "傍晚走一遍/石锚_傍晚.png",
         "背景/天/傍晚/近沙.png": "傍晚走一遍/傍晚_近沙.png", "前景/重画/新件/远镇.png": "远景层次/厚度/远镇.png", "逆光/陶瓦镇/sand_zhenxi/lower.png": "飞船抠出来/lower_没飞船.png", "前景/重画/前景_石榴.png": "前景/切边补/前景_石榴.png", "前景/重画/前景_一筐瓜.png": "前景/切边补/前景_一筐瓜.png", "前景/重画/新件/沉石.png": "前景/切边补/沉石.png", "前景/重画/凉沟/沟底/10_前景远_石头缝.png": "前景/切边补/10_前景远_石头缝.png", **{f"凉沟/沟底/{n}.png": f"凉沟/走一遍/沟30叶子/{n}.png" for n in ("10_前景远_沟底", "12_前景近_沟底")}, **{f"凉沟/远景/{n}.png": f"凉沟/走一遍/{n}.png" for n in ("2_远崖", "3_中崖", "4_近崖")}, "逆光/标杆_碎瓦坡/后二.png": "远景层次/厚度/坡_后二.png", "傍晚走一遍/后二_晚.png": "远景层次/厚度/坡_后二_晚.png", "凉沟/远景/1_亮缝.png": "远景层次/1_亮缝.png", "凉沟/傍晚/1_亮缝.png": "远景层次/1_亮缝_傍晚.png", "凉沟/沟底/外_远坡.png": "远景层次/沟外_远坡.png",
         "踩上去会动/屋里/抠好的/沙漠房子/成品/yan/室内.png": "街影/早上/瓦匠家_室内.png",
         **{f"沙漠房子/成品/{n}.png": f"沙漠房子/待审/崖里减件/{n}.png" for n in ("后层/竹架_后", "后层/通铺_后", "崖上罐架/龙窑_后")},      # 崖里减件（sand-houses），和 swing.py 里那几条是一套
         **{f"沙漠房子/成品/集市/{n}.png": f"集市街上/街上的棚子/{n}.png" for n in ("摊_陶碗_布", "摊_干果_布", "摊_桥头早饭_布", "摊_烤饼_布", "摊_花布", "头顶篷_糖铺", "头顶篷_布庄", "头顶篷_菜铺", "大篷", "摊_伞_大", "摊_伞_小")},
         **{f"沙漠房子/成品/集市/{n}.png": f"集市街上/摊子近看/{n}.png" for n in ("摊_干果_货", "摊_烤饼_货", "摊_桥头早饭_货", "摊_陶碗_货", "摊_瓜", "摊_修锁的", "摊_旧帽子", "干果筐一", "干果筐二", "烤饼的炉子", "菜铺的菜筐", "菜铺顶的筐")},
         "集市街上/布庄/摊_卖布的.png": "集市街上/摊子近看/摊_卖布的.png", "沙漠房子/成品/屋里的东西/菜铺里的筐.png": "集市街上/摊子近看/菜铺里的筐.png",      # 摊子近看（sand-far）：大小、外形没变。换了要重跑 basket_make.py、touch_street.py、shift_bake.py
         "前景/重画/补头尾/窑口.png": "最不像壁纸/第2轮/断拱.png",      # 窑口换成断拱（sand-key，sand-far 答应了），大小一样
         **{f"会动/火/{n}.png": f"会动/火/糖铺面铺重出/{n}.png" for n in ("面铺炉火", "面铺炉火_晚")},      # 面铺的火重出（sand-air 的 一天走完），窄了，大小照同夹的 件_改.json。糖铺那两张在重画，好了再加
         "踩上去会动/集市/抠好的/皮货棚.png": "集市街上/街上的棚子/皮货棚.png",      # 街上的棚子（sand-far）。皮货棚照抠好横杆的那张画的，拆集市.py 重跑也盖不掉
         "逆光/集市小件/写信层的木箱.png": "沙漠房子/待审/脚下/newlook/areas/sand_ji_x2/props/写信层的木箱.png",
         **{f"沙漠房子/成品/集市/{n}.png": f"能变的东西/{n}.png" for n in ("菜筐一", "菜筐二", "粮袋一", "粮袋二", "罐子摊的小罐", "糖铺的柴", "客栈的长凳", "头巾箱", "灯笼箱", "客栈的行李", "伞筒")},      # 能变的画得认得出（sand-things）
         **{f"逆光/集市小件/{n}.png": f"能变的东西/{n}.png" for n in ("皮货的木箱", "陶碗摊的碗架", "帽子箱", "车上掉的瓜")}}


def held(src):
    p = Path(src).resolve()
    if not p.is_relative_to(ART.resolve()): return src
    q = p.relative_to(ART.resolve())
    if (WAIT / q).exists(): return WAIT / q
    return ART / LATER[str(q)] if str(q) in LATER else src


def stone(blk, name):
    """单独立着的石头重画过（sand-land 的 单独的石头/<块>/），大小、位置没变：有就用它。sand_qu_s2 的 cliff 也在里头，是照游戏里那张改的，拿来就用，别再加工"""
    for d in FOOT:
        if (d, blk) not in BACK and (p := ART / d / blk / f"{name}.png").exists(): return held(p)      # 脚边的石头、大台阶底下的土（sand-land）：照游戏里那张改的，压在下面几样之上。那几样再改要先重跑 云/tools/sand_town/land/脚边石头.py
    if (blk, name) == ("sand_huaishu", "cliff"): return held(ART / "崖脚层次/cliff.png")      # 崖脚的土添了层次（sand-land），也是照游戏里那张改的
    if name == "main" and blk in WHOLE: return held(ART / "整面土" / blk / "main.png")      # 整面土里添了东西（sand-land），也是照游戏里那张改的
    p = ART / "单独的石头" / blk / (Path(name).name + ".png")
    return held(p) if p.exists() else None


def moved(src):
    p = Path(src).resolve()
    if not p.is_relative_to(ART.resolve()): return src
    if held(p) != p: return held(p)
    for r in REGIONS:
        q = ART / "踩上去会动" / r / "抠好的" / p.relative_to(ART.resolve())
        if q.exists() and (ROOT / "art/newlook/踩上去会动" / r / "件.json").exists(): return held(q)
    return src


def every():
    """(拆过的图, 哪一块, 在 art/newlook/areas/<块>/ 里叫什么)"""
    for r in REGIONS:
        for f in sorted((ART / "踩上去会动" / r / "抠好的").rglob("*.png")):
            q = f.relative_to(ART / "踩上去会动" / r / "抠好的").parts
            if q[0] == "沙漠房子": b, h = HOME[q[-2]]; yield f, b, f"houses/{h}/{f.stem}"
            elif "小物件" in q: yield f, "sand_huaishu", f"props/{f.stem}"
            else: yield f, "sand_huaishu" if q[1] == "槐树下" else q[2], f.stem


def stale():
    """原图后来又改过、拆过的那张没跟着重出的：游戏读的是旧拷贝，新画的进不去。装图.sh 最后会念出来"""
    for r in REGIONS:
        base = ART / "踩上去会动" / r / "抠好的"
        for f in sorted(base.rglob("*.png")):
            q = ART / f.relative_to(base)
            if q.exists() and q.stat().st_mtime > f.stat().st_mtime: yield f"{r}：{f.relative_to(base)}"


if __name__ == "__main__":
    wait = [str(f.relative_to(WAIT)) for f in sorted(WAIT.rglob("*.png"))]
    if wait: print("先不换（还没审，游戏里是上一版）：" + "、".join(wait))
    old = list(stale())
    print("拆过梯子的图都是新的" if not old else "✗ 这几张游戏里还是旧的，先重跑 云/tools/sand_town/踩上去会动/拆<区>.py，再装一遍：\n  " + "\n  ".join(old))
