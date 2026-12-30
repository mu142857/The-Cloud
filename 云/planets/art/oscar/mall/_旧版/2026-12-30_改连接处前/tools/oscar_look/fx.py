"""会动的东西登记在这里：画图时顺手记下位置，图里不画死；stir.py 出精灵和摆放，游戏里归 scripts/oscar_mall/stir.gd。
每条：[种类, x, y, 其余]。x、y 先是那张画布里的，stage.layers() 换成世界坐标"""
FX = []
def note(kind, x, y, *rest): FX.append([kind, int(round(x)), int(round(y)), *rest])
