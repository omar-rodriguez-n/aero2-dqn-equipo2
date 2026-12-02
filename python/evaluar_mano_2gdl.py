import sys, os, json, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aero2_2gdl as m, bloque_2gdl as bq
d = m.preparar(None)
pn = m.cargar_config(os.environ.get('GEMELO', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config', 'gemelo2_aero2.json')))[0]
VS = float(os.environ.get('VSAT', '12'))
COLA = None if os.environ.get('GEMELO') else ([1.3, 3.5], 1.1)
semilla = int(sys.argv[2]); salida = sys.argv[1]
rng = np.random.default_rng(semilla)
pl = [pn] + [m.muestrear_valida(pn, d['cfg']['dr'], rng, 0.8, *(COLA or (None, None))) for _ in range(11)]


def regreso(t, e, t0, banda, tmax=12.0):
    k = np.where((t >= t0) & (t < t0 + tmax))[0]
    em = np.convolve(np.abs(e), np.ones(10) / 10, mode='same')
    fuera = np.where(em[k] >= banda)[0]
    if not len(fuera):
        return 0.0
    if fuera[-1] == len(k) - 1:
        return tmax
    return float(t[k[fuera[-1] + 1]] - t0)


res = {}
for f in sys.argv[3:]:
    pol = m.cargar_pol(f)
    filas = []
    for i, q in enumerate(pl):
        S = bq.simular(bq.Bloque('dqn', pol, dict(rearme=0.0, signo_guinada=1.0, Vsat=VS)), q, 3, (0.0, 0.0), 65.0, 1.0, semilla=800 + i, pert=bq.pert_costo(4, q))
        R = S['R']; t = S['t']
        ey = (R[:, 3] - R[:, 1] + 180) % 360 - 180; ep = R[:, 2] - R[:, 0]
        paro = float(np.max(R[:, 8]) > 0)
        filas.append([paro, regreso(t, ey, 15.5, 8.0, 10.4), regreso(t, ey, 32.0, 8.0, 9.9), regreso(t, ep, 42.3, 3.0, 7.6), regreso(t, ep, 53.0, 3.0, 11.9),
                      float(np.max(np.abs(ep[(t > 42.3) & (t < 50)]))), float(np.mean(np.abs(ep[(t > 5) & (t < 15)]))), float(np.mean(np.abs(ey[(t > 5) & (t < 15)])))])
    F = np.array(filas); ok = F[:, 0] == 0
    J1 = [bq.costo(pol, q, 1.0, 700 + i, modo=1, signo=1.0, vsat=VS)[0] for i, q in enumerate(pl[:8])]
    J2 = [bq.costo(pol, q, 1.0, 900 + i, modo=2, signo=1.0, vsat=VS)[0] for i, q in enumerate(pl[:8])]
    r = dict(paros_mano=int(F[:, 0].sum()), regreso_psi_empujon=float(np.median(F[ok, 1])) if ok.any() else 99, regreso_psi_soltar=float(np.median(F[ok, 2])) if ok.any() else 99,
             regreso_th_empujon=float(np.median(F[ok, 3])) if ok.any() else 99, regreso_th_soltar=float(np.median(F[ok, 4])) if ok.any() else 99,
             quieto_th=float(np.median(F[ok, 6])) if ok.any() else 99, quieto_psi=float(np.median(F[ok, 7])) if ok.any() else 99,
             paros_m1=int(sum(j >= 1e4 for j in J1)), paros_m2=int(sum(j >= 1e4 for j in J2)), med_m1=float(np.median(J1)), med_m2=float(np.median(J2)))
    res[f] = r
    print(f.split('/')[-1], json.dumps({k: round(v, 2) if isinstance(v, float) else v for k, v in r.items()}), flush=True)
json.dump(res, open(salida, 'w'), indent=1)
