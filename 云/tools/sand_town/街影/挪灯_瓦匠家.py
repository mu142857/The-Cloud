"""转去跑 屋里的灯.py yan（瓦匠家的灯和楼板上那条光都在那里头）。在 cloud_steam 下跑"""
import sys, runpy; from pathlib import Path
sys.argv = ['屋里的灯.py', 'yan', *(['试', sys.argv[1]] if len(sys.argv) > 1 else [])]; runpy.run_path(str(Path(__file__).with_name('屋里的灯.py')), run_name='__main__')
