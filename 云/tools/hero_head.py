"""主角的头和帽子：先搭成立体的，再从同一个视角照下来，压成色阶。

头、脑袋后面垂着的那一坨、帽圈、帽檐都在同一套坐标里，所以帽子是真的套在头上，帽檐也真的绕着头一圈。
头的坐标：x 往他的左手边，y 往下，z 往脸朝的方向；原点在颅骨中间。单位是立绘里的一个像素。
"""
import numpy as np
from scipy import ndimage as ndi

LIGHT = np.array([-.5, -.62, .6])
LIGHT /= np.linalg.norm(LIGHT)
YAW, PITCH = np.radians(19), np.radians(9)              # 脸朝右偏一点，镜头比他略高
SKIN, FELT, BAND, BRIM = 1, 2, 3, 4
RING = (-13, 46, 51)                                    # 帽圈卡在哪个高度，左右、前后的半径（比那里的头大一圈）
TILT, ROLL = np.radians(9), np.radians(1)               # 帽子往前压、往一边歪


def _rot(a, i, j):
    m = np.eye(3)
    m[i, i] = m[j, j] = np.cos(a)
    m[i, j], m[j, i] = -np.sin(a), np.sin(a)
    return m


# 头 → 画面（x 右，y 下，z 朝镜头）
VIEW = _rot(PITCH, 1, 2).T @ _rot(YAW, 0, 2).T
REST = (0, 0, 0, 0)                                     # 姿势：多转几度、多低几度、往右歪几度、下巴张开几个像素
PIVOT = np.array([0, 78, -10.])                         # 头绕着脖子根转，所以头怎么动脖子都接得上
HAT = _rot(TILT, 1, 2).T @ _rot(ROLL, 0, 1)             # 帽子 → 头


def view(pose):
    a, b, c = np.radians(pose[:3])
    return _rot(c, 0, 1) @ _rot(PITCH + b, 1, 2).T @ _rot(YAW + a, 0, 2).T


def project(p, hat=False, pose=REST):
    p = np.array(p, float)
    if hat:
        p = HAT @ p + (0, RING[0], 0)
    return view(pose) @ (p - PIVOT) + VIEW @ PIVOT


def _ell(P, c, r):
    x, y, z = ((P[i] - c[i]) / r[i] for i in range(3))
    return (np.sqrt(x * x + y * y + z * z) - 1) * min(r)


def _join(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def neck(P):
    return _ell(P, (0, 80, -10), (25, 60, 24))


def face_only(P, jaw=0):
    d = _ell(P, (0, -2, 0), (43, 41, 48))                               # 颅骨
    d = _join(d, _ell(P, (0, 24, -46), (37, 41, 39)), 14)               # 章鱼的外套膜：软的，垂在脑后
    d = _join(d, _ell(P, (0, 38 + jaw, 18 - jaw * .3), (30, 26, 27)), 18)                # 下巴
    for s in (-1, 1):
        d = _join(d, _ell(P, (s * 21, 19, 36), (13, 11, 9)), 7)         # 眼睛是鼓出来的
    return d


def skull(P, jaw=0):
    return _join(face_only(P, jaw), neck(P), 5)


def crown(P):
    x, y, z = P
    t = np.clip(-y / 46, 0, 1.3)
    pinch = 1 - .30 * t * np.clip(z / 46 + .25, 0, 1)                   # 前头捏扁
    a, b = RING[1] * (1 - .10 * t) * pinch, RING[2] * (1 - .13 * t)
    side = (np.sqrt((x / a) ** 2 + (z / b) ** 2) - 1) * 40
    top = -y - (45 - 11 * np.exp(-(x / 10) ** 2) * np.clip(1.1 - np.abs(z) / 60, 0, 1) - 5 * (z / 50) ** 2 - 4 * (x / 40) ** 2)
    return np.maximum(_join(side, top, -7), y - 1)


def brim(P, th):
    x, y, z = P
    r = np.sqrt((x / 66) ** 2 + (z / np.where(z > 0, 72, 67)) ** 2)
    curve = -9 * (x / 66) ** 2 + np.where(z > 0, 7, -5) * (z / 70) ** 2      # 两边翘，前头压下来
    return np.maximum(np.maximum(np.abs(y - curve) - th, (r - 1) * 60), (.55 - r) * 60)


def render(w, h, ox, oy, k=1., hat=True, th=1.5, pose=REST):
    """返回 材质、亮度 0~1、有没有被帽子挡住光、帽子坐标、头坐标、哪里是脖子。k = 缩放。"""
    zs = np.arange(96, -100, -1 / k * .5 if k < 1 else -1.)
    Y, X = np.mgrid[0:h, 0:w]
    S = np.stack(np.broadcast_arrays(((X - ox) / k)[None], ((Y - oy) / k)[None], zs[:, None, None])).astype(np.float32)
    if pose != REST:
        S -= (VIEW @ PIVOT)[:, None, None, None].astype(np.float32)
    head = np.tensordot(view(pose).T.astype(np.float32), S, 1)
    if pose != REST:
        head += PIVOT[:, None, None, None].astype(np.float32)
    hp = head.copy()
    hp[1] -= RING[0]
    hp = np.tensordot(HAT.T.astype(np.float32), hp, 1)
    fs = [skull(head, pose[3])]
    if hat:
        fs += [crown(hp), brim(hp, th)]
        # 帽子里头的那部分头顶不会从帽子里戳出来
        fs[0] = np.where((hp[1] < -1) & (fs[0] < 0), np.maximum(fs[0], fs[1] + 2), fs[0])
    F = np.stack(fs)
    f = F.min(0)
    hit = (f < 0).any(0)
    i = (f < 0).argmax(0)
    yy, xx = np.mgrid[0:h, 0:w]
    part = F.argmin(0)[i, yy, xx]
    mat = np.where(hit, np.array([SKIN, FELT, BRIM])[part], 0)
    hq, pq = hp[:, i, yy, xx], head[:, i, yy, xx]
    mat = np.where((mat == FELT) & (hq[1] > -11), BAND, mat)
    # 法线：各部分自己的梯度
    dz = zs[1] - zs[0]
    n = np.zeros((3, h, w))
    for p in range(len(fs)):
        g = ndi.gaussian_filter(fs[p], .8 if p == 0 else 1.6 * min(k * 1.5, 1))
        sel = part == p
        gz, gy, gx = np.gradient(g, dz, 1 / k, 1 / k)
        for a, G in enumerate((gx, gy, gz)):
            n[a][sel] = G[i, yy, xx][sel]
    n /= np.linalg.norm(n, axis=0) + 1e-6
    lit = np.einsum('i,ixy->xy', LIGHT, n)
    # 影子：从每一点往光那边走，撞上帽子就是背光
    sh = np.zeros((h, w), bool)
    if hat:
        solid = np.minimum(fs[1], fs[2]) < 0
        for q in np.arange(4, 90, 1.):
            a = np.round(xx + LIGHT[0] * q * k).astype(int)
            b = np.round(yy + LIGHT[1] * q * k).astype(int)
            c = np.round(i + LIGHT[2] * q / dz).astype(int)
            ok = (a >= 0) & (b >= 0) & (c >= 0) & (a < w) & (b < h) & (c < len(zs))
            j = np.clip(c, 0, len(zs) - 1), np.clip(b, 0, h - 1), np.clip(a, 0, w - 1)
            sh |= ok & solid[j]
        sh &= hit & (mat != FELT) & (mat != BAND)
    nk = hit & (mat == SKIN) & (neck(pq) < face_only(pq, pose[3]))
    return mat, lit, sh, hq, pq, nk
