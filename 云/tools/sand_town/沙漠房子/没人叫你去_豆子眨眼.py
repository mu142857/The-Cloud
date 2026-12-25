"""豆子眨眼：没人叫你去 里用的两张小图，只有眼睛那几格，盖在他原来的图上。照他自己脸上的颜色补，不改他的图。
  豆子_挤眼.png    2 格 80×68：站着的 idle 第 0、1 格，闭一只（她去过烟囱以后，街上碰见时用）
  豆子_蹲着_眨.png 1 格 34×34：蹲着的那张，两只一起闭
出在 云/art/sand_town/沙漠房子/待审/没人叫你去/。他的图（characters/sand_kid、豆子_蹲着）换了要重跑。"""
from pathlib import Path; from PIL import Image; import numpy as np
R=Path(__file__).resolve().parents[4]; 出=R/'云/art/sand_town/沙漠房子/待审/没人叫你去'
def 眼(a):
    """找眼珠：最深的那几格，两团，左右分开。返回 [(x0,y0,x1,y1)]"""
    深=(a[...,3]>0)&(a[...,:3].astype(int).sum(-1)<100); ys,xs=np.nonzero(深); 切=np.sort(np.unique(xs)); 缝=np.nonzero(np.diff(切)>1)[0]; assert len(缝)==1,切; m=切[缝[0]]
    return [(int(xs[k].min()),int(ys[k].min()),int(xs[k].max()),int(ys[k].max())) for k in (xs<=m,xs>m)]
def 闭(a,哪):
    o=np.zeros_like(a)
    for i,(x0,y0,x1,y1) in enumerate(眼(a)):
        if i not in 哪: continue
        皮=a[y0-1,x0:x1+1]; o[y0:y1+1,x0:x1+1]=皮; o[y1,x0:x1+1]=a[y1,x1]; o[y1-1,x0 if i else x1]=a[y1,x1]                 # 眼皮照头上一格的脸色补平，底下一道弯弯的缝
    return o
kid=np.array(Image.open(R/'cloud_steam/art/patrol/sand_kid/sand_kid.png').convert('RGBA')); 蹲=np.array(Image.open(出/'豆子_蹲着.png').convert('RGBA'))
Image.fromarray(np.concatenate([闭(kid[:68,80*i:80*i+80],(1,)) for i in(0,1)],1)).save(出/'豆子_挤眼.png'); Image.fromarray(闭(蹲,(0,1))).save(出/'豆子_蹲着_眨.png')
if __name__=='__main__': print([眼(kid[:68,80*i:80*i+80]) for i in(0,1)],眼(蹲))
