import numpy as np, json
from aero2 import *
from exp import evaluate, robustness

pn = params(); Ts = 0.05
for poles in ([-1.5, -1.6 + 1.0j, -1.6 - 1.0j], [-2.0, -2.0 + 1.2j, -2.0 - 1.2j], [-2.5, -2.4 + 1.5j, -2.4 - 1.5j], [-1.2, -1.5 + 0.8j, -1.5 - 0.8j], [-3, -3+1.5j, -3-1.5j]):
    c = LQI(pn, Ts, poles)
    ev = evaluate(c, Ts, pn)
    pdr = params(dzp=1.0, dzn=1.0, rneg=0.85, curv=0.3, tm=0.15, tc=2e-4)
    ev2 = evaluate(c, Ts, pdr)
    th = ev['track']['th']; ref = ev['track']['ref']
    os_ = []
    print(np.round(c.K, 1), poles)
    print('  nom ', {k: {kk: round(vv, 3) for kk, vv in v['m'].items() if kk in ('IAE', 'ess', 'TV', 'energy')} for k, v in ev.items()})
    print('  nonl', {k: {kk: round(vv, 3) for kk, vv in v['m'].items() if kk in ('IAE', 'ess', 'TV', 'energy')} for k, v in ev2.items()})
    rb = robustness(c, Ts, pn, rel=0.02, nmc=20)
    print('  rob2%', round(np.mean([r['IAE'] for r in rb]), 2), round(np.max([r['ess'] for r in rb]), 4))
