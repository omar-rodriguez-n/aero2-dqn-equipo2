import sys, math, json, numpy as np
from scipy.io import loadmat
from scipy.signal import savgol_filter
from scipy.optimize import least_squares
import os
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RAIZ, 'python'))
import aero2_2gdl as m

base = m.cargar_config(os.path.join(RAIZ, 'config', 'gemelo2_aero2_r12.json'))[0]
base['retardo'] = 0.0
base['Jy0'] = 0.0238
h = 0.01


def cargar(f, tramos):
    d = loadmat(f)['data']
    t = d[0][::5]; th = np.radians(d[1][::5]); ps = np.radians(d[2][::5]); V0 = d[5][::5]; V1 = d[6][::5]
    dth = savgol_filter(th, 21, 2, deriv=1, delta=h); dps = savgol_filter(ps, 21, 2, deriv=1, delta=h)
    return dict(t=t, th=th, ps=ps, dth=dth, dps=dps, V0=V0, V1=V1, tramos=tramos)


def rotores(D, p):
    C = m.constantes(p)
    W = np.zeros((len(D['t']), 2)); x = (0.0,) * 6
    for i in range(len(D['t'])):
        W[i] = x[4], x[5]
        x = m.rk4(x, D['V0'][i], D['V1'][i], 0.0, 0.0, C, h)
        x = (0.0, 0.0, 0.0, 0.0, x[4], x[5])
    return W


L = 100
DATOS = [cargar(os.path.join(RAIZ, 'datos', 'laboratorio', 'lab_17nov_EXP2_dqn_final_01.mat'), [(13.8, 22.0), (23.4, 28.0), (53.2, 58.6), (64.0, 67.5)]),
         cargar(os.path.join(RAIZ, 'datos', 'laboratorio', 'lab_17nov_EXP2_manual_dqn_01.mat'), [(12.6, 36.4)])]
VENT = []
for D in DATOS:
    v = []
    for a, b in D['tramos']:
        i0 = int(np.searchsorted(D['t'], a)); i1 = int(np.searchsorted(D['t'], b))
        v += [(i, i + L) for i in range(i0, i1 - L, 25)]
    VENT.append(v)
NOM = ['ky', 'g1', 'rinv1', 'tcy', 'Dy']
LO = [-4.0, 0.05, 0.05, 0.0, 1e-4]
HI = [4.0, 3.0, 2.5, 0.02, 0.05]


def res(v):
    p = dict(base); p.update(dict(zip(NOM, v)))
    C = m.constantes(p)
    r = []
    for D, V in zip(DATOS, VENT):
        W = rotores(D, p)
        for i0, i1 in V:
            x = (D['th'][i0], D['dth'][i0], D['ps'][i0], D['dps'][i0], W[i0, 0], W[i0, 1])
            PS = np.zeros(i1 - i0); TH = np.zeros(i1 - i0)
            for k in range(i0, i1):
                TH[k - i0] = x[0]; PS[k - i0] = x[2]
                x = m.rk4(x, D['V0'][k], D['V1'][k], 0.0, 0.0, C, h)
                if abs(x[0]) > 1.4 or abs(x[3]) > 30:
                    PS[k - i0:] = x[2]; TH[k - i0:] = x[0]
                    break
            r.append(np.degrees(PS - D['ps'][i0:i1]))
            r.append(0.3 * np.degrees(TH - D['th'][i0:i1]))
    return np.concatenate(r)


if __name__ == '__main__':
    print('ventanas', [len(v) for v in VENT], flush=True)
    sal = {}
    print('ventanas por corrida', [len(v) for v in VENT], flush=True)
    for nombre, x0, lo, hi in (('ky>0', [0.5, 0.6, 0.8, 0.002, 0.01], [0.0] + LO[1:], HI), ('ky<0', [-0.5, 0.6, 0.8, 0.002, 0.01], LO, [0.0] + HI[1:])):
        s = least_squares(res, x0, bounds=(lo, hi), x_scale=[1, 0.3, 0.3, 0.002, 0.005], diff_step=1e-3, max_nfev=80)
        rms = float(np.sqrt(np.mean(s.fun ** 2)))
        print(nombre, 'RMS', round(rms, 3), {k: round(float(v), 5) for k, v in zip(NOM, s.x)}, flush=True)
        sal[nombre] = dict(rms=rms, **dict(zip(NOM, s.x.tolist())))
    json.dump(sal, open(os.path.join(RAIZ, 'resultados', '2gdl', 'ajuste_guinada.json'), 'w'), indent=1)
