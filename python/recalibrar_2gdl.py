import os, sys, json, math, shutil
import numpy as np
from scipy.io import loadmat
from scipy.optimize import least_squares
from scipy.signal import savgol_filter
import aero2_2gdl as m

D = 180 / math.pi
FS = 50
PARAMS = ['Ksp', 'Dp', 'tc', 'th0', 'g0', 'rinv', 'g1', 'Dy', 'tcy', 'ky', 'kp']
LIMITES = {'Ksp': (0.004, 0.05), 'Dp': (1e-4, 0.02), 'tc': (0.0, 2e-3), 'th0': (-0.08, 0.08), 'g0': (0.5, 2.0), 'rinv': (0.3, 1.0),
           'g1': (0.5, 2.0), 'Dy': (2e-4, 0.03), 'tcy': (0.0, 5e-3), 'ky': (-3.0, 3.0), 'kp': (-2.0, 2.0)}


def cargar(archivo, orden=('t', 'th', 'ps', 'v0', 'v1')):
    s = loadmat(archivo)
    k = [k for k in s if not k.startswith('__')][0]
    d = np.asarray(s[k], float)
    if d.shape[0] > d.shape[1]:
        d = d.T
    r = {n: d[i] for i, n in enumerate(orden)}
    paso = max(1, int(round(1 / (FS * np.median(np.diff(r['t']))))))
    r = {n: v[::paso].copy() for n, v in r.items()}
    r['t'] = r['t'] - r['t'][0]
    dt = np.median(np.diff(r['t']))
    ventana = max(5, int(0.3 / dt) | 1)
    r['wp'] = savgol_filter(r['th'], ventana, 2, deriv=1, delta=dt)
    r['wy'] = savgol_filter(r['ps'], ventana, 2, deriv=1, delta=dt)
    return r


def libres(r, i0, i1, p, minimo):
    E = 0.5 * p['Jp'] * r['wp'][i0:i1] ** 2 + p['Ksp'] * (1 - np.cos(r['th'][i0:i1])) + 0.5 * p['Jy0'] * r['wy'][i0:i1] ** 2
    n = len(E); L = 5
    sucio = np.zeros(n, bool)
    for k in range(n - L):
        if E[k + L] - E[k] > 0.03 * E[k] + 2e-5:
            sucio[k:k + L + 1] = True
    S = []; k = 0
    while k < n:
        if sucio[k]:
            k += 1
            continue
        j = k
        while j < n and not sucio[j]:
            j += 1
        k = min(k + int(0.2 * FS), j)
        if (j - k) / FS >= minimo and (np.max(np.abs(r['th'][i0 + k:i0 + j])) > 3 / D or np.max(np.abs(r['wy'][i0 + k:i0 + j])) > 5 / D):
            S.append((i0 + k, i0 + min(j, k + int(20 * FS))))
        k = j
    return S


def segmentos(r, minimo=2.0, p=None):
    p = p or m.cargar_config()[0]
    v = np.stack([r['v0'], r['v1']], 1)
    cambio = np.where(np.any(np.abs(np.diff(v, axis=0)) > 0.05, 1))[0] + 1
    bordes = [0] + list(cambio) + [len(v)]
    S = []
    for i0, i1 in zip(bordes[:-1], bordes[1:]):
        if r['t'][i1 - 1] - r['t'][i0] < minimo:
            continue
        v0, v1 = float(np.median(r['v0'][i0:i1])), float(np.median(r['v1'][i0:i1]))
        ant = (float(r['v0'][i0 - 1]), float(r['v1'][i0 - 1])) if i0 > 0 else (v0, v1)
        if abs(v0) < 0.05 and abs(v1) < 0.05:
            for a, b in libres(r, i0, i1, p, minimo):
                S.append(dict(i0=a, i1=b, v0=0.0, v1=0.0, ant=ant, retraso=(a - i0) / FS))
            continue
        i1 = min(i1, i0 + int(20 * FS))
        S.append(dict(i0=i0, i1=i1, v0=v0, v1=v1, ant=ant))
    return S


