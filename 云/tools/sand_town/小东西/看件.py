"""放大看：看件.py <模块> [倍数] → 草稿目录 件.png"""
import sys, importlib; import 件库 as K; importlib.import_module(sys.argv[1])
n = list(K.ITEMS) if len(sys.argv) < 4 else sys.argv[3].split(','); print(K.look(n, '/private/tmp/claude-501/s/328603083960/scratchpad/件.png', int(sys.argv[2]) if len(sys.argv) > 2 else 8, 4))
