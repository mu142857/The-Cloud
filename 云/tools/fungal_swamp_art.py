"""巨菌沼泽 · Steam 版视差小样（2026-12-07）。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/fungal_swamp_art.py --thumbs

造型：裂伞老菌靠粗根支撑，细柄钩钟菌挑到半空，菌簇沿倒伏的菌柄长成层叠的小扇。
菌伞留卷边、碎缺和暗褶。深墨绿的水蚀石与卷叶扎在泥炭岛边，亮雾在它们身后。
远到近：高空雾片 / 雾中的孢子丘 / 对岸瘦菌群 / 平水和低矮菌岛 /
高过树的巨菌及倒影 / 晨走的湿泥炭岸 / 贴岸的小扇菌和露根。
作者要求墨绿和粉色像芦苇地那样交织。冷端到暖端分别是墨绿到苔绿（h 174→128）、
紫莓到花粉（h 307→354）；两套色阶一起用于菌伞、湿菌纹和水面，孢子点一点浅梨黄。
左上漫射天光，正侧视，1 倍像素。除固定天空外，各层 960×270 横向重复。
作者选档：待定。当前只生成两张 480×270 配色缩略稿，孢子是预览静帧。
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/Users/jiamulin/Desktop/程序programs/AI Oscar")
import oscarkit.canvas  # noqa: E402
from oscarkit.palette import from_lch, oklab_to_srgb, srgb_to_oklab, to_lab  # noqa: E402

W, H = 960, 270
SW = 480
GROUND = 228
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "art" / "fungal_swamp"
PREVIEW = OUT / "_preview"
CHEN = ROOT / "art" / "characters" / "chen" / "chen_oscar.png"
SCROLL = {"sky": 0., "ridge": .06, "far": .18, "midfar": .38, "mid": .62, "main": 1., "front": 1.4}

PRESETS = {
    "mid": {
        "sky": (.696, .839), "water": (.760, .671), "delta": 0.,
        "chroma": 1., "mist": .790,
    },
    "bright": {
        "sky": (.802, .906), "water": (.855, .752), "delta": .095,
        "chroma": .94, "mist": .866,
    },
}


@lru_cache(maxsize=1024)
def lch(light, chroma, hue):
    return tuple(int(value) for value in from_lch(light, chroma, hue))


def mix(a, b, amount):
    return tuple(round(x + (y - x) * amount) for x, y in zip(a, b))


@lru_cache(maxsize=4096)
def mix_lab(a, b, amount):
    first, second = to_lab(a), to_lab(b)
    return tuple(int(value) for value in oklab_to_srgb([first + (second - first) * amount])[0])


def curve(start, *segments):
    """按立面轮廓采样三次曲线，再交给 1 倍像素图元取整。"""
    points = [start]
    for ax, ay, bx, by, x, y in segments:
        sx, sy = points[-1]
        for t in np.linspace(0, 1, 25)[1:]:
            q = 1 - t
            points.append((
                q**3 * sx + 3 * q*q*t * ax + 3 * q*t*t * bx + t**3 * x,
                q**3 * sy + 3 * q*q*t * ay + 3 * q*t*t * by + t**3 * y,
            ))
    return points


def pixels(points):
    return [(round(x), round(y)) for x, y in points]


def polygon(draw, points, color):
    draw.polygon(pixels(points), fill=color)


def line(draw, points, color, width=1):
    draw.line(pixels(points), fill=color, width=width)


def blank(width=W):
    return Image.new("RGBA", (width, H))


def paste_wrap(layer, sprite, x, y):
    x %= W
    layer.alpha_composite(sprite, (x, y))
    if x + sprite.width > W:
        layer.alpha_composite(sprite, (x - W, y))


class Palette:
    def __init__(self, key):
        self.config = PRESETS[key]
        self.waters = np.array([
            [lch(round(float(value), 3), chroma * self.config["chroma"], hue)
             for value in np.linspace(*self.config["water"], 10)]
            for chroma, hue in ((.053,169),(.037,177),(.028,344),(.047,352))
        ], dtype=np.uint8)

    def fungal(self, light, haze=0., saturation=1., tint=0, *, blush=0.):
        light = round(light * 48) / 48
        tint = round(tint / 6) * 6
        saturation = round(saturation * 5) / 5
        t = min(1., max(0., (light - .29) / .47))
        chroma = (.062 + .061 * sin(pi * t * .78)) * saturation * self.config["chroma"]
        value = round(min(.91, light + self.config["delta"]), 3)
        green = lch(value, round(chroma * .86, 4), round(174 - 46*t + tint, 1))
        pink = lch(value, round(chroma, 4), round(307 + 47*t + tint, 1))
        mist = mix(lch(self.config["mist"], .041, 165),
                   lch(self.config["mist"], .043, 348), .21 + .48 * blush)
        if haze < .10:
            return mix_lab(mix_lab(green, pink, blush), mist, haze)
        return mix(mix(green, pink, blush), mist, haze)

    def spore(self, core):
        return lch(.866 if core else .767, .091 if core else .055, 103 if core else 115)


# 每种伞由顶瓣、翻沿、下缘围出菌褶。轮廓分开写，让凹口和翻卷的位置随种类变。
CROWNS = {
    "funnel": (
        curve((-.53, .34), (-.615,.285,-.52,.155,-.443,.155), (-.379,.101,-.354,.18,-.231,.15),
              (-.093,.132,-.044,.221,.044,.16), (.183,.051,.254,.094,.332,.036),
              (.404,-.009,.445,.005,.46,.071), (.472,.145,.391,.198,.47,.267),
              (.511,.307,.478,.362,.415,.383)),
        curve((-.53,.34), (-.454,.379,-.369,.339,-.279,.371), (-.095,.458,.102,.365,.22,.34),
              (.304,.306,.369,.338,.415,.383)),
        curve((-.53,.34), (-.492,.419,-.40,.47,-.301,.497), (-.169,.56,-.09,.689,.011,.653),
              (.115,.615,.18,.561,.237,.557), (.318,.551,.387,.481,.415,.383)),
    ),
    "fan": (
        curve((-.50,.49), (-.541,.45,-.485,.365,-.473,.30), (-.459,.208,-.485,.19,-.423,.222),
              (-.316,.261,-.268,.178,-.135,.193), (.043,.214,.058,.014,.229,.018),
              (.333,.021,.374,.082,.401,.141), (.42,.183,.382,.212,.442,.281),
              (.488,.339,.532,.398,.475,.425)),
        curve((-.50,.49), (-.417,.51,-.355,.536,-.283,.50), (-.209,.465,-.199,.447,-.12,.45),
              (.064,.463,.080,.318,.237,.334), (.31,.345,.429,.401,.475,.425)),
        curve((-.50,.49), (-.427,.587,-.345,.591,-.233,.569), (-.106,.572,-.014,.685,.083,.65),
              (.20,.612,.249,.575,.328,.536), (.401,.490,.434,.476,.475,.425)),
    ),
    "bell": (
        curve((-.518,.51), (-.504,.461,-.42,.42,-.377,.351), (-.318,.251,-.338,.212,-.258,.156),
              (-.208,.122,-.204,.052,-.109,.031), (.012,-.001,.018,.077,.147,.119),
              (.247,.149,.253,.258,.344,.298), (.428,.353,.37,.428,.465,.503),
              (.49,.534,.511,.558,.501,.583)),
        curve((-.518,.51), (-.431,.548,-.393,.494,-.303,.51), (-.191,.527,-.082,.58,.055,.52),
              (.197,.467,.338,.489,.389,.535), (.438,.564,.46,.57,.501,.583)),
        curve((-.518,.51), (-.452,.59,-.38,.587,-.315,.612), (-.124,.644,-.022,.739,.112,.673),
              (.257,.612,.351,.662,.501,.583)),
    ),
    "tongue": (
        curve((-.48,.41), (-.508,.348,-.42,.359,-.344,.28), (-.274,.203,-.29,.119,-.195,.105),
              (-.033,.081,.005,.185,.109,.166), (.267,.147,.305,.2,.352,.264),
              (.417,.339,.50,.283,.508,.399), (.517,.447,.467,.471,.416,.462)),
        curve((-.48,.41), (-.375,.403,-.344,.391,-.256,.432), (-.16,.464,-.069,.439,.014,.423),
              (.147,.385,.258,.45,.416,.462)),
        curve((-.48,.41), (-.391,.501,-.327,.495,-.241,.509), (-.147,.52,-.103,.602,.016,.592),
              (.105,.567,.115,.557,.218,.552), (.303,.553,.388,.523,.416,.462)),
    ),
    "split": (
        curve((-.53,.42),(-.56,.36,-.50,.28,-.458,.215),(-.413,.132,-.376,.096,-.308,.082),
              (-.264,.074,-.245,.033,-.199,.046),(-.172,.051,-.149,.062,-.139,.088),
              (-.107,.118,-.12,.159,-.076,.177),(-.052,.166,-.029,.102,.011,.101),
              (.080,.086,.109,.058,.166,.102),(.217,.105,.211,.149,.269,.151),
              (.341,.151,.357,.181,.402,.199),(.433,.210,.449,.234,.459,.252),
              (.474,.286,.471,.321,.443,.350)),
        curve((-.53,.42),(-.472,.454,-.419,.372,-.344,.385),(-.314,.393,-.264,.352,-.218,.375),
              (-.128,.400,-.094,.48,.012,.430),(.126,.380,.132,.374,.183,.390),
              (.269,.413,.321,.294,.397,.335),(.412,.346,.425,.345,.443,.350)),
        curve((-.53,.42),(-.444,.54,-.36,.525,-.270,.532),(-.173,.533,-.145,.615,-.048,.654),
              (.04,.682,.123,.602,.160,.563),(.218,.502,.342,.503,.443,.350)),
    ),
    "hook": (
        curve((-.60,.59),(-.51,.53,-.486,.42,-.417,.380),(-.302,.329,-.382,.190,-.235,.120),
              (-.178,.086,-.194,.018,-.121,.037),(-.064,.046,-.004,.146,.056,.154),
              (.172,.163,.225,.247,.286,.286),(.351,.332,.340,.468,.404,.547),
              (.435,.581,.485,.615,.438,.680)),
        curve((-.60,.59),(-.558,.614,-.467,.535,-.356,.507),(-.249,.471,-.222,.545,-.122,.549),
              (.016,.567,.083,.466,.206,.520),(.311,.582,.330,.679,.438,.680)),
        curve((-.60,.59),(-.500,.627,-.449,.591,-.362,.619),(-.220,.662,-.171,.667,-.108,.728),
              (.056,.676,.112,.648,.200,.654),(.307,.681,.366,.720,.438,.680)),
    ),
    "fallen": (
        curve((-.56,.44),(-.52,.31,-.430,.132,-.307,.123),(-.202,.11,-.185,.038,-.091,.104),
              (-.035,.155,.008,.076,.061,.084),(.181,.10,.147,.24,.273,.23),
              (.365,.234,.379,.377,.459,.39),(.534,.400,.560,.467,.491,.49)),
        curve((-.56,.44),(-.449,.438,-.442,.311,-.346,.365),(-.275,.399,-.217,.511,-.108,.432),
              (-.020,.360,.070,.451,.174,.430),(.257,.422,.331,.500,.491,.49)),
        curve((-.56,.44),(-.495,.603,-.420,.599,-.318,.586),(-.195,.582,-.119,.654,-.045,.608),
              (.118,.487,.179,.567,.259,.571),(.342,.584,.442,.547,.491,.49)),
    ),
}

# 高宽比、柄围、柄与伞的接点、单向弧度、根脚宽度随种类变。
FORMS = {
    "fan": (.52,.082,.087,.55,.21,.96),
    "bell": (.57,.105,.036,.55,.07,.78),
    "funnel": (.48,.083,.036,.55,.24,1.07),
    "tongue": (.49,.108,.036,.55,-.19,.94),
    "split": (.49,.114,-.06,.60,.10,1.22),
    "hook": (.34,.107,-.13,.64,.16,.85),
    "fallen": (1.06,.142,-.17,.50,.33,.82),
}


def mushroom(width, height, kind, bend, flip, pal, seed, haze, detail, light):
    """菌褶由侧面可见的分叉薄片组成。菌柄的凹槽跟着柄弯，柄顶吃伞底的投影。"""
    rng = random.Random(seed)
    crown_height, stem_width, attach, joint, bow, flare = FORMS[kind]
    cap_h = height * crown_height
    stem_w = width * stem_width
    center = width * .8
    sprite = Image.new("RGBA", (round(width * 1.6), height + 12))
    draw = ImageDraw.Draw(sprite)
    tint = rng.uniform(-8, 8)
    near = haze < .10
    rosy_stem = kind == "bell" and detail > 0

    def tone(value, chroma=1., shift=0, *, blush=0.):
        return pal.fungal(value + light, haze, chroma, tint + shift, blush=blush)

    def cap(point):
        x, y = point
        return center + x * width * flip, y * cap_h + (5 if kind == "split" else 1)

    tx, ty = cap((attach, joint))
    crown_top, rim, lower = [[cap(point) for point in path] for path in CROWNS[kind]]
    gill_mask = Image.new("L", sprite.size)
    polygon(ImageDraw.Draw(gill_mask), rim + lower[::-1], 255)
    gill_coverage = np.asarray(gill_mask) > 0
    contact = np.flatnonzero(gill_coverage[:,round(tx)])[-1]
    # 柄顶插进伞下数格。最宽的柄肩在菌褶里，露出来的部分从两边连续收窄。
    overlap = max(2,round(stem_w*.65))
    stem_top = min(round(ty), contact-overlap)
    lean = bend if kind == "fallen" else bend*.60
    # 每一行沿菌柄分出宽度不等的受光面。直柄和单向小弧保留自然的生长方向。
    stem = []
    cuts = (-1.04, -.80, -.48, -.10, .21, .57, 1.)
    stem_tones = (.43,.565,.634,.501,.369,.275) if near else (.54,.62,.667,.598,.506,.417)
    for y in range(stem_top, height + 4):
        t = (y - stem_top) / (height + 3 - stem_top)
        axis = tx + lean*t + stem_w*bow*flip*(4*t*(1-t))
        span = stem_w * (.62 + .47 * (1-t)**8 + flare * t**7 + .09 * sin(pi*t))
        if y < contact:
            span *= .55 + .45 * (y-stem_top) / (contact-stem_top)
        stem.append((axis, y, span))
        # 遮光从右肩沿柄往下褪，左侧留一面和伞褶相接的反光。
        cap_shadow = max(0.,1.-(y-contact)/max(5.,stem_w*1.5))
        cap_shadow = min(1.,cap_shadow)
        for j, (left, right, value) in enumerate(zip(cuts, cuts[1:], stem_tones)):
            x0 = round(axis + span * left)
            x1 = round(axis + span * right)
            blush = (.16, .61, .76, .52, .23, .04)[j] if rosy_stem else (.0, .0, .12, .17, .12, .0)[j]
            shadow = (.061,.094,.122,.138,.112,.067)[j] * cap_shadow + .08*t**9
            draw.line((x0, y, max(x0, x1-1), y),
                      fill=tone(round((value-shadow) * 25) / 25, .80, blush=blush))
    if detail >= 1:
        for _ in range(10 if detail == 2 else 5):
            start = rng.randrange(max(1, len(stem) - 10))
            end = min(len(stem), start + rng.randrange(4, max(5, height // 3)))
            offset = rng.uniform(-.81, .78)
            groove = [(x + r * (offset + .075 * sin(y*.13)), y) for x, y, r in stem[start:end]]
            shade = (.36 if offset < -.15 else .28) if near else (.46 if offset < -.15 else .394)
            line(draw, groove, tone(shade, .70, blush=.48 if rosy_stem else .18))
            if end - start > 9 and detail == 2:
                line(draw, [(x - 1,y) for x,y in groove[2:-3]],
                     tone(shade + .088,.62,blush=.56 if rosy_stem else 0.))
        # 菌柄底部泡水后的冷色磨损，顺根脚位置画，不围一圈描线。
        for offset in (-.69, -.29, .64):
            foot = [(x + r * offset, y) for x, y, r in stem[-rng.randint(4, 10):]]
            line(draw, foot, tone(.488, .52, -13), 1 if width < 88 else 2)
    if detail == 2 and width >= 55:
        # 粉色湿痕沿菌柄受光的脊铺开，往下收成窄楔。
        begin = round(len(stem) * (.43 if kind == "fan" else .52))
        end = min(len(stem), begin + round(len(stem) * .30))
        flank = []
        taper = []
        for n, (x,y,r) in enumerate(stem[begin:end]):
            t = n / max(1, end - begin - 1)
            left = x - r*(.54 + .17 * sin(t*pi*2))
            flank.append((left,y))
            taper.append((left+r*.70*sin(pi*t)**1.6,y))
        polygon(draw, flank + taper[::-1], tone(.570,.72,blush=.79 if kind == "fan" else .61))
    if detail == 2 and width > 95 and kind in ("fan", "funnel"):
        i = round(len(stem)*.24)
        x, y, r = stem[i]
        left = x - r*.67
        lip = x + r*.88
        tail = 5 + round(width*.035)
        skirt = curve((left,y), (left+2,y+3,lip-3,y+3,lip+1,y-1),
                     (lip+3,y+2,lip+1,y+6,lip-2,y+tail),
                     (lip-8,y+tail-7,left+6,y+tail-2,left,y+3))
        polygon(draw, skirt, tone(.537,.76,blush=.31))
        polygon(draw, curve((left,y),(left+4,y+2,lip-1,y+4,lip+1,y-1),
                           (lip+1,y+3,lip-6,y+4,left+2,y+3)), tone(.593,.67,blush=.68))

    gills = Image.new("RGBA", sprite.size)
    draw = ImageDraw.Draw(gills)
    polygon(draw, rim + lower[::-1], tone(.354 if near else .432,.91,blush=.07))
    root = (tx - flip * stem_w * .12, contact - max(1,round(stem_w*.24)))
    if detail:
        outer = lower[:len(lower)//2] if flip == 1 else lower[len(lower)//2:][::-1]
        pink_gills = kind in ("bell", "tongue")
        polygon(draw, outer + curve(root, (
            tx-width*.14, ty+cap_h*.18, tx-width*.28, ty-cap_h*.09, *outer[0])),
            tone(.497,.84,blush=.70 if pink_gills else .42))
    # 近菌让几条粗褶和细褶交错，同一面不要密到远看变成点阵。
    sta = max(1, round(120 / max(8, width / (4.7 if detail == 2 else 5))))
    stations = (j + rng.randrange(0, sta) for j in range(0,len(rim)-sta,sta)) if detail == 2 else range(0,len(rim),sta)
    for i, station in enumerate(stations):
        x, y = rim[station]
        reach = x - root[0]
        if abs(reach) < 2:
            continue
        start_x = root[0] + .49*stem_w*max(-1.,min(1.,reach/(width*.26)))
        start_y = root[1] - min(stem_w*.32,abs(reach)*.040)
        tip = (x, y + (1 if i % 3 else 0))
        fin = curve((start_x,start_y),
                    (start_x+reach*.30,start_y+abs(reach)*.09,
                     x-reach*.27,y+abs(reach)*.09,*tip))
        if detail and abs(reach) > 6:
            thickness = 1 + round(min(2.,abs(reach) / 23) * (.39 if i % 3 else 1.))
            fold = [(fx, fy+thickness * sin(pi*j/(len(fin)-1))) for j,(fx,fy) in enumerate(fin)]
            warm = .76 if reach < -width*.12 and i % 7 < 4 else .12
            polygon(draw, fin + fold[::-1],
                    tone(.476 + .05 * (reach < 0) + rng.uniform(-.016,.03), .83, blush=warm))
        else:
            line(draw, fin, tone(.50 if reach < 0 else .45))

    # 按伞下沿在每一列的高度，让褶色收进柄顶，接点不再沿用水平分界。
    under = np.asarray(sprite)
    blend_bottom = np.where(gill_coverage,np.arange(sprite.height)[:,None],-1).max(axis=0)
    distance_to_edge = blend_bottom-np.arange(sprite.height)[:,None]
    neck = gill_coverage & (under[:,:,3] > 0) & (distance_to_edge < overlap)
    if np.any(neck):
        face = np.asarray(gills).copy()
        alpha = np.rint((1-distance_to_edge[neck]/overlap)*4)[:,None] / 4
        a = srgb_to_oklab(face[neck,:3])
        b = srgb_to_oklab(under[neck,:3])
        face[neck,:3] = oklab_to_srgb(a + (b-a)*alpha)
        gills = Image.fromarray(face)
    sprite.paste(gills, (0, 0), gill_mask)
    paint_crown(sprite, crown_top, rim, cap, tone, detail, rng, width, kind)
    return sprite, round(center)


def paint_crown(sprite, crown_top, rim, cap, tone, detail, rng, width, kind):
    """以伞沿厚度、受光肩和湿斑分出大面，再加少数只出现在近菌的伤痕。"""
    canopy = Image.new("RGBA", sprite.size)
    ink = ImageDraw.Draw(canopy)
    green_cap = kind in ("fan", "tongue", "fallen")
    ground_color = .19 if green_cap else .79
    shoulder = .37 if green_cap else 1.
    polygon(ink, crown_top + rim[::-1], tone(.615, blush=ground_color))
    polygon(ink, crown_top + curve(rim[-1],
            (*cap((.30,.296)), *cap((.27,.304)), *cap((.08,.30))),
            (*cap((-.10,.317)), *cap((-.16,.302)), *cap((-.25,.274))),
            (*cap((-.31,.225)), *cap((-.423,.306)), *rim[0])), tone(.684, blush=shoulder))
    polygon(ink, crown_top + curve(rim[-1],
            (*cap((.31,.231)), *cap((.31,.17)), *cap((.19,.174))),
            (*cap((.02,.20)), *cap((-.076,.254)), *cap((-.202,.242))),
            (*cap((-.326,.173)), *cap((-.37,.236)), *rim[0])), tone(.752, .84, 3, blush=shoulder))
    polygon(ink, curve(cap((-.485,.315)), (*cap((-.41,.22)), *cap((-.414,.149)), *cap((-.322,.18))),
                (*cap((-.293,.184)), *cap((-.263,.248)), *cap((-.158,.232))),
                (*cap((-.23,.277)), *cap((-.318,.205)), *cap((-.397,.281))),
                (*cap((-.435,.306)), *cap((-.462,.31)), *cap((-.485,.315)))),
            tone(.785, .68, 1, blush=.92))
    # 湿斑随伞面长成几块大形。两色都露进这道软边，留到伞褶中的只是反光。
    if green_cap:
        patch = curve((.08,.328), (.15,.291,.084,.23,.178,.197),
                      (.23,.181,.235,.102,.315,.122), (.36,.14,.311,.181,.366,.218),
                      (.433,.24,.431,.293,.481,.318), (.44,.365,.324,.299,.288,.328),
                      (.230,.381,.148,.326,.08,.328))
        polygon(ink, [cap(point) for point in patch], tone(.671,.78,blush=.91))
        fleck = curve((.177,.226),(.21,.176,.246,.175,.28,.187),(.286,.222,.254,.250,.211,.258),
                      (.205,.243,.196,.254,.177,.226))
        polygon(ink, [cap(point) for point in fleck], tone(.755,.65,blush=.84))
    else:
        patch = curve((-.43,.376),(-.384,.361,-.391,.297,-.308,.294),
                      (-.184,.279,-.225,.226,-.142,.201),(-.08,.209,-.113,.251,-.037,.264),
                      (.006,.280,.05,.239,.125,.255),(.181,.266,.196,.222,.283,.218),
                      (.244,.253,.264,.295,.213,.325),(.177,.357,.098,.324,.038,.377),
                      (-.056,.418,-.15,.353,-.207,.392),(-.284,.413,-.338,.359,-.43,.376))
        polygon(ink, [cap(point) for point in patch], tone(.643,.84,blush=.22))
        wet_spot = curve((-.337,.347),(-.279,.335,-.275,.323,-.222,.319),
                     (-.19,.315,-.183,.276,-.126,.276),(-.119,.300,-.157,.331,-.234,.345),
                     (-.27,.355,-.299,.341,-.337,.347))
        polygon(ink, [cap(point) for point in wet_spot], tone(.727,.74,blush=.27))
    # 翻边是楔形，顺伞沿起伏，亮面分成几小段自然磨损而成的厚片。
    for fraction, length, shade in ((.025, .30, .708), (.43, .18, .645), (.78, .175, .687)):
        a = round(fraction * (len(rim)-1))
        b = round((fraction+length) * (len(rim)-1))
        lip = rim[a:b]
        flange = [(x, y - (1 + width*.028)*sin(pi*i/max(1,len(lip)-1))) for i,(x,y) in enumerate(lip)]
        blush = .78 if fraction in (.025, .78) else ground_color
        polygon(ink, lip + flange[::-1], tone(shade, .9, blush=blush))
    if detail:
        for i in range(15 if detail == 2 else 5):
            u = rng.uniform(-.46,.43)
            v = rng.uniform(.10,.42)
            length = rng.uniform(.015,.078) if detail == 2 else rng.uniform(.042,.11)
            a, b = cap((u,v))
            wedge = [cap(p) for p in ((u,v),(u+.26*length,v-.016),(u+.84*length,v-.013),
                                      (u+length,v+.014),(u+.71*length,v+.032),(u+.13*length,v+.028))]
            blush = (.29, .68, .88)[i % 3]
            polygon(ink, wedge, tone(.662 + rng.uniform(-.023,.077), .75, blush=blush))
            if detail == 2 and i % 6 == 0:
                line(ink, [(a,b),(a+width*length*.50,b+2),(a+width*length*.88,b+2)],
                     tone(.604, blush=blush))
        for u, v, length in ((-.32,.26,.16),(-.23,.32,.07),(.14,.23,.12),(.29,.19,.055)):
            scratch = curve(cap((u,v)), (*cap((u+.27*length,v+.014)), *cap((u+.54*length,v+.062)),
                            *cap((u+length,v+.059))))
            line(ink, scratch, tone(.628, .79, blush=ground_color))
            if detail == 2:
                line(ink, [(x,y-1) for x,y in scratch[1:-3]], tone(.75, .74, blush=shoulder))
    if kind == "split":
        scar = curve((-.081,.18),(-.072,.23,-.05,.256,-.06,.290),(-.053,.312,-.019,.333,-.038,.368))
        line(ink, [cap(point) for point in scar], tone(.389,.67,blush=.19),2)
        line(ink, [(x-1,y) for x,y in map(cap,scar[10:-7])], tone(.737,.64,blush=.82))
        branch_scar = curve((-.056,.27),(-.078,.272,-.103,.298,-.13,.294),
                            (-.171,.286,-.175,.324,-.20,.314))
        line(ink, [cap(point) for point in branch_scar], tone(.455,.72,blush=.24))
    elif kind == "fallen":
        crease = curve((-.37,.295),(-.31,.202,-.243,.192,-.180,.23),
                       (-.107,.298,-.137,.216,-.043,.241),(.02,.264,.054,.209,.143,.28))
        line(ink, [cap(point) for point in crease], tone(.413,.74,blush=.1),2)
    canopy_mask = Image.new("L", sprite.size)
    polygon(ImageDraw.Draw(canopy_mask), crown_top + rim[::-1], 255)
    sprite.paste(canopy, (0, 0), canopy_mask)


def sky(pal):
    layer = blank(SW)
    draw = ImageDraw.Draw(layer)
    stops = ((0, 0.), (65, .18), (111, .53), (152, 1.), (H-1, 1.))
    sky_l = np.interp(np.arange(H), [y for y, _ in stops], [v for _, v in stops])
    dark, bright = pal.config["sky"]
    for y, t in enumerate(sky_l):
        t = round(t * 15) / 15
        light = round(dark + (bright-dark)*t, 4)
        sky_color = mix(lch(light, .051 - .019*t, 170), lch(light, .039, 353), t * .76)
        draw.line((0,y,SW,y), fill=sky_color)
    # 横向的高空雾片：迎光面宽，后沿被风拉薄；相邻像素带没有均匀的条纹。
    clouds = [
        ((-39,56),(31,51,44,42,78,45),(116,47,111,33,157,36),(192,38,188,48,256,53),
         (197,56,187,63,149,60),(118,58,104,67,69,63),(.0,56,1,69,-39,63)),
        ((185,100),(246,93,239,82,278,84),(309,85,313,69,354,74),(403,79,394,78,421,72),
         (455,64,452,68,503,61),(485,80,483,82,449,89),(409,101,406,94,367,97),
         (333,99,338,114,303,110),(258,102,254,117,212,109),(193,107,194,103,185,100)),
        ((-18,124),(40,128,39,118,67,120),(88,121,96,124,114,123),(140,121,131,116,173,115),
         (192,114,194,122,223,122),(192,127,202,132,168,130),(139,128,133,132,99,132),
         (55,129,54,136,-18,133)),
    ]
    for controls, strength in zip(clouds, (.37, .60, .48)):
        points = curve(controls[0], *controls[1:])
        y = controls[0][1]
        base = layer.getpixel((0,y))[:3]
        c = mix(base, lch(pal.config["mist"] + .049, .047 if y > 70 else .024, 351), strength)
        polygon(draw, points, c)
        edge = [(x, yy + 2 + 4*sin(pi * i/(len(points)-1))) for i,(x,yy) in enumerate(points)]
        cloud = Image.new("RGBA", layer.size)
        polygon(ImageDraw.Draw(cloud), edge, mix(base, c, .58))
        cloud_mask = Image.new("L", layer.size)
        polygon(ImageDraw.Draw(cloud_mask), points, 255)
        layer.paste(cloud, (0,0), Image.fromarray(
            np.minimum(np.asarray(cloud.getchannel("A")), np.asarray(cloud_mask))))
    return layer


def periodic(x, broad, secondary, third):
    phase = np.asarray(x) * (2 * pi / W)
    return broad * np.sin(2*phase + .34) + secondary * np.sin(5*phase - .89) + third * np.sin(11*phase + 1.31)


def ridge(pal):
    layer = blank()
    draw = ImageDraw.Draw(layer)
    x = np.arange(W)
    hummocks = ((137, 7, 6, 2.7, 263, .699, .37), (146, 4, 3, .8, 32, .677, .09))
    for center, broad, secondary, third, shift, light, blush in hummocks:
        tops = np.rint(center + periodic(x + shift, broad, secondary, third))
        polygon(draw, list(zip(x,tops)) + [(W-1,H-1),(0,H-1)], pal.fungal(light,.54,.81,blush=blush))
    return layer


def water(pal, bank):
    x = np.arange(W)
    edge = np.rint(bank + periodic(x + 320, 1.5, .85, .66)).astype(int)
    ys = np.arange(H)[:, None]
    wash = periodic(x + 3 * ys, .22, .04, .015)
    grade = np.clip(.85 * (ys - bank) / (228 - bank) + wash, 0, 1)
    index = np.rint(grade * (pal.waters.shape[1]-1)).astype(int)
    tint = periodic(x-1.4*ys, .24, .11, .015) + .18*np.cos(ys*.28+.5*np.sin(x*pi*4/W))
    water_color = np.digitize(tint, (-.17,.15,.34))
    rgb = pal.waters[water_color,index]
    alpha = (ys >= edge).astype(np.uint8) * 255
    layer = Image.fromarray(np.dstack((rgb,alpha)))
    draw = ImageDraw.Draw(layer)
    for shapes, glint_hue in (
        (((22,157,67,2),(236,159,115,2),(682,156,92,2)), 352),
        (((-44,171,114,3),(253,167,57,2),(783,176,144,2)), 167),
        (((45,206,122,3),(278,202,73,2),(526,191,108,3),(810,202,104,3)), 352),
        (((180,215,110,3),(396,218,110,2),(656,221,182,4)), 170),
    ):
        for cx, y, span, depth in shapes:
            points = curve((cx-span/2,y+1),
                           (cx-span*.26,y-depth,cx-span*.13,y-1,cx+span*.07,y-depth),
                           (cx+span*.28,y-depth,cx+span*.40,y+2,cx+span/2,y),
                           (cx+span*.31,y+depth,cx+span*.04,y+depth,cx-span/2,y+1))
            color = mix(layer.getpixel((cx % W,y))[:3],
                        lch(pal.config["mist"] + .036,.042,glint_hue), .63)
            for dx in (-W, 0, W):
                polygon(draw, [(px+dx,py) for px,py in points], color)
    return layer


# x、触水线、宽、高、伞形、柄偏移、翻转、明度偏移。成丛留空，个体用不同的形和大小。
FAR = (
    (9,150,24,49,"bell",4,1,.018),(39,150,31,35,"tongue",6,-1,.005),
    (147,151,37,52,"fan",1,1,.032),(162,151,14,29,"bell",-3,-1,0),
    (180,151,25,61,"funnel",-8,-1,.015),(203,151,27,33,"fan",3,-1,-.013),
    (225,152,12,21,"bell",2,1,.004),(273,153,24,38,"bell",-3,-1,-.008),
    (337,152,36,55,"tongue",4,1,.008),(352,152,15,31,"bell",1,1,0),
    (375,153,29,68,"fan",6,-1,.025),(406,154,19,39,"funnel",-1,1,-.003),
    (508,150,30,47,"tongue",-5,-1,.008),(546,151,55,81,"fan",3,1,-.006),
    (591,150,26,54,"funnel",3,-1,.035),(627,151,16,26,"bell",2,-1,.022),
    (732,152,22,32,"fan",-4,1,.011),(757,151,17,55,"bell",2,1,.017),
    (784,152,46,69,"funnel",8,-1,.027),(818,151,15,37,"tongue",-4,-1,.010),
    (906,153,28,51,"tongue",6,1,.009),(939,150,20,35,"bell",2,-1,-.004),
)
ISLETS = (
    (14,162,37,55,"bell",8,1,-.04),(37,162,53,71,"funnel",-5,1,-.03),
    (62,164,25,48,"tongue",-1,-1,-.025),
    (203,168,37,46,"bell",7,-1,.0),(222,168,46,68,"funnel",-3,-1,.013),
    (248,169,25,30,"tongue",-4,1,-.024),(263,168,23,19,"fan",-3,1,.01),
    (300,168,22,21,"bell",3,1,.01),
    (336,168,44,61,"tongue",3,1,-.018),(352,167,26,38,"funnel",1,-1,.021),
    (434,163,32,50,"tongue",3,-1,.010),(461,162,58,83,"fan",2,1,-.011),
    (489,164,24,40,"bell",2,-1,-.015),(610,165,60,58,"funnel",8,-1,-.009),
    (656,165,27,44,"tongue",-2,-1,.017),(703,166,46,72,"bell",-6,1,.01),
    (765,167,66,95,"fan",11,1,-.012),(807,166,24,53,"tongue",-4,-1,.01),
    (876,164,34,65,"funnel",-8,1,.015),(927,164,21,37,"bell",0,1,-.02),
)
GIANTS = (
    (16,176,39,57,"fallen",16,-1,-.044),(42,177,47,91,"hook",10,1,-.025),
    (64,178,40,51,"tongue",-7,1,-.057),(103,179,143,148,"split",9,1,.008),
    (163,183,89,41,"fallen",29,-1,-.021),(187,184,28,32,"bell",10,1,-.04),
    (324,181,47,145,"hook",-11,-1,-.004),(359,183,33,33,"tongue",-8,1,-.062),
    (397,181,125,104,"fan",-11,-1,-.008),(431,183,49,68,"bell",-12,1,-.028),
    (452,180,50,46,"fallen",-16,-1,-.024),(461,181,25,29,"tongue",-13,-1,-.021),
    (604,181,79,145,"split",-25,-1,-.015),(648,181,29,78,"hook",-5,1,-.044),
    (675,181,106,109,"fan",-9,1,.008),(715,182,59,42,"fallen",20,1,-.006),
    (830,181,110,139,"funnel",22,-1,-.012),(904,180,57,112,"hook",-17,-1,-.023),
    (926,179,56,53,"bell",-4,1,-.018),(948,178,38,26,"tongue",-10,1,-.034),
)


def reflected_water(layer, water_only, plants, bank, seed):
    """从水线往下逐行翻同一张菌影。低反差色块横向摇摆，原有水亮纹仍能透出。"""
    source = np.asarray(plants)
    water_array = np.asarray(water_only)[:,:,:3]
    wet = srgb_to_oklab(water_array.reshape(-1,3)).reshape(H,W,3)[:,:,0]
    material = srgb_to_oklab(source[:,:,:3].reshape(-1,3)).reshape(H,W,3)
    lookup = np.array([[lch(round(i / 56, 4), chroma, hue) for i in range(57)]
                       for chroma,hue in ((.055,162),(.034,169),(.036,348))], dtype=np.uint8)
    changed = np.asarray(layer).copy()
    rng = random.Random(seed)
    for depth in range(1, 230-bank):
        y = bank + depth
        origin = bank - round(depth / (.82 if bank > 170 else .89))
        if origin < 0:
            break
        shift = round(1.3 * sin(depth * .48 + .5) + .75 * sin(depth * .91))
        strength = max(.10, .57 - .0049 * depth)
        if rng.random() < (.045 + depth*.0015):
            strength *= .72
        row = np.roll(source[origin], shift, axis=0)
        mask = (row[:,3] != 0) & (changed[y,:,3] == 0)
        pigment = np.roll(material[origin], shift, axis=0)[mask]
        value = wet[y,mask] * (1.-strength) + pigment[:,0] * strength
        tone = np.digitize(pigment[:,1],(-.04,.025))
        changed[y,mask,:3] = lookup[tone, np.rint(value * 56).astype(int)]
        changed[y,mask,3] = 255
    layer.paste(Image.fromarray(changed), (0,0))


def bog_stone(width, height, seed, pal):
    """水蚀石的断角、接光的湿面和石底的收暗。"""
    rng = random.Random(seed)
    canvas = oscarkit.canvas.Canvas(width + 4, height + 2)

    def p(x, y):
        return (2 + round(x*width), round(y*height))

    def face(points, light, blush=0.):
        canvas.poly([p(*point) for point in points],pal.fungal(light,.03,.73,blush=blush))

    shoulder = rng.uniform(.19,.34)
    boss = rng.uniform(.34,.54)
    step = rng.uniform(.22,.36)
    face([
        (0,1),(.035,.79),(.10,.64),(.12,.40),(shoulder,step),(boss-.05,.15),(boss,.23),
        (.66,.14),(.76,.29),(.82,.31),(.92,.58),(.95,.78),(1,1),
    ],.297)
    face([
        (.035,.79),(.10,.64),(.12,.40),(shoulder,step),(boss-.05,.15),(boss,.23),
        (.66,.14),(.76,.29),(.70,.47),(.54,.58),(.47,.51),(.31,.61),(.23,.57),
        (.18,.74),(.11,.79),
    ],.469,.08)
    face([
        (.122,.42),(shoulder,step),(boss-.05,.15),(boss,.23),(.63,.18),(.59,.29),(.49,.35),
        (.41,.30),(.35,.43),(.24,.48),(.18,.56),(.15,.53),
    ],.562,.10)
    face([(.18,.74),(.22,.61),(.36,.61),(.48,.57),(.54,.67),(.48,.77),(.37,.75),(.29,.84)],.399,.55)
    face([(.68,.52),(.73,.66),(.86,.62),(.92,.68),(.94,.80),(.80,.82),(.76,.71)],.352)
    if width > 20:
        crack = [p(.36,.43),p(.43,.46),p(.43,.61),p(.51,.64),p(.56,.79)]
        canvas.polyline(crack, pal.fungal(.306,.03,.65))
        canvas.polyline([p(.43,.60),p(.36,.69),p(.34,.77)], pal.fungal(.326,.03,.60))
    return Image.fromarray(canvas.a)


def bog_leaves(width, height, seed, pal):
    """几片卷舌状沼叶从同一块湿根冒出，下面的叶子压在岸石旁。"""
    canvas = oscarkit.canvas.Canvas(width+2,height+2)
    rng = random.Random(seed)

    def leaf(point):
        x, y = point
        return ((x+.5)*width,y*height)

    for i in range(6):
        start = rng.uniform(-.12,.14), .99
        direction = (-1,1,-1,1,1,-1)[i]
        reach = direction * rng.uniform(.22,.47)
        tip = rng.uniform(.05,.55)
        hook = reach + direction*.06
        upper = curve(start, (start[0] + reach*.13,.67,reach*.63,tip-.25,reach,tip),
                      (hook,tip+.06,reach*.84,tip+.18,reach*.89,tip+.21))
        membrane = curve(upper[-1], (reach*.63,tip+.11,reach*.51,tip+.34,start[0]+.016,.985))
        canvas.poly(pixels([leaf(pt) for pt in upper+membrane]),
                    pal.fungal(.353 + i*.017,.025,.96,blush=.03))
        rim = curve(upper[-1],(reach*.90,tip+.12,reach*.34,tip+.23,start[0]+.021,.96))
        canvas.poly(pixels([leaf(pt) for pt in upper+rim]),pal.fungal(.49+i*.013,.02,.96,blush=.05))
        if i in (1,4):
            edge = curve((reach*.72,tip+.06),(reach*.53,tip+.09,reach*.34,tip+.25,reach*.35,tip+.37))
            canvas.polyline(pixels([leaf(pt) for pt in edge]),pal.fungal(.571,.02,.77,blush=.53))
    canvas.poly(pixels([leaf(pt) for pt in ((-.25,.99),(-.15,.91),(-.03,.91),(.07,.87),
                                            (.14,.91),(.26,.99),(.15,1.03),(-.14,1.03))]),
                pal.fungal(.326,.02,.92))
    return Image.fromarray(canvas.a)


def set_bog_props(layer, pal, pieces):
    for x, base, w, h, kind, seed in pieces:
        sprite = bog_stone(w,h,seed,pal) if kind == "stone" else bog_leaves(w,h,seed,pal)
        paste_wrap(layer,sprite,x-sprite.width//2,base-h)


def islands(pal, objects, bank, haze, detail, water_only=None):
    layer = blank()
    plants = blank()
    footholds = []
    for index, (x,y,w,h,kind,bend,flip,light) in enumerate(objects):
        spr, anchor = mushroom(w,h,kind,bend,flip,pal,index + round(haze*997),haze,detail,light)
        paste_wrap(plants,spr,x-anchor,y-h)
        # 从每株菌实际的落脚像素取泥滩范围，斜菌的脚也能落在泥上。
        columns = np.flatnonzero(np.asarray(spr.getchannel("A"))[h+1:h+4].any(axis=0))
        left = x-anchor+int(columns[0])-6-index%5
        right = x-anchor+int(columns[-1])+7+index%3
        footholds.append((left,right,y))

    # 岛只沿各丛的根脚连起来，之间留出平水。
    patches = []
    for left, right, y in sorted(footholds):
        if patches and left <= patches[-1][1]:
            old_left, old_right, top, bottom = patches[-1]
            patches[-1] = (old_left,max(old_right,right),min(top,y),max(bottom,y))
        else:
            patches.append((left,right,y,y))
    for i, (left, right, top, bottom) in enumerate(patches):
        middle = (left+right)*.5
        y = min(top, bank)
        island = curve((left,bottom+3),
                       (left+10,bottom+3,left+12,y+1,middle-7,y+1),
                       (middle+10,y-1,right-16,bottom+1,right,bottom+3),
                       (right-7,bottom+6,left+12,bottom+6,left,bottom+3))
        for dx in (-W,0,W):
            polygon(ImageDraw.Draw(layer), [(px+dx,py) for px,py in island],
                    pal.fungal(.372 if detail == 2 else .495,haze,.91))
        if detail:
            for x, spread, blush in ((left+12,11+i%7,.09),(right-15,11+i%5,.34),(middle-10,12-i%4,.08)):
                mat = curve((x-spread,y+3),
                            (x-spread*.7,y+1,x-spread*.6,y-4,x-spread*.3,y-3),
                            (x-2,y-2,x+1,y-6,x+6,y-2),
                            (x+9,y-2,x+spread*.64,y+2,x+spread,y+3),
                            (x+spread*.22,y+5,x-spread*.43,y+3,x-spread,y+3))
                for dx in (-W,0,W):
                    polygon(ImageDraw.Draw(layer), [(px+dx,py) for px,py in mat],
                            pal.fungal(.56,haze,.87,blush=blush))
                if detail == 2:
                    lobe = curve((x-spread*.48,y+1),
                                 (x-spread*.3,y-1,x+1,y-1,x+3,y-3),
                                 (x+6,y-2,x+4,y,x+spread*.67,y+1),
                                 (x+spread*.1,y+2,x-3,y+3,x-spread*.48,y+1))
                    for dx in (-W,0,W):
                        polygon(ImageDraw.Draw(layer), [(px+dx,py) for px,py in lobe],
                                pal.fungal(.614,haze,.70,blush=.72))
    if detail == 2:
        set_bog_props(plants,pal,(
            (19,178,34,13,"leaf",32),(34,180,23,11,"stone",15),(71,181,37,16,"stone",35),
            (87,182,25,17,"leaf",61),(152,184,29,20,"leaf",26),(179,184,31,12,"stone",9),
            (351,182,37,17,"leaf",53),(382,183,31,13,"stone",22),(429,183,30,21,"leaf",50),
            (462,180,22,9,"stone",81),(615,182,30,18,"leaf",19),(701,184,32,16,"stone",42),
            (829,182,31,23,"leaf",52),(933,182,40,14,"stone",80),
        ))
    if water_only is not None:
        reflected_water(layer, water_only, plants, bank, 37 + bank)
    # 湿线随菌脚之间低矮泥滩的边缘转折，只偶尔出现一段长亮边。
    for left,right,_,bottom in patches:
        span = right-left
        curve_points = curve((left+6,bottom+3),
                             (left+span*.26,bottom+4,left+span*.48,bottom+2,left+span*.65,bottom+3),
                             (left+span*.75,bottom+3,left+span*.76,bottom+2,left+span*.87,bottom+3))
        for dx in (-W,0,W):
            line(ImageDraw.Draw(layer),[(x+dx,y) for x,y in curve_points],
                 pal.fungal(.655,haze,.61,blush=.29))
    layer.alpha_composite(plants)
    return layer


def ground_y(x):
    return np.rint(GROUND + periodic(x + 35,1.25,.75,.32)).astype(int)


def main_layer(pal):
    layer = blank()
    ink = ImageDraw.Draw(layer)
    edge = ground_y(np.arange(W))
    colors = [pal.fungal(light,.04,.74,blush=blush) for light, blush in (
        (.647,.19),(.614,.12),(.563,.06),(.527,.14),(.494,.22),(.467,.10),
    )]
    for x, top in enumerate(edge):
        depths = [0,2,4,8,15,24,H]
        ripple = periodic(x + 161,1.55,1.36,1.08)
        for k in range(6):
            offset = 0 if k == 0 else round(ripple * min(k/3,1.))
            y0 = top + depths[k] + offset
            y1 = top + depths[k+1] + round(ripple * min((k+1)/3,1.))
            ink.line((x,y0,x,y1),fill=colors[k])

    rng = random.Random(211)
    for left, right in ((8,164),(307,470),(559,687),(814,930)):
        for i in range(round((right-left)/5)):
            x = rng.randint(left,right)
            y = int(edge[x]) + rng.randint(3,23)
            span = rng.randint(3,17)
            height = rng.randint(1,4)
            shade = .536 - .004 * (y-228) + rng.uniform(-.033,.032)
            blush = (.08,.21,.65,.34,.08)[i%5]
            polygon(ink, ((x-span,y+1),(x-span*.54,y-height),(x+span*.24,y-height-.5),(x+span,y),
                          (x+span*.62,y+height*.5),(x-span*.34,y+height)),
                    pal.fungal(shade,.06,.65,blush=blush))
        for _ in range(3):
            x = rng.randint(left,right)
            y = int(edge[x]) + rng.randint(6,15)
            path = curve((x,y),(x+5,y+1,x+5,y+6,x+10,y+5),(x+15,y+3,x+13,y+10,x+23,y+9))
            line(ink,path,pal.fungal(.443,.04,.62))
            line(ink,[(a,b-1) for a,b in path[4:17]],pal.fungal(.57,.04,.61))

    # 低矮菌耳与路缘相接，开阔处保留连续、可踩的亮面。
    for i, (x,w,h,kind,flip) in enumerate((
        (72,27,18,"tongue",1),(84,18,14,"fan",-1),(132,18,9,"tongue",-1),
        (321,17,11,"bell",-1),(333,24,17,"tongue",1),(450,25,14,"fan",-1),
        (548,42,23,"fan",-1),(579,20,12,"tongue",1),(761,25,14,"bell",1),
        (902,24,17,"tongue",-1),(915,15,12,"fan",1),
    )):
        sprite, anchor = mushroom(w,h,kind,flip*2,flip,pal,612+i,.02,1,-.022)
        paste_wrap(layer,sprite,x-anchor,int(edge[x])-h)
    props = ((21,2,29,12,"stone",84),(42,4,37,21,"leaf",43),(111,2,28,10,"stone",54),
             (318,2,26,12,"leaf",13),(359,3,34,18,"stone",8),(381,4,30,20,"leaf",4),
             (458,2,34,10,"stone",12),(520,2,37,18,"leaf",16),(694,3,24,8,"stone",64),
             (808,3,33,22,"leaf",99),(915,3,28,15,"stone",59))
    set_bog_props(layer,pal,((x,int(edge[x])+dy,w,h,k,s) for x,dy,w,h,k,s in props))
    return layer


def foreground(pal):
    layer = blank()
    draw = ImageDraw.Draw(layer)
    x = np.arange(W)
    # 近处只出画框脚边，泥岸下垂的菌丝留可读的缺口。
    tops = np.maximum(242, 274 + periodic(x-16,13,8,4)).astype(int)
    for x_pos, top in enumerate(tops):
        if top < H:
            draw.line((x_pos,top,x_pos,H-1),fill=pal.fungal(.286,.04,.75))
            draw.line((x_pos,top,x_pos,top+3),fill=pal.fungal(.369,.04,.77))
    for i,(x,w,h,kind,flip) in enumerate(((2,63,35,"fan",1),(39,28,22,"tongue",1),(483,73,45,"tongue",-1),
                                          (448,37,28,"bell",1),(572,38,28,"fan",1),(806,49,34,"bell",-1))):
        sprite, anchor = mushroom(w,h,kind,5*flip,flip,pal,301+i,.025,2,-.091)
        paste_wrap(layer,sprite,x-anchor,H+1-h)
    return layer


def build(pal):
    flat_water = water(pal, 154)
    far = islands(pal,FAR,151,.68,0)
    middle_water = flat_water.copy()
    middle_water.alpha_composite(islands(pal,ISLETS,166,.31,1,flat_water))
    return {
        "sky": sky(pal),
        "ridge": ridge(pal),
        "far": far,
        "midfar": middle_water,
        "mid": islands(pal,GIANTS,179,.08,2,flat_water),
        "main": main_layer(pal),
        "front": foreground(pal),
    }


def chen_sprite():
    with Image.open(CHEN) as sheet:
        return sheet.convert("RGBA").crop((7*68,0,8*68,sheet.height))


def spores(pal, cam_x):
    layer = blank(SW)
    draw = ImageDraw.Draw(layer)
    rng = random.Random(5721)
    for cx,cy,dx,dy,n in ((99,111,55,30,11),(266,86,76,42,13),(389,126,60,37,12),(451,67,31,43,8)):
        for i in range(n):
            x = round((rng.gauss(cx,dx*.50) - cam_x*.53) % 538 - 2)
            y = round(rng.gauss(cy,dy*.60))
            draw.point((x,y),fill=pal.spore(i % 4 == 0))
            if i == 3:
                draw.point((x,y+1),fill=pal.spore(False))
    return layer


def compose(layers, pal, cam_x, chen_x):
    """用和场景相同的相对卷动速度叠成 480×270，晨在主层与前景之间。"""
    frame = blank(SW)
    for key, scale in SCROLL.items():
        layer = layers[key]
        if key == "main":
            frame.alpha_composite(spores(pal,cam_x))
        if key == "front" and chen_x is not None:
            height = int(ground_y(cam_x+chen_x))
            shadow = [(chen_x+x,height+y) for x,y in ((-13,2),(-8,0),(1,0),(8,1),(11,2),(2,3),(-9,3))]
            polygon(ImageDraw.Draw(frame), shadow, pal.fungal(.584,.04,.63))
            frame.alpha_composite(chen_sprite(),(chen_x-28,height-56))
        if scale:
            src = np.roll(np.asarray(layer),-round(cam_x*scale),axis=1)[:,:SW]
            layer = Image.fromarray(src)
        frame.alpha_composite(layer)
    return frame


def save_thumb(img, path):
    protected = json.loads((ROOT / "art" / "手改清单.json").read_text(encoding="utf-8"))["files"]
    if path.relative_to(ROOT).as_posix() in protected:
        raise ValueError(f"手改图不能覆盖：{path}")
    img.save(path)


def check_alpha(layers):
    for key, layer in layers.items():
        expected = (SW if key == "sky" else W,H)
        if layer.size != expected or set(np.unique(np.asarray(layer.getchannel("A")))) - {0,255}:
            raise ValueError(f"{key} 图层尺寸或透明度不符合规格")


def thumbs():
    target = PREVIEW / "thumbs"
    target.mkdir(parents=True, exist_ok=True)
    (PREVIEW / ".gdignore").touch()
    for key in PRESETS:
        pal = Palette(key)
        layers = build(pal)
        check_alpha(layers)
        img = compose(layers,pal,0,240)
        band = np.asarray(compose(layers,pal,0,None))[203:226,212:268,:3]
        light = srgb_to_oklab(band.reshape(-1,3))[:,0]
        print(f"{key}: 晨身后 L 中位 {np.median(light):.3f}")
        save_thumb(img,target / f"thumb_{key}.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="巨菌沼泽配色缩略稿")
    parser.add_argument("--thumbs",action="store_true",required=True)
    parser.parse_args()
    thumbs()
