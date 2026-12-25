"""绳子滑脱以后光着的桥桩：和 拴飞碟.py 的桩子同一根，不画绳子。python3 -B 桥桩_空.py → cloud_steam/art/newlook/tether/桥桩_空.png"""
from 拴飞碟 import *
图 = Image.fromarray(齐2(照(桩(3), 边=.9))).crop(桩框)
旧 = np.array(Image.open(STEAM / 'art/newlook/tether/桥桩.png').convert('RGBA'))[:, :48]; 新 = np.array(图); 一样 = (旧 == 新).all(-1)
print('和「松松搭着」那格一样的像素', round(一样.mean(), 3), '不一样的行', sorted({int(y) for y in np.nonzero(~一样)[0]})[::47])
图.save(STEAM / 'art/newlook/tether/桥桩_空.png')
