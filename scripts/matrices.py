"""Regenerate small arithmetic examples from exact fractions. No model or dataset."""
from fractions import Fraction as F
from pathlib import Path
import json
import math
import sys

root = Path(__file__).resolve().parents[1]
data = json.loads((root / 'examples/matmul.json').read_text(encoding='utf8'), parse_float=F)

def multiply(left, right):
    """Return the matrix product after validating the common dimension."""
    columns = list(zip(*right, strict=True))
    return [[sum(a*b for a,b in zip(row,col,strict=True)) for col in columns] for row in left]

def quantize(matrix, step, zero, bound):
    """Clip signed codes after nearest-even rounding and zero point shift."""
    return [[min(bound,max(-bound,round(a/step)+zero)) for a in row] for row in matrix]

def tex(matrix):
    """Typeset a small matrix using Vietnamese decimal punctuation."""
    return r'\begin{bmatrix}'+r'\\'.join('&'.join(f'{float(x):g}'.replace('.','{,}') for x in row) for row in matrix)+r'\end{bmatrix}'

x,w = data['input'],data['weights']
sx,sw,sy = data['steps']
zx,zw = data['zero']
a = quantize(x,sx,zx,127)
b = quantize(w,sw,zw,127)
acc = multiply([[v-zx for v in row] for row in a],[[v-zw for v in row] for row in b])
bias = [round(v/(sx*sw)) for v in data['bias']]
biased = [[v+bias[j] for j,v in enumerate(row)] for row in acc]
codes = quantize(biased,sy/(sx*sw),0,127)
out = [[v*sy for v in row] for row in codes]
reference = multiply(x,w)
expected = [[v+data['bias'][j] for j,v in enumerate(row)] for row in reference]
err = [[abs(a-b) for a,b in zip(row,ref)] for row,ref in zip(out,expected)]
if acc != [[5,-1],[-3,5]] or codes!=[[3,-1],[-1,2]]:
    raise ValueError((acc,codes))
values = dict(Input=x, Weight=w, Product=reference, Left=a, Right=b, Acc=acc, Bias=biased, Codes=codes, Out=out, Expected=expected, Error=err)
body = ''.join(r'\newcommand{\mm'+key+'}{'+tex(value)+'}\n' for key,value in values.items())
# Same nonnegative histogram for every candidate, including a rare outlier.
hist = [0]*20+[1]*20+[2]*20+[3]*20+[8]
for t in (3,4,8):
    delta = t/3
    mse = sum((v-min(3,round(v/delta))*delta)**2 for v in hist)/len(hist)
    print('threshold',t,'MSE',round(mse,6))
    body += r'\newcommand{\mse'+{3:'Three',4:'Four',8:'Eight'}[t]+'}{'+f'{mse:.4f}'.replace('.','{,}')+'}\n'
if round(F(73,100)*127)!=93 or not math.isclose(float(err[0][0]),0.04):
    raise ValueError(err)
dest = root/'examples/matrices.tex'
if '--write' in sys.argv:
    dest.write_bytes(body.encode())
if dest.read_text(encoding='utf8')!=body:
    raise SystemExit('Stale matrix values')
print('Matrix and clipping examples OK')
