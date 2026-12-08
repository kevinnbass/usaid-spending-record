#!/usr/bin/env python3
"""pixeldiff.py <rebuilt.png> <this_folder.png>: how far a rebuilt figure is from this folder's PNG.
Prints mad (mean absolute difference per channel, 0-255), changed (share of pixels whose largest channel difference is
more than 48) and corr64 (correlation of the two pictures in grey at 64 x 64), and the verdict.
Tolerance: same size, mad <= 3.0, changed <= 0.04, corr64 >= 0.9995 (the same figure drawn with another font setup scores
corr64 near 0.9999; a block of 1/64 of the area painted over fails). Exit 0 within tolerance, 1 outside it."""
import sys
import numpy as np
from PIL import Image
TOL = dict(mad=3.0, changed=0.04, corr64=0.9995)
a = Image.open(sys.argv[1]).convert('RGB')
b = Image.open(sys.argv[2]).convert('RGB')
if a.size != b.size:
    print(f'size {a.size} against {b.size}: OUTSIDE tolerance')
    sys.exit(1)
A, Bv = np.asarray(a, dtype=np.int16), np.asarray(b, dtype=np.int16)
d = np.abs(A - Bv)
mad, changed = float(d.mean()), float((d.max(axis=2) > 48).mean())
ga = np.asarray(a.convert('L').resize((64, 64), Image.BILINEAR), dtype=np.float64).ravel()
gb = np.asarray(b.convert('L').resize((64, 64), Image.BILINEAR), dtype=np.float64).ravel()
corr = float(np.corrcoef(ga, gb)[0, 1])
ok = mad <= TOL['mad'] and changed <= TOL['changed'] and corr >= TOL['corr64']
print(f'mad {mad:.3f} changed {changed:.5f} corr64 {corr:.6f}: ' + ('within tolerance' if ok else 'OUTSIDE tolerance'))
sys.exit(0 if ok else 1)