def simular_segmento(p, r, s):
    C = m.constantes(p); h = 1 / FS
    i0, i1 = s['i0'], s['i1']
    w0, w1 = m.rotor_ss(s['ant'][0], p), m.rotor_ss(s['ant'][1], p)
    if s.get('retraso', 0) > 0:
        for _ in range(int(s['retraso'] * FS)):
            x = m.rk4((0.0, 0.0, 0.0, 0.0, w0, w1), 0.0, 0.0, 0.0, 0.0, C, h)
            w0, w1 = x[4], x[5]
    x = (r['th'][i0], r['wp'][i0], r['ps'][i0], r['wy'][i0], w0, w1)
    TH = np.zeros(i1 - i0); WY = np.zeros(i1 - i0)
    for k in range(i1 - i0):
        TH[k] = x[0]; WY[k] = x[3]
        x = m.rk4(x, r['v0'][i0 + k], r['v1'][i0 + k], 0.0, 0.0, C, h)
        if abs(x[0]) > 1.2 or abs(x[3]) > 30:
            TH[k:] = x[0]; WY[k:] = x[3]
            break
    return TH, WY


def residuos(vec, nombres, pbase, r, S):
    p = dict(pbase)
    for n, v in zip(nombres, vec):
        p[n] = v
    res = []
    for s in S:
        TH, WY = simular_segmento(p, r, s)
        i0, i1 = s['i0'], s['i1']
        res.append(((TH - r['th'][i0:i1]) * D)[::2])
        res.append(((WY - r['wy'][i0:i1]) * D / 5)[::2])
    return np.concatenate(res)


def ajustar(r, S, pbase, nombres=PARAMS):
    x0 = [min(max(pbase[n], LIMITES[n][0] + 1e-9), LIMITES[n][1] - 1e-9) for n in nombres]
    lo = [LIMITES[n][0] for n in nombres]; hi = [LIMITES[n][1] for n in nombres]
    sol = least_squares(residuos, x0, bounds=(lo, hi), args=(nombres, pbase, r, S), loss='soft_l1', f_scale=2.0, x_scale='jac', max_nfev=60)
    p = dict(pbase)
    for n, v in zip(nombres, sol.x):
        p[n] = float(v)
    return p, sol


def ajuste_fit(y, ym):
    return 100 * (1 - np.linalg.norm(y - ym) / max(np.linalg.norm(ym - np.mean(ym)), 1e-12))


def informe(p, r, S):
    filas = []
    for s in S:
        TH, WY = simular_segmento(p, r, s)
        i0, i1 = s['i0'], s['i1']
        filas.append(dict(t0=float(r['t'][i0]), t1=float(r['t'][i1 - 1]), v0=s['v0'], v1=s['v1'], th_med=float(np.mean(r['th'][i1 - FS:i1]) * D), th_sim=float(np.mean(TH[-FS:]) * D),
                          wy_med=float(np.mean(r['wy'][i1 - FS:i1]) * D), wy_sim=float(np.mean(WY[-FS:]) * D)))
    return filas


