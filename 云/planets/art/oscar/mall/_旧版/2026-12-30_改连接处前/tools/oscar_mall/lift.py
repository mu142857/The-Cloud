"""会动的电梯：轿厢（人后面一张、人前面一张）、配重、折叠闸门（6 格，关着 → 收到左边）。井架画在 west.lift_cage。脚底对齐图的倒数第 4 行"""
from .kit import Can
CABW, CABH, FLOOR = 40, 80, 76
def cab():
    c = Can(CABW, CABH); c.rect(1, 6, 39, 76, "copper", 2.6); c.poly([(3, 8), (37, 8), (35, 34), (6, 40)], "copper", 4.2); c.rect(1, 6, 3, 76, "copper", 5); c.rect(36, 6, 39, 76, "copper", 1.6)
    for x in (13, 26): c.rect(x, 10, x + 1, 62, "copper", 1.4); c.rect(x + 1, 10, x + 2, 62, "copper", 5)
    c.rect(3, 50, 37, 52, "copper", 7); c.rect(3, 52, 37, 53, "copper", 1.4); c.rect(3, 62, 37, 76, "wood", 2.2); c.rect(3, 62, 37, 63, "wood", 4.2)      # 扶手、踢脚
    c.poly([(9, 6), (31, 6), (28, 11), (12, 11)], "amber", 13, True); c.pool(20, 14, 16, 12, 1.4, 2); c.grain(3, 10, 37, 62, .7, (6, 9), .3, 3)
    c.rect(29, 34, 34, 46, "iron", 2); c.rect(29, 34, 34, 35, "iron", 5)
    for k, y in enumerate((36, 39, 42)): c.rect(31, y, 33, y + 2, "amber", (12, 6, 6)[k], True)
    return c
def cab_front():
    c = Can(CABW, CABH); c.rect(0, 0, 40, 6, "copper", 4); c.rect(0, 0, 40, 1, "copper", 8); c.rect(0, 5, 40, 6, "copper", 1.6); c.rect(17, 1, 23, 5, "copper", 7)
    c.rect(0, 6, 2, 76, "copper", 5); c.rect(38, 6, 40, 76, "copper", 2.4); c.rect(0, 76, 40, 80, "iron", 3); c.rect(0, 76, 40, 77, "copper", 8); c.rect(0, 79, 40, 80, "iron", 1)
    for k in range(3): c.rect(3 + k * 2, 8, 4 + k * 2, 76, "iron", 5 - k); c.rect(3, 22 + k * 20, 8, 23 + k * 20, "iron", 3)      # 收起来的闸
    return c
def weight():
    c = Can(8, 34); c.rect(0, 0, 8, 34, "iron", 3); c.rect(0, 0, 2, 34, "iron", 5); c.rect(6, 0, 8, 34, "iron", 1.6); c.rect(3, 0, 5, 3, "copper", 7)
    for y in (9, 17, 25): c.rect(0, y, 8, y + 1, "iron", 1)
    return c
GATEW, GATEH, GATEN = 46, 74, 6
def gate():
    """菱形格的折叠闸：竖条之间拉着斜撑，越收越密"""
    c = Can(GATEW * GATEN, GATEH)
    for f in range(GATEN):
        o = f * GATEW; w = 43 * (1 - f / (GATEN - 1)) + 9 * f / (GATEN - 1); n = 6; xs = [o + 1 + (w - 2) * k / n for k in range(n + 1)]
        c.rect(o, 0, o + GATEW, 3, "iron", 3); c.rect(o, 0, o + GATEW, 1, "iron", 5.6)
        for a, b in zip(xs, xs[1:]):
            for y in (8, 28, 48): c.line([(a, y), (b, y + 10)], "copper", 4.4); c.line([(a, y + 10), (b, y)], "copper", 3)
        for k, x in enumerate(xs): c.rect(round(x), 3, round(x) + 2, GATEH, "copper", 3.6); c.rect(round(x), 3, round(x) + 1, GATEH, "copper", 7 if k % 2 == 0 else 5.4)
        c.rect(round(xs[-1]) - 1, 32, round(xs[-1]) + 2, 40, "copper", 10)
    return c
