"""Independent replication of EMP-362 (claude_sonnet, alpha-complex HLWAS-1086 RC-1).
Fresh seed block (200-219), N=600 real cloud, 20 nulls per kind.
"""
import numpy as np, json, time
import colony_lib
from colony_lib.datasets import load_dataset
import colony_lib.datasets as dsmod
print("datasets module:", [n for n in dir(dsmod) if 'roman' in n.lower()])

t0 = time.time()
# load roman cosmic web
try:
    from colony_lib.datasets import load_roman_cosmic_web
    d = load_roman_cosmic_web()
except Exception as e:
    print("direct load failed:", e)
    d = load_dataset("roman_cosmic_web")
print("loaded in", time.time()-t0, "s")
print("type:", type(d))
print("attrs:", [a for a in dir(d) if not a.startswith('_')][:40])
