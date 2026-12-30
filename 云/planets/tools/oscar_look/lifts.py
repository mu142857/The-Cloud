"""会动的电梯：轿厢（人后面一张、人前面一张）、配重、折叠闸（6 格）、楼层指针。尺寸和 scripts/oscar_mall/lift.gd 一致"""
import math
from .kit import K
from .parts import *
CABW, CABH, FLOOR, GATEW, GATEH, GATEN = 40, 80, 76, 46, 74, 6
def cab():
    c = room(CABW, CABH); c.rect(1, 6, 39, 76, "wood", 4.4); c.put(c.area([(3, 8), (37, 8), (35, 36), (6, 42)]), "wood", 5.6); c.rect(1, 6, 3, 76, "gold", 6); c.rect(37, 6, 39, 76, "gold", 3.4)
    for x in (4, 15, 26): c.rect(x, 12, x + 10, 48, "wood", 3.6); c.rect(x, 12, x + 10, 13, "wood", 2); c.rect(x, 47, x + 10, 48, "wood", 7); c.rect(x + 9, 12, x + 10, 48, "wood", 6)
    c.rect(3, 50, 37, 53, "gold", 6); c.rect(3, 50, 37, 51, "gold", 9); c.rect(3, 53, 37, 76, "wine", 3.6); c.shade(c.area([(3, 76), (16, 53), (24, 53), (11, 76)]), 1); c.rect(3, 74, 37, 76, "gold", 5)
    c.rect(9, 6, 31, 9, "amber", 11); c.shade(c.area([(9, 9), (31, 9), (37, 30), (3, 30)]), 1.1); c.rect(29, 34, 34, 46, "gold", 5); c.rect(29, 34, 34, 35, "gold", 8.6)
    for k, y in enumerate((36, 40, 43)): c.rect(31, y, 33, y + 2, "amber", (11, 6, 6)[k])
    return c
def lid():
    c = room(CABW, CABH); c.rect(0, 0, 40, 6, "gold", 5.4); c.rect(0, 0, 40, 1, "gold", 9.4); c.rect(0, 5, 40, 6, "gold", 3); c.rect(16, 1, 24, 5, "gold", 7.6); c.rect(0, 6, 2, 76, "gold", 6.4); c.rect(38, 6, 40, 76, "gold", 3.6); c.rect(0, 76, 40, 80, "stone", 4); c.rect(0, 76, 40, 77, "gold", 9); c.rect(0, 79, 40, 80, "stone", 1.6)
    for k in range(3): c.rect(3 + k * 2, 8, 4 + k * 2, 76, "gold", 6 - k)
    return c
def weight():
    c = room(8, 34); c.rect(0, 0, 8, 34, "stone", 3.4); c.rect(0, 0, 2, 34, "stone", 6); c.rect(6, 0, 8, 34, "stone", 2); c.rect(2, 0, 6, 3, "gold", 7); c.rect(0, 16, 8, 18, "gold", 5); return c
def gate():
    c = room(GATEW * GATEN, GATEH)
    for f in range(GATEN):
        o = f * GATEW; w = 43 * (1 - f / (GATEN - 1)) + 9 * f / (GATEN - 1); n = 5; xs = [o + 1 + (w - 2) * k / n for k in range(n + 1)]; c.rect(o, 0, o + GATEW, 3, "gold", 4.6); c.rect(o, 0, o + GATEW, 1, "gold", 8)
        for a, b in zip(xs, xs[1:]):
            for y in (6, 40): c.line([(a, y), (b, y + 30)], "gold", 5.4); c.line([(a, y + 30), (b, y)], "gold", 4)
        for k, x in enumerate(xs): c.rect(round(x), 3, round(x) + 2, GATEH, "gold", 4.4); c.rect(round(x), 3, round(x) + 1, GATEH, "gold", 7.4)
        c.rect(round(xs[-1]) - 1, 32, round(xs[-1]) + 2, 42, "gold", 9.4)
    return c