def escribir(p, archivo_cfg, salida, nota):
    c = json.load(open(archivo_cfg, encoding='utf-8'))
    for n in PARAMS:
        c['nominal'][n] = float(p[n])
        c['detalle'][n] = dict(fuente=nota, certeza='media')
    for n, ancho in (('Ksp', 0.15), ('g0', 0.12), ('g1', 0.15)):
        c['dr'][n] = dict(tipo='rel', lo=1 - ancho, hi=1 + ancho)
    for n in ('Dp', 'Dy'):
        c['dr'][n] = dict(tipo='log', lo=float(p[n]) / 1.8, hi=float(p[n]) * 1.8)
    for n, ancho in (('ky', 0.25), ('kp', 0.4)):
        v = float(p[n]); a = max(abs(v) * ancho, 0.05)
        c['dr'][n] = dict(tipo='abs', lo=v - a, hi=v + a)
    c['dr']['tcy'] = dict(tipo='abs', lo=0.0, hi=max(2 * float(p['tcy']), 2e-4))
    c['dr']['rinv'] = dict(tipo='abs', lo=max(float(p['rinv']) - 0.15, 0.3), hi=min(float(p['rinv']) + 0.15, 1.0))
    c['estado'] = nota
    json.dump(c, open(salida, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


def sintetico(semilla=3):
    p, _ = m.cargar_config()
    rng = np.random.default_rng(semilla)
    real = dict(p)
    for n in PARAMS:
        lo, hi = LIMITES[n]
        real[n] = p[n] * (0.7 + 0.6 * rng.random()) if n not in ('th0',) else 0.01
    real['ky'] = p['ky'] * 0.8; real['kp'] = p['kp'] * 1.3
    plan = [(0, 0, 5), (3, 0, 4), (0, 0, 2), (0, 3, 4), (0, 0, 25), (0, 0, 20), (3, 0, 15), (5, 0, 15), (7, 0, 15), (9, 0, 15), (0, 0, 10), (-5, 0, 15), (-9, 0, 15), (0, 0, 5),
            (0, 3, 8), (0, 0, 8), (0, -3, 8), (0, 0, 8), (0, 5, 8), (0, 0, 8), (0, -5, 8), (0, 0, 8), (5, 4, 20), (0, 0, 5)]
    C = m.constantes(real); h = 0.002
    x = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    T = []; X = []; V = []; t = 0.0
    for j, (v0, v1, dur) in enumerate(plan):
        if j == 4:
            x = (15 / D, 0.0, x[2], 0.0, x[4], x[5])
        if j == 5:
            x = (x[0], x[1], x[2], 2.0, x[4], x[5])
        for _ in range(int(dur / h)):
            T.append(t); X.append(x); V.append((v0, v1))
            x = m.rk4(x, v0, v1, 0.0, 0.0, C, h)
            t += h
    X = np.array(X); V = np.array(V)
    th = np.round(X[:, 0] / p['qp']) * p['qp']; ps = np.round(X[:, 2] / p['qy']) * p['qy']
    return real, np.vstack([np.array(T), th, ps, V[:, 0], V[:, 1]])


def modo_ensayo():
    from scipy.io import savemat
    real, datos = sintetico()
    archivo = os.path.join(m.RES, 'ensayo_ident2dof.mat')
    os.makedirs(m.RES, exist_ok=True)
    savemat(archivo, {'datos': datos})
    p0, _ = m.cargar_config()
    r = cargar(archivo); S = segmentos(r)
    print(f'{len(S)} segmentos')
    p, sol = ajustar(r, S, p0)
    filas = []
    for n in PARAMS:
        err = 100 * (p[n] - real[n]) / (abs(real[n]) + 1e-12)
        print(f'  {n:5s} real {real[n]: .5g}  ajustado {p[n]: .5g}  error {err:6.1f} %')
        filas.append([f'`{n}`', f'{real[n]:.4g}', f'{p[n]:.4g}', f'{err:+.1f} %'])
    from evaluar_gemelo import tabla_md
    tabla_md('2gdl_ensayo_calibracion.md', ['Parámetro', 'Valor con que se generaron los datos', 'Ajustado', 'Error'], filas)


def modo_datos(archivo, salida=None, orden=None, nombres=None):
    p0, _ = m.cargar_config()
    r = cargar(archivo, tuple(orden.split(',')) if orden else ('t', 'th', 'ps', 'v0', 'v1'))
    S = segmentos(r)
    print(f'{len(S)} segmentos de {r["t"][-1]:.0f} s')
    for s in S:
        print(f'  {r["t"][s["i0"]]:6.1f}-{r["t"][s["i1"] - 1]:6.1f} s  V0 {s["v0"]:5.1f}  V1 {s["v1"]:5.1f}')
    nombres = nombres.split(',') if nombres else PARAMS
    p, sol = ajustar(r, S, p0, nombres)
    for n in nombres:
        print(f'  {n:5s} antes {p0[n]: .5g}  ahora {p[n]: .5g}')
    for f in informe(p, r, S):
        print('  {t0:6.1f}-{t1:6.1f} s V0 {v0:5.1f} V1 {v1:5.1f}: theta final {th_med:6.1f} / {th_sim:6.1f} grados, guinada {wy_med:7.1f} / {wy_sim:7.1f} grados/s'.format(**f))
    if salida:
        escribir(p, m.CONFIG, salida, f'calibrado con {os.path.basename(archivo)}')
        print('Configuracion escrita en', salida)
    return p, r, S


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == 'ensayo':
        modo_ensayo()
    elif len(sys.argv) >= 3 and sys.argv[1] == 'datos':
        modo_datos(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None, sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != '-' else None, sys.argv[5] if len(sys.argv) > 5 else None)
    else:
        print('Uso: python recalibrar_2gdl.py ensayo | datos EXP_ident2dof_01.mat [salida.json] [orden]')
