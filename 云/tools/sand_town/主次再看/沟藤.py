"""凉沟沟底两丛垂到她帽子跟前的黄绿藤：不删，收短一截。藤尖原样往上挪，上半截还是原来的，中间沿着叶子错开着接。
只动石头下沿以下那个方框；石头、梯子、水、旁边的藤一格不碰。结果是两块主层的新图：沟/sand_lg_yao_main.png、沟/sand_lg_di_main.png。"""
import sys; from pathlib import Path; sys.dont_write_bytecode = True
import numpy as np; from PIL import Image; from scipy import ndimage as N
根 = Path(__file__).resolve().parents[4]; 游 = 根 / 'cloud_steam/art/newlook/areas'; 出 = 根 / '云/art/sand_town/主次再看/沟'
#      (方框左、右, 从哪行起往上收, 藤尖最低到哪行, 收几格)，沟里的坐标。上头那一截不动，接的那行正好在一大片叶子中间
丛 = [(1215, 1306, 2070, 2152, 34), (1166, 1238, 1928, 1976, 20)]
def 收(a, x0, x1, y0, y1, k):
    """接缝不走一条平线：每一列上下错几格"""
    b = a[y0 - 12:y1, x0:x1].copy(); h, w = b.shape[:2]; 错 = (12 + N.gaussian_filter1d(np.random.default_rng(5).uniform(-1, 1, w), 2) * 16).round().astype(int).clip(2, 24)
    for x in range(w): c = b[:, x].copy(); o = np.zeros_like(c); o[:h - k] = c[k:]; o[:错[x]] = c[:错[x]]; a[y0 - 12:y1, x0 + x] = o
    m = a[y0 - 12:y1, x0:x1]; l, n = N.label(m[..., 3] > 0, np.ones((3, 3))); return n
if __name__ == '__main__':
    yao, di = (np.array(Image.open(游 / n / 'main.png').convert('RGBA')) for n in ('sand_lg_yao', 'sand_lg_di')); print(yao.shape, di.shape); H = 1040; 全 = np.zeros((H + di.shape[0], 1760, 4), np.uint8); 全[:min(H, len(yao)), :yao.shape[1]] = yao[:H]; 全[H:, :di.shape[1]] = di; 旧 = 全.copy()
    for x0, x1, y0, y1, k in 丛: print('剩几片', 收(全, x0 - 1000, x1 - 1000, y0 - 1040, y1 - 1040, k))
    出.mkdir(parents=True, exist_ok=True); 新 = yao.copy(); 新[:H] = 全[:min(H, len(yao)), :yao.shape[1]]; Image.fromarray(新).save(出 / 'sand_lg_yao_main.png'); Image.fromarray(全[H:]).save(出 / 'sand_lg_di_main.png')
    if len(sys.argv) > 1: q = np.concatenate([旧[850:1150, 120:420], 全[850:1150, 120:420]], 1); W = Image.new('RGBA', (600, 300), (150, 190, 150, 255)); W.alpha_composite(Image.fromarray(q)); W.resize((1500, 750), 0).convert('RGB').save(sys.argv[1])
