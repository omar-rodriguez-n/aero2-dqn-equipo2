import os, sys, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import aero2_2gdl as m
import bloque_2gdl as bq
from evaluar_gemelo import COL, guardar, tabla_md


def metricas(S):
    R = S['R']; Ts = 0.05
    k = np.where(R[:, 7] == 2)[0]
    if not len(k):
        return dict(control=False, paro=int(R[-1, 8]))
    k0 = k[0]; r = R[k0:]
    ep = r[:, 2] - r[:, 0]; ey = (r[:, 3] - r[:, 1] + 180) % 360 - 180
    cam = np.where((np.abs(np.diff(r[:, 2])) > 1e-9) | (np.abs(np.diff(r[:, 3])) > 1e-9))[0]
    fines = list(cam) + [len(r) - 1]
    M = round(2 / Ts)
    ssp = [np.mean(np.abs(ep[max(f - M, 0):f])) for f in fines if f > M]
    ssy = [np.mean(np.abs(ey[max(f - M, 0):f])) for f in fines if f > M]
    return dict(control=True, t_control=S['t'][k0], IAE_p=float(np.sum(np.abs(ep)) * Ts), IAE_y=float(np.sum(np.abs(ey)) * Ts),
                ess_p=float(np.mean(ssp)), ess_y=float(np.mean(ssy)), Vrms0=float(np.sqrt(np.mean(r[:, 4] ** 2))), Vrms1=float(np.sqrt(np.mean(r[:, 5] ** 2))),
                paro=int(R[-1, 8]), signo=int(R[-1, 9]), thmax=float(np.max(np.abs(R[:, 0]))))


def figura(S, titulo, archivo):
    fig, ax = plt.subplots(4, 1, figsize=(10.5, 9), sharex=True, gridspec_kw=dict(height_ratios=[2, 2, 1, 1]))
    primero = True
    for nom, s, col in S:
        t = s['t']; R = s['R']
        if primero:
            ax[0].step(t, R[:, 2], where='post', color=COL['ref'], lw=1.2, ls='--', label='referencia')
            ax[1].step(t, R[:, 3], where='post', color=COL['ref'], lw=1.2, ls='--')
            k = np.where(R[:, 7] == 2)[0]
            if len(k):
                for a in ax:
                    a.axvspan(0, t[k[0]], color=COL['medido'], alpha=0.10)
            primero = False
        ax[0].plot(t, R[:, 0], color=col, lw=1.7, label=nom)
        ax[1].plot(t, R[:, 1], color=col, lw=1.7)
        ax[2].step(t, R[:, 4], where='post', color=col, lw=0.9)
        ax[3].step(t, R[:, 5], where='post', color=col, lw=0.9)
    ax[0].set_ylabel('cabeceo θ [°]'); ax[1].set_ylabel('guiñada ψ [°]'); ax[2].set_ylabel('V0 [V]'); ax[3].set_ylabel('V1 [V]'); ax[3].set_xlabel('t [s]')
    ax[0].set_title(titulo + ' (franja amarilla: detección del signo de la guiñada)'); ax[0].legend(loc='best', fontsize=8, ncol=3)
    guardar(fig, archivo)


def variantes(p):
    V = [('Nominal', {}, 1.0), ('Encoder de guiñada invertido', {}, -1.0), ('Rotor trasero débil con V1 > 0', dict(g1=0.7 * p['g1'], rinv1=1.43), 1.0),
         ('Fricción de guiñada 0.005 N m', dict(tcy=0.005), 1.0), ('Acoplamiento débil (ky = −0.6)', dict(ky=-0.6), 1.0), ('Acoplamiento fuerte (ky = −1.7)', dict(ky=-1.7), 1.0),
         ('Empuje frontal −15 %', dict(g0=p['g0'] * 0.85), 1.0), ('Empuje frontal +15 %', dict(g0=p['g0'] * 1.15), 1.0), ('Rigidez de cabeceo −15 %', dict(Ksp=p['Ksp'] * 0.85), 1.0)]
    return V


def todo(agente=None):
    pnom, pol, lqr = bq.nucleos(agente)
    ctrl = [('DQN', 'dqn', COL['dqn']), ('LQR+I', 'lqr', COL['rei'])]
    filas = []
    for modo, nombre, T in ((1, 'cambios de referencia', 82.0), (2, 'perturbaciones de voltaje', 62.0)):
        S = []
        for nom, tipo, col in ctrl:
            s = bq.simular(bq.bloques(pol, lqr)[tipo], pnom, modo, (0, 0), T, 1.0, semilla=5)
            S.append((nom, s, col))
            mt = metricas(s)
            filas.append([f'{modo}: {nombre}', nom, f'{mt["t_control"]:.1f} s', f'{mt["IAE_p"]:.1f}', f'{mt["IAE_y"]:.1f}', f'{mt["ess_p"]:.2f}', f'{mt["ess_y"]:.2f}',
                          f'{mt["Vrms0"]:.1f} / {mt["Vrms1"]:.1f}', 'no' if mt['paro'] == 0 else f'SI ({mt["paro"]})'])
        figura(S, f'Bloque todo en uno, modo {modo}: {nombre}', f'2gdl_bloque_modo{modo}.png')
    tabla_md('2gdl_bloque.md', ['Modo', 'Controlador', 'Inicio del control', 'IAE θ [° s]', 'IAE ψ [° s]', 'e_ss θ [°]', 'e_ss ψ [°]', 'V RMS V0 / V1 [V]', 'Paro'], filas)
    for f in filas:
        print(' | '.join(f))
    filas = []
    for nom_v, cambios, sy in variantes(pnom):
        q = dict(pnom, **cambios)
        fila = [nom_v]
        for nom, tipo, col in ctrl:
            mt = metricas(bq.simular(bq.bloques(pol, lqr)[tipo], q, 1, (0, 0), 82.0, sy, semilla=6))
            if not mt['control']:
                fila.append(f'no llegó a controlar (paro {mt["paro"]})')
            else:
                fila.append(f'{mt["IAE_p"]:.0f} / {mt["IAE_y"]:.0f}' + ('' if mt['paro'] == 0 else f', PARO {mt["paro"]}'))
        filas.append(fila)
        print(' | '.join(fila))
    rng = np.random.default_rng(31)
    d = m.preparar(); res = {n: [] for n, _, _ in ctrl}; paros = {n: 0 for n, _, _ in ctrl}
    for i in range(20):
        q = m.muestrear(pnom, d['cfg']['dr'], rng); sy = 1.0 if rng.random() < 0.5 else -1.0
        for nom, tipo, col in ctrl:
            mt = metricas(bq.simular(bq.bloques(pol, lqr)[tipo], q, 1, (0, 0), 82.0, sy, semilla=100 + i))
            if mt['control'] and mt['paro'] == 0:
                res[nom].append(mt['IAE_p'] + mt['IAE_y'] / 3)
            else:
                paros[nom] += 1
    filas.append(['20 plantas sorteadas, mediana del IAE θ + IAE ψ / 3'] + [f'{np.median(res[n]):.0f} ({paros[n]} paros)' if res[n] else f'{paros[n]} paros' for n, _, _ in ctrl])
    print(filas[-1])
    tabla_md('2gdl_bloque_variantes.md', ['Planta', 'DQN: IAE θ / ψ [° s]', 'LQR+I: IAE θ / ψ [° s]'], filas)


if __name__ == '__main__':
    todo(sys.argv[1] if len(sys.argv) > 1 else None)
