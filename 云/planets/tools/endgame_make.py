#!/usr/bin/env python3
"""豆子的残局：出题和验题。题目在 data/endgame.json，走法和 scripts/shops/endgame.gd 一致，改一边要改另一边。

规则：每一步都得吃掉一颗，吃到只剩一颗。帅不能被吃，有帅的局最后剩的就是帅。
棋盘 5×5，每行一个字符串，· 是空位。上面是前，兵往前、左、右走。

  python3 tools/endgame_make.py              验题：每局有几条解法、乱走能赢的机会、写一条解法
  python3 tools/endgame_make.py 出题 [秒]    按 SPEC 重新找题，只打印，不改数据
"""
import json, random, sys, time
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

N = 5
DATA = Path(__file__).resolve().parent.parent / "data/endgame.json"
STEP = [(0, -1), (-1, 0), (1, 0), (0, 1)]


def targets(board, i):
    """第 i 格的子能吃到哪些格。board 是 25 个字的字符串。"""
    who, x, y, out = board[i], i % N, i // N, []

    def at(a, b):
        return board[b * N + a] if 0 <= a < N and 0 <= b < N else None

    if who in "车炮":
        for dx, dy in STEP:
            a, b, seen = x + dx, y + dy, 0
            while at(a, b) is not None:
                if at(a, b) != "·":
                    seen += 1
                    if seen == (1 if who == "车" else 2):
                        out.append((a, b))
                        break
                a, b = a + dx, b + dy
    elif who in "兵帅":
        out = [(x + dx, y + dy) for dx, dy in (STEP[:3] if who == "兵" else STEP)]
    elif who == "马":
        for dx, dy in STEP:
            if at(x + dx, y + dy) != "·":
                continue
            for s in (-1, 1):
                out.append((x + 2 * dx + s * dy, y + 2 * dy + s * dx))
    elif who == "象":
        for dx in (-1, 1):
            for dy in (-1, 1):
                if at(x + dx, y + dy) == "·":
                    out.append((x + 2 * dx, y + 2 * dy))
    return [b * N + a for a, b in out if at(a, b) not in (None, "·", "帅")]


def moves(board):
    return [(i, j) for i, c in enumerate(board) if c != "·" for j in targets(board, i)]


def play(board, move):
    i, j = move
    b = list(board)
    b[j], b[i] = b[i], "·"
    return "".join(b)


@lru_cache(None)
def score(board):
    """(解法条数, 每步随便走能赢的机会)"""
    if board.count("·") == N * N - 1:
        return 1, 1.0
    ms = moves(board)
    if not ms:
        return 0, 0.0
    kids = [score(play(board, m)) for m in ms]
    return sum(k[0] for k in kids), sum(k[1] for k in kids) / len(ms)


def solution(board):
    out = []
    while board.count("·") < N * N - 1:
        m = next(m for m in moves(board) if score(play(board, m))[0])
        out.append((board[m[0]], m))
        board = play(board, m)
    return out


# 每局的子、乱走能赢的机会（下限, 上限）、解法最多几条
SPEC = [
    ("车兵兵兵", .2, .45, 2),
    ("车炮兵兵兵", .06, .15, 2),
    ("车炮马兵兵兵", .02, .05, 2),
    ("车炮马马象兵兵", .004, .012, 2),
    ("帅车炮炮马象兵兵", .0008, .003, 2),
    ("帅车车炮炮马马象兵兵", .00003, .0003, 2),
]


def hunt(job):
    k, seed, secs = job
    pieces, low, high, most = SPEC[k]
    rng, end, best = random.Random(seed), time.time() + secs, []
    while time.time() < end:
        cells = rng.sample(range(N * N), len(pieces))
        b = ["·"] * (N * N)
        for c, p in zip(cells, pieces):
            b[c] = p
        b = "".join(b)
        n, p = score(b)
        if score.cache_info().currsize > 400000:
            score.cache_clear()
        if not (0 < n <= most and low <= p <= high) or len(moves(b)) < 3:
            continue
        used = {w for w, _ in solution(b)}          # 局里每一种子都得派上用场
        good = sum(score(play(b, m))[0] > 0 for m in moves(b))
        best.append((-len(used), n, -(len(moves(b)) - good), p, b))
    return k, sorted(best)[:3]


def show(b):
    n, p = score(b)
    print("  解法 %d 条，乱走能赢 %.4f%%，开局 %d 种走法" % (n, p * 100, len(moves(b))))
    print("  " + "  ".join("%s(%d,%d)吃(%d,%d)" % (w, i % N, i // N, j % N, j // N) for w, (i, j) in solution(b)))


if __name__ == "__main__":
    if sys.argv[1:2] == ["出题"]:
        secs = float(sys.argv[2]) if len(sys.argv) > 2 else 20
        found = {}
        with Pool(4) as pool:
            for k, best in pool.imap_unordered(hunt, [(k, s, secs) for k in range(6) for s in range(2)]):
                found.setdefault(k, []).extend(best)
        for k in range(6):
            print("第 %d 局" % (k + 1))
            for *_, b in sorted(found[k])[:4]:
                print("\n".join("    " + b[r * N:r * N + N] for r in range(N)))
                show(b)
    else:
        last, bad = 2.0, 0
        for k, lv in enumerate(json.loads(DATA.read_text())["levels"]):
            b = "".join(lv["board"])
            assert len(b) == N * N, k
            print("第 %d 局  %d 颗  %d 元" % (k + 1, N * N - b.count("·"), lv["pay"]))
            n, p = score(b)
            if not n or p >= last:
                bad += 1
                print("  不行：没有解法，或者比上一局还容易")
                continue
            last = p
            show(b)
        print("全部有解，一局比一局难" if not bad else "有 %d 局不行" % bad)
        sys.exit(bad > 0)
