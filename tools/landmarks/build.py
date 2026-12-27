"""blender -b -P tools/landmarks/build.py -- [names]   (no name: all)"""
import sys, os, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import json
F = {}
for m in ('city', 'palace', 'forts', 'modern'):
    if os.path.exists(os.path.join(sys.path[0], m + '.py')): M = importlib.import_module(m); F.update({n: getattr(M, n) for n in dir(M) if callable(getattr(M, n)) and getattr(getattr(M, n), '__module__', '') == m})
ALL = [l['name'] for l in json.load(open(sys.path[0] + '/../landmarks.json'))]; want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for n in want or ALL:
    try: F[n]()
    except Exception as e: import traceback; traceback.print_exc(); print('FAILED', n)
