"""出交付图：警察三套对照、居民三个方向对照（4 倍），每个方向一张 480×270 场景，抓人验证，单张 1 倍图。"""
from kit import *
import police as PO, folk as FO
TOWN = os.path.normpath(HERE+'/../../art/sand_town/陶瓦镇/_preview/整个镇子.png')
def scene(x, y, foot, who, name, face=None):
    im = Image.open(TOWN).convert('RGBA').crop((x, y, x+480, y+270)); px = im.load()
    for w, X, flip in who:
        i = ref('octo') if w == 'octo' else w().im(); b = i.getbbox(); i = i.crop(b)
        if flip: i = i.transpose(Image.FLIP_LEFT_RIGHT)
        feet = [k for k in range(i.width) if i.getpixel((k, i.height-1))[3]]
        for k in range(max(0, X+feet[0]-2), min(479, X+feet[-1]+3)):                         # 脚底一条影子
            for j, f in ((0, .72), (1, .82)): r, g, bb, a = px[k, foot+j]; px[k, foot+j] = (int(r*f), int(g*f), int(bb*f), a)
        im.alpha_composite(i, (X, foot-i.height+1))
    os.makedirs(OUT+'/场景', exist_ok=True); im.convert('RGB').save(f'{OUT}/场景/{name}.png'); im.resize((1920, 1080), 0).convert('RGB').save(f'{OUT}/场景/{name}_4倍.png')
def compare(ALL, titles, roles, path, k=4):
    W, H = 96, 84; n = max(len(v) for v in ALL.values()); LW = 0; o = Image.new('RGB', (((n+1)*W+20)*k, (H*k+92)*len(ALL)+20), (244, 236, 226)); d = ImageDraw.Draw(o); y = 14
    for key, fs in ALL.items():
        t, sub = titles[key]; d.text((20, y), t, fill=(60, 42, 44), font=font(28)); d.text((20+d.textlength(t, font=font(28))+20, y+8), sub, fill=(120, 90, 84), font=font(18)); y += 42
        r = Image.new('RGBA', ((n+1)*W+10, H), (205, 165, 140, 255)); ImageDraw.Draw(r).rectangle([0, 77, r.width, H], fill=(150, 92, 84, 255)); xs = []
        for i, f in enumerate(fs+(None,)*(n-len(fs))):
            if f: r.alpha_composite(f().im(), (5+i*W, 2)); xs.append(5+i*W+46)
        oc = ref('octo'); r.alpha_composite(oc, (n*W+16, 77-oc.height)); o.paste(r.resize((r.width*k, H*k), 0).convert('RGB'), (20, y)); y += H*k+4
        for x, l in zip(xs+[n*W+46], roles+['章鱼（主角）']): d.text((20+x*k, y+12), l, fill=(90, 64, 60), font=font(18), anchor='mm')
        y += 46
    o.save(path)
if __name__ == '__main__':
    compare(PO.ALL, {'甲虫': ('一、甲虫', '全黑。低、往前压，背上一级一级的甲片，楔形盔。胳膊从最上面那片甲底下伸出来'), '立碑': ('二、立碑', '黑加青绿。直背、平顶、方肩，像一排立着的石碑'),
                     '沉球': ('三、沉球', '黑加骨白。身子是一只铁舱，头是陷在领圈里的炮塔，两条大铁臂')}, ['巡逻的', '查人的', '管事的'], OUT+'/对照_警察三套_4倍.png')
    compare(FO.ALL, {'动物': ('一、红土地上的动物', '一家一个物种，每种都有一样地球上没有的：瓦长在背上、四只眼、耳朵当背带'), '层岩': ('二、层岩', '一年长一层：小孩两层，背瓦的老人九层。硬层支出来，软层凹进去'),
                     '借壳': ('三、借壳', '身子是一团软的，捡到什么住什么：瓦筒、缺口茶杯、大水缸、双耳罐')}, ['看窑的爸爸', '他家小孩', '面铺老板娘', '背瓦的'], OUT+'/对照_居民三方向_4倍.png')
    A, L, B = FO.ALL['动物'], FO.ALL['层岩'], FO.ALL['借壳']; b, t, o = PO.ALL['甲虫'], PO.ALL['立碑'], PO.ALL['沉球']
    scene(2270, 466, 205, [(b[2], 26, 0), (b[1], 138, 0), ('octo', 236, 0), (b[0], 318, 1), (b[0], 398, 1)], '警察一_甲虫')
    scene(2530, 246, 205, [(t[0], 22, 0), (t[0], 76, 0), (t[2], 158, 0), (t[1], 262, 0), ('octo', 372, 0)], '警察二_立碑')
    scene(3020, 466, 205, [(o[0], 18, 0), ('octo', 112, 0), (o[1], 200, 1), (o[2], 300, 1), (o[0], 398, 1)], '警察三_沉球')
    scene(2270, 466, 205, [(A[2], 70, 0), (A[0], 168, 0), (A[1], 262, 0), ('octo', 316, 0), (A[3], 404, 0)], '居民一_动物')
    scene(2640, 466, 205, [(L[2], 26, 0), (L[1], 126, 0), (L[0], 180, 0), ('octo', 262, 0), (L[3], 380, 0)], '居民二_层岩')
    scene(3420, 466, 205, [(B[2], 22, 0), (B[1], 128, 0), (B[0], 180, 0), ('octo', 258, 0), (B[3], 344, 0)], '居民三_借壳')
    scene(2270, 466, 205, [(B[2], 60, 0), (B[1], 150, 0), ('octo', 190, 0), (o[0], 278, 1), (B[3], 384, 0)], '推荐组合_沉球加借壳')
    I = [PO.grab(k) for k in PO.ALL]; lineup(I, 5, labels=['甲虫：两臂从背甲底下伸出来', '立碑', '沉球：两只大手合抱']).convert('RGB').save(OUT+'/警察_抓着章鱼拖走_5倍.png')
    os.makedirs(OUT+'/单张', exist_ok=True)
    for G, R in ((PO.ALL, ['巡逻', '查人', '管事']), (FO.ALL, ['爸爸', '小孩', '老板娘', '背瓦的'])):
        for k, fs in G.items():
            for f, r in zip(fs, R): f().im().save(f'{OUT}/单张/{k}_{r}.png')
