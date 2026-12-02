import sys, json, math, numpy as np
import os
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RAIZ, 'python'))
import aero2_2gdl as m, bloque_2gdl as bq

agente = sys.argv[1]; salida = sys.argv[2]
pol = m.cargar_pol(agente)
pj = {k: (pol[k].tolist() if isinstance(pol[k], np.ndarray) else pol[k]) for k in ('W1', 'b1', 'W2', 'b2', 'W3', 'b3', 'A', 'thn', 'wn', 'psn', 'rn', 'zn', 'zyn', 'Vmax', 'Vsat', 'Ts', 'episodio', 'fy')}
base = m.cargar_config(os.path.join(RAIZ, 'config', 'gemelo2_aero2.json'))[0]
claves = ['Jp', 'Ksp', 'Dp', 'ka', 'tc', 'th0', 'Dt', 'Jy0', 'Jc', 'Dy', 'tcy', 'kay', 'kp', 'ky', 'cg', 'Rm', 'kt', 'km', 'Jeq', 'kv', 'kq', 'kf', 'rinv', 'rinv1', 'g0', 'g1', 'rho', 'Vd', 'qp', 'qy', 'retardo', 'pruido', 'sigF', 'tauF', 'tope_inf', 'tope_sup', 'ktope', 'ctope']
def limpia(p):
    return {k: float(p[k]) for k in claves}
plantas = {
    'nominal': dict(base),
    'cola_debil': dict(base, ky=0.2, g1=0.45, rinv1=0.88, tcy=0.0035, Jy0=0.015, Dy=0.004),
    'friccion_alta': dict(base, ky=-0.5, g1=2.2, rinv1=0.81, tcy=0.018, Jy0=0.045, Dy=0.001),
    'ky_pos': dict(base, ky=1.0),
    'ky_neg': dict(base, ky=-1.0),
}
info = {}
for n, p in plantas.items():
    info[n] = dict(cola=round(m.cola_sobre_friccion(p), 2), cola_rev=round(m.cola_sobre_friccion(p) * p['rinv1'], 2))
aj = dict(bq.AJUSTES, signo_guinada=1.0)
p = plantas['nominal']
S = bq.simular(bq.Bloque('dqn', pol, aj), p, 3, (0.0, 0.0), 65.0, 1.0, semilla=0, ruido=False, pert=bq.pert_costo(4, p))
ref = dict(X=S['X'].tolist(), V=S['V'].tolist(), R=S['R'].tolist())
def golpe(t, x):
    if 10.0 <= t < 10.3:
        return (p['Jp'] * 3.0 / 0.3, 0.0)
    return (0.0, 0.0)
S2 = bq.simular(bq.Bloque('dqn', pol, aj), p, 3, (0.0, 0.0), 40.0, 1.0, semilla=0, ruido=False, pert=golpe)
ref2 = dict(X=S2['X'].tolist(), V=S2['V'].tolist(), R=S2['R'].tolist())
print('golpe: theta max', round(float(S2['R'][:, 0].max()), 1), 'paro max', S2['R'][:, 8].max(), 'rearmes al final', S2['R'][-1, 8])
json.dump(dict(pol=pj, plantas={k: limpia(v) for k, v in plantas.items()}, info=info, ajustes=aj, ref=ref, ref2=ref2), open(salida, 'w'))
print('ok', info)
