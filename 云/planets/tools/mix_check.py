#!/usr/bin/env python3
"""几十样声音放在一起：挑七处最热闹的，照真的位置和分贝排三十秒，算同时响几样、谁盖住谁、低音撞不撞。python3 -B tools/mix_check.py [试听存哪]
哪样声音多响照各个脚本里的数；她怎么走、多久碰一件东西是照地图上的疏密估的，不是录下来的。让谁、压谁读 data/mix.json，和 scripts/mix.gd 一样算。"""
import json, sys, math, wave
from pathlib import Path
import numpy as np
import ambience_check as A
R = Path(__file__).resolve().parents[1]; S = 22050; 长 = 30; N = S * 长; M = json.loads((R / "data/mix.json").read_text()); B = A.B; W = {}; 步 = 1024; 起风 = 0      # 从风的第几秒听起
lin = lambda d: 10 ** (np.asarray(d) / 20); ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def 读(n):
    if n not in W:
        w = wave.open(str(R / f"audio/sfx/{n}.wav")); a = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1) / 32768; r = w.getframerate()
        if r != S:
            X = np.fft.rfft(a); m = round(len(a) * S / r); Y = np.zeros(m // 2 + 1, complex); k = min(len(X), len(Y)); Y[:k] = X[:k]; a = np.fft.irfft(Y, m) * m / len(a)
        W[n] = a
    return W[n]
T = np.arange(N) / S
def 单(o, n, t, db, p=1.):
    a = 读(n); a = a if p == 1 else np.interp(np.arange(0, len(a) - 1, p), np.arange(len(a)), a); i = int(t * S); j = min(N, i + len(a))
    if i < N: o[i:j] += a[:j - i] * lin(db)
def 圈(n, 量): a = 读(n); return np.take(a, np.arange(N) % len(a)) * 量
def 走(种, 从=0, 到=30, 隔=.36, db=-14): return [(f"step_{种}{i % 5}", 从 + i * 隔 + (i * 7 % 5) * .012, db - (i * 3 % 4) * .6, 1 + (i * 5 % 7 - 3) * .02) for i in range(int((到 - 从) / 隔))]
def 来(中, 宽, 高=1.): return 高 * ss(1 - np.abs(T - 中) / 宽)
鼓 = lambda db: [("drum_轻" if k < 2 else "drum_重", 1 + r * 8.5 + h, db, 1) for r in range(4) for k, h in enumerate((.3, .8, 1.4))]
吼 = lambda 起, db: [("drinker_roar", 起 + 9.5 * k, db, 1) for k in range(4) if 起 + 9.5 * k < 30]
# 名字: 站在哪, 时段, 一下子的 [(声音, 第几秒, 分贝, 快慢)], 一直转的 [(声音, 每一刻几成, 分贝)], 飞碟多近
处 = {
 "集市晌午": ((8250, 273), 1, 鼓(-7) + 走("石", 0, 11) + 走("石", 19, 30) + [("clay_bell", 9 + d, -6, 1.35) for d in (0, .14, .28)] + [("goose_honk", 4.2, -6, 1), ("cup_clink", 2.1, -21, 1), ("wood_knock", 3.6, -24, 1), ("basket_rub", 5.5, -23, 1), ("cup_set", 7.3, -20, 1), ("lift_creak", 8, -19, .95), ("wood_knock", 8.9, -9, .85), ("pat", 12.2, -6, 1), ("nav_alert", 16.5, -6, 1), ("pickup", 21, -6, 1), ("lid_clink", 22.4, -6, 1), ("tools_clink", 24, -24, 1), ("cup_clink", 26, -21, 1), ("goose_honk", 27.5, -6, 1.04)], [], 来(14, 5)),
 "西街桌子边": ((6600, 377), 1, 鼓(-13) + 走("石", 0, 12) + [("clay_bell", 7 + d, -6, .9) for d in (0, .32)] + [("cough", 3, -6, 1), ("chair_drag", 4.5, -6, 1), ("jar_thump", 5.2, -6, 1), ("cart_seam0", 8, -6, 1), ("cart_seam1", 9, -6, 1), ("cart_seam2", 10, -6, 1), ("pat", 11, -6, 1), ("pat", 11.12, -6, 1), ("pat", 11.25, -6, 1), ("pat", 11.4, -6, 1), ("bowl_set", 17, -6, 1), ("pickup", 20, -6, 1), ("small_click", 22, -6, 1), ("wood_knock", 24, -24, 1), ("cup_clink", 25, -21, 1)], [], 来(13, 6)),
 "赶集路口": ((5150, 405), 1, 走("沙", 0, 9) + 走("沙", 20, 30) + [("clay_bell", 6, -6, 1), ("saddle_shake", 3, -16, 1), ("crab_walk", 19, -8, 1), ("branch_shift", 1.4, -24, 1), ("branch_shift", 1.8, -24, 1), ("branch_shift", 2.1, -24, 1), ("branch_shift", 2.3, -26, 1), ("cup_set", 4, -20, 1), ("jar_thump", 9.6, -6, 1), ("lid_clink", 10.2, -6, 1), ("cough", 17.5, -6, 1), ("branch_shift", 22, -24, 1), ("pat", 24, -24, 1)], [], 来(13, 6)),
 "老槐树下": ((560, 400), 1, 走("土", 0, 10) + 走("土", 18, 30) + [("clay_bell", 8, -6, .62), ("clay_bell", 2, -12, 1), ("slurp", 3.2, -6, 1), ("slurp", 21, -6, 1), ("cup_set", 4, -10, 1), ("cup_set", 5, -20, 1), ("cup_set", 5.2, -20, 1), ("cup_set", 5.4, -20, 1), ("crumbs", 5.6, -20, 1), ("branch_shift", 6.5, -24, 1), ("bowl_set", 9.4, -6, 1), ("goose_honk", 22.5, -7, 1), ("pat", 25, -6, 1), ("box_pop", 27, -6, 1)], [("clay_spin", 来(24, 5), -16)], 来(13, 6)),
 "暗渠等吼声": ((1500, -1120), 1, 吼(5.5, -14) + 走("湿", 0, 5.2) + 走("湿", 9.8, 14.6) + 走("湿", 19.5, 24) + [("lift_drip", .8 + 3.2 * k, -24, .72) for k in range(9)] + [("clay_bell", 2.4 + 6.4 * k, -26, 1) for k in range(5)] + [("flood_drip%d" % (k % 3), 1.5 + 2.3 * k, -16, 1) for k in range(5)] + [("wire_scrape", 10.5, -6, 1), ("tools_clink", 12, -6, 1), ("pat", 15.2, -6, 1), ("rope_throw", 20.5, -6, 1), ("splash_in", 22, -10, 1)], [("flood_run", 来(14, 3), -14), ("flood_lap", 来(19, 6), -14), ("flood_fall", 来(25, 4), -14)], T * 0),
 "凉沟早上": ((8080, -1190), 0, 走("湿", 0, 6.5) + 走("木", 6.5, 11, .4) + 走("木", 23, 26, .4) + 走("湿", 26, 30) + [("lift_brake", 12, -10, 1), ("lift_creak", 12.2, -10, 1), ("lift_in", 11.4, -8, 1), ("lift_stop", 22, -8, 1), ("lift_drip", 4, -13, 1), ("lift_drip", 13.5, -13, 1), ("lift_drip", 16, -13, 1), ("lift_mat", 18, -14, 1), ("lift_bite", 22.2, -7, 1), ("lid_clink", 14, -24, 1), ("cup_clink", 25.5, -21, 1), ("branch_shift", 2, -24, 1), ("branch_shift", 27, -24, 1), ("crumbs", 28, -22, 1), ("wood_knock", 8.6, -20, 1)], [("lift_wheel", ss((T - 12) / 1.5) * ss((22 - T) / 1), -14), ("lift_rope", ss((T - 12.5) / 1) * ss((22.5 - T) / 1) * .6, -14), ("lift_fill", ss((T - 6) / 1) * ss((11.5 - T) / 1), -16), ("lift_pour", ss((T - 12) / 1) * ss((17 - T) / 2) * .7, -14)], T * 0),
 "镇西风里": ((-1500, 300), 1, 走("沙", 0, 9) + 走("沙", 20, 30), [], T * 0),      # 试听风用的：别的都没有
 "大耳朵跟前": ((6665, -1500), 0, 走("湿", 0, 6) + 走("湿", 20, 30) + [("ear_low", 2, -4, 1), ("ear_up", 6, -4, 1), ("ear_high", 7.5, -4, 1), ("ear_down", 11.5, -4, 1), ("ear_low", 13, -4, 1), ("ear_sniff", 17, -4, 1), ("ear_bell", 18, -4, 1), ("cup_clink", 5, -12, 1), ("lift_drip", 9, -13, 1), ("jar_thump", 15, -6, 1), ("rope_throw", 24, -6, 1)], [], T * 0),
}
F = np.fft.rfftfreq(步, 1 / S); 界 = [60, 100, 150, 200, 260, 330, 410, 510, 630, 770, 920, 1080, 1270, 1480, 1720, 2000, 2320, 2700, 3150, 3700, 4400, 5300, 6400, 7700, 9500]; f2 = F ** 2
A权 = np.where(F > 20, 2.0 + 20 * np.log10(np.maximum(12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2)), 1e-9)), -90)
窗 = np.hanning(步); 带 = [np.nonzero((F >= a) & (F < b))[0] for a, b in zip(界, 界[1:])]
def 谱(y):
    Z = np.abs(np.fft.rfft(y[:N // 步 * 步].reshape(-1, 步) * 窗, axis=1)) ** 2 * 10 ** (A权 / 10) / (窗 ** 2).sum() / 步 * 2; return np.stack([Z[:, k].sum(1) for k in 带], 1)
def 合(名, 新=True):
    """每样声音各一条：{名: 波形}，照 mix.gd 让、压、限"""
    at, 段, 事, 转, 近 = 处[名]; 条 = {}; 掉 = 0; 近因 = {}
    for n, t, db, p in sorted(事, key=lambda q: q[1]):
        头 = "脚步" if n.startswith("step_") else "鼓" if n.startswith("drum_") else n
        if 新 and n not in M["要听的"] and n not in M["不限"] and 头 != "脚步" and 头 != "鼓":
            旧 = [q for q in 近因.get(n, []) if t - q < M["窗"]]; 近因[n] = 旧
            if len(旧) >= M["叠"]: 掉 += 1; continue
            旧.append(t)
        单(条.setdefault(头, np.zeros(N)), n, t, db + (M["加减"].get(n, 0) if 新 else 0), p)
    for n, 量, db in 转: 条[n] = 圈(n, 量 * lin(db))
    if 近.max() > 0: 条["drone_hum"] = 圈("drone_hum", np.maximum(近 ** 2, 1e-5) * lin(-4))
    让 = np.zeros(N)                                                             # 别的轻几分贝
    if 新:
        for n, q in M["要听的"].items():
            if n == "drone_hum": 让 = np.minimum(让, q["让"] * np.clip((20 * np.log10(np.maximum(近 ** 2, 1e-5)) - 4 - q["从"]) / (q["到"] - q["从"]), 0, 1)); continue
            for m, t, db, p in 事:
                if m == n: 久 = q["秒"] or len(读(n)) / S; 让 = np.minimum(让, q["让"] * np.clip((db - q["从"]) / (q["到"] - q["从"]), 0, 1) * ss((T - t + .06) / .06) * ss((t + 久 + .5 - T) / .5))
    for n in 条:
        if n not in M["要听的"]: 条[n] = 条[n] * lin(让)
    o, m = A.heard(at, 段); 底 = np.zeros(N); 停 = 1 - np.clip(近 * 2, 0, 1); 风 = np.interp(T, np.arange(0, 长 + .1, .05), [A.阵(t + 起风, at[0], 段) for t in np.arange(0, 长 + .1, .05)]) * 停      # 飞碟快来了风先停
    for n, k in o.items(): g = A.B["声"][n]; 底 += 圈("amb_" + n, k * (1 + (1 / lin(g["平"]) - 1) * 风 if "平" in g else 1))
    底 *= 10 ** (B["大小"] / 20) * (1 - B["让飞碟"] * ss(近 / B["让到头"])); r = np.zeros(N)
    for n, t, db, p in 事:
        if n == "drinker_roar": r = np.maximum(r, ss((T - t + .5) / .5) * ss((t + 4.3 - T) / .5))
    条["底声"] = 底 * lin(B["让吼"] * r); return 条, 掉
def 听见(z, 别): return ((z > 别 * .4) & (z > z.max(1, keepdims=True) * .1) & (z > 10 ** -6.8)).any(1)      # 自己主要的那几段音高里，有一段最多比别的轻 4 分贝，就算听得见
def 对撞():
    """要听的正响着，别的哪一样偏偏同一刻响起来：盖得住吗。各处用到的一下子的声音都试，取最响的那次"""
    别 = {}; 主 = {}
    for _, _, 事, _, _ in 处.values():
        for n, t, db, p in 事:
            if n not in M["要听的"] and not n.startswith("step_"): 别[n] = max(别.get(n, -99), db)
    for 名字, n, db, p in (("铃", "clay_bell", -6, .9), ("低铃", "clay_bell", -6, .62), ("老了的铃（-12）", "clay_bell", -12, .9), ("嗡，一半近", "drone_hum", -16, 1), ("嗡，到头顶", "drone_hum", -4, 1), ("吼，暗渠西头", "drinker_roar", -14, 1), ("吼，跟前", "drinker_roar", -3, 1)):
        q = M["要听的"][n]; k = q["让"] * float(np.clip((db - q["从"]) / (q["到"] - q["从"]), 0, 1)); 坏 = {}
        for 新 in (False, True):
            坏[新] = []
            for m, d in 别.items():
                a, b = np.zeros(N), np.zeros(N); 单(a, n, 1, db, p); 单(b, m, 1 if n == "clay_bell" else 2, d + ((M["加减"].get(m, 0) + k) if 新 else 0)); u, v = 谱(a), 谱(b); 在 = v.sum(1) > v.sum(1).max() * 10 ** -1.5; 在 &= u.sum(1) > u.sum(1).max() * .03
                比 = 听见(u, v)[在].mean() if 在.any() else 1; 久 = round(在.sum() * 步 / S * (1 - 比), 2)
                if 比 < .6: 坏[新].append((m, 久))
        print(名字, "｜改前盖住它的（盖几秒）", 坏[False], "｜改后", 坏[True])
def 看(名, 新=True):
    条, 掉 = 合(名, 新); Z = {n: 谱(y) for n, y in 条.items()}; 全 = sum(Z.values()); L = {n: 10 * np.log10(z.sum(1) + 1e-12) for n, z in Z.items()}; 总 = 10 * np.log10(全.sum(1) + 1e-12); 行 = []
    响 = sum((l > -62).astype(int) for l in L.values()); 要 = [n for n in 条 if n in M["要听的"]]
    for n, z in Z.items():
        在 = (L[n] > L[n].max() - 12) & (L[n] > -66); 别 = 全 - z; 听 = 听见(z, 别)
        if not 在.any(): 行.append((0, n, round(L[n].max()), "太轻")); continue
        盖 = max((m for m in Z if m != n), key=lambda m: ((Z[m] > z).all(1) & 在).sum()); 行.append((round(听[在].mean() * 100), n, round(L[n].max()), 盖))
    浑 = []
    k = sorted(Z)
    for i, a in enumerate(k):
        for b in k[i + 1:]:
            u, v = Z[a], Z[b]; 像 = (u * v).sum(1) / np.sqrt((u ** 2).sum(1) * (v ** 2).sum(1) + 1e-24); q = (像 > .75) & (abs(L[a] - L[b]) < 7) & (L[a] > -58) & (L[b] > -58)      # 占着同一片音高、差不多响
            if q.sum() * 步 / S > .8: c = int((u * v)[q].sum(0).argmax()); 浑.append((a, b, f"{界[c]}～{界[c + 1]} 赫兹", round(float(q.sum() * 步 / S), 1)))
    print(f"\n{名} {'改后' if 新 else '改前'}：最多一起响 {响.max()} 样，平常 {np.median(响):.0f}；最响 {总.max():.0f}；不出声的 {掉}"); print("  要听的：", [(n, p, l, 盖) for p, n, l, 盖 in 行 if n in 要]); print("  听见不到六成：", [q for q in sorted(行) if q[0] < 60 and q[1] not in 要]); print("  比铃响：", [(n, l) for _, n, l, _ in 行 if l > -24 and n not in 要]); print("  撞音：", 浑); return 条
if __name__ == "__main__":
    对撞()
    for 名 in 处:
        for 新 in ((False, True) if len(sys.argv) < 2 else (True,)):
            条 = 看(名, 新)
    if len(sys.argv) > 1:
        for 序, 名 in enumerate(("集市晌午", "凉沟早上", "暗渠等吼声", "镇西风里"), 1):
            y = sum(合(名)[0].values()) * lin(20 if 名 == "镇西风里" else 8); y[:S // 2] *= np.linspace(0, 1, S // 2); y[-S:] *= np.linspace(1, 0, S); 峰 = np.abs(y).max(); w = wave.open(str(Path(sys.argv[1]) / f"{序}_{名}.wav"), "wb"); w.setparams((1, 2, S, 0, "NONE", "")); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()); w.close(); print(名, "峰", round(峰, 2))
