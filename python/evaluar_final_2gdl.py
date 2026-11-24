import os, sys, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.io import loadmat
import aero2_2gdl as m
import bloque_2gdl as bq
from evaluar_gemelo import COL, guardar, tabla_md

Ts = 0.05
AJ = dict(signo_guinada=1.0)
ROB = ('Jp', 'Ksp', 'Dp', 'Jy0', 'Dy', 'g0', 'g1')
EVENTOS = [(15.0, 15.5, 'empujón de guiñada'), (26.0, 32.0, 'guiñada sostenida en +35°'), (42.0, 42.3, 'empujón de cabeceo'), (50.0, 53.0, 'cabeceo sostenido en −10°')]


def regreso(t, e, t0, banda, tmax):
    k = np.where((t >= t0) & (t < t0 + tmax))[0]
    em = np.convolve(np.abs(e), np.ones(10) / 10, mode='same')
    fuera = np.where(em[k] >= banda)[0]
    if not len(fuera):
        return 0.0
    if fuera[-1] == len(k) - 1:
        return tmax
    return float(t[k[fuera[-1] + 1]] - t0)


def mano(b, p, semilla=1):
    S = bq.simular(b, p, 3, (0.0, 0.0), 65.0, 1.0, semilla=semilla, pert=lambda t, x: bq.mano(t, x, p))
    R = S['R']; t = S['t']
    ep = R[:, 2] - R[:, 0]; ey = (R[:, 3] - R[:, 1] + 180) % 360 - 180
    q = (t > 5) & (t < 15)
    c = (t > 2)
    return S, dict(paro=int(np.max(R[:, 8])), r1=regreso(t, ey, 15.5, 8.0, 10.4), r2=regreso(t, ey, 32.0, 8.0, 9.9), r3=regreso(t, ep, 42.3, 3.0, 7.6), r4=regreso(t, ep, 53.0, 3.0, 11.9),
                   qth=float(np.mean(np.abs(ep[q]))), qps=float(np.mean(np.abs(ey[q]))), Vrms0=float(np.sqrt(np.mean(R[c, 4] ** 2))), Vrms1=float(np.sqrt(np.mean(R[c, 5] ** 2))))


def escalones(b, p, modo, semilla=5):
    T = 82.0 if modo == 1 else 62.0
    S = bq.simular(b, p, modo, (0.0, 0.0), T, 1.0, semilla=semilla)
    R = S['R']
    k0 = np.where(R[:, 7] == 2)[0][0]; r = R[k0:]
    ep = r[:, 2] - r[:, 0]; ey = (r[:, 3] - r[:, 1] + 180) % 360 - 180
    M = round(2 / Ts)
    fines = [f for f in list(bq.cambios(r)) + [len(r) - 1] if f > M]
    return S, dict(paro=int(np.max(R[:, 8])), IAE_p=float(np.sum(np.abs(ep)) * Ts), IAE_y=float(np.sum(np.abs(ey)) * Ts),
                   ess_p=float(np.mean([np.mean(np.abs(ep[f - M:f])) for f in fines])), ess_y=float(np.mean([np.mean(np.abs(ey[f - M:f])) for f in fines])),
                   Vrms0=float(np.sqrt(np.mean(r[:, 4] ** 2))), Vrms1=float(np.sqrt(np.mean(r[:, 5] ** 2))))


def figura(S, titulo, archivo, eventos=None):
    fig, ax = plt.subplots(4, 1, figsize=(10.5, 9), sharex=True, gridspec_kw=dict(height_ratios=[2, 2, 1, 1]))
    primero = True
    for nom, s, col in S:
        t = s['t']; R = s['R']
        if primero:
            ax[0].plot(t, R[:, 2], color=COL['ref'], lw=1.1, ls='--', label='referencia')
            ax[1].plot(t, R[:, 3], color=COL['ref'], lw=1.1, ls='--')
            for a0, a1, _ in (eventos or []):
                for a in ax:
                    a.axvspan(a0, a1, color=COL['medido'], alpha=0.16, lw=0)
            primero = False
        ax[0].plot(t, R[:, 0], color=col, lw=1.6, label=nom)
        ax[1].plot(t, R[:, 1], color=col, lw=1.6)
        ax[2].step(t, R[:, 4], where='post', color=col, lw=0.9)
        ax[3].step(t, R[:, 5], where='post', color=col, lw=0.9)
    ax[0].set_ylabel('cabeceo θ [°]'); ax[1].set_ylabel('guiñada ψ [°]'); ax[2].set_ylabel('V0 [V]'); ax[3].set_ylabel('V1 [V]'); ax[3].set_xlabel('t [s]')
    ax[0].set_title(titulo); ax[0].legend(loc='best', fontsize=8, ncol=3)
    guardar(fig, archivo)


def s(x):
    return f'{x:.1f} s' if x < 99 else '—'


def principales(pn, ctrl):
    filas = []; Sm = []
    for nom, b, col in ctrl:
        S, r = mano(b(), pn)
        Sm.append((nom, S, col))
        filas.append([nom, s(r['r1']), s(r['r2']), s(r['r3']), s(r['r4']), f'{r["qth"]:.2f} / {r["qps"]:.2f}', f'{r["Vrms0"]:.1f} / {r["Vrms1"]:.1f}', 'no' if r['paro'] == 0 else f'SI ({r["paro"]})'])
    figura(Sm, 'Sostener [0 0] con manos (gemelo nominal, ±12 V). Franjas: empujones y sostener con la mano', '2gdl_final_mano.png', EVENTOS)
    tabla_md('2gdl_final_mano.md', ['Controlador', 'Guiñada tras empujón', 'Guiñada tras soltarla', 'Cabeceo tras empujón', 'Cabeceo tras soltarlo', 'Error quieto θ / ψ [°]', 'V RMS V0 / V1 [V]', 'Paro'], filas)
    filas = []
    for modo, nombre in ((1, 'cambios de referencia'), (2, 'perturbaciones de voltaje')):
        Sm = []
        for nom, b, col in ctrl:
            S, r = escalones(b(), pn, modo)
            Sm.append((nom, S, col))
            filas.append([f'{modo}: {nombre}', nom, f'{r["IAE_p"]:.1f}', f'{r["IAE_y"]:.1f}', f'{r["ess_p"]:.2f}', f'{r["ess_y"]:.2f}', f'{r["Vrms0"]:.1f} / {r["Vrms1"]:.1f}', 'no' if r['paro'] == 0 else f'SI ({r["paro"]})'])
        ev = [(20, 23, ''), (40, 43, '')] if modo == 2 else None
        figura(Sm, f'Bloque de Simulink, modo {modo}: {nombre} (gemelo nominal, ±12 V)', f'2gdl_final_modo{modo}.png', ev)
    tabla_md('2gdl_final_bloque.md', ['Modo', 'Controlador', 'IAE θ [° s]', 'IAE ψ [° s]', 'e_ss θ [°]', 'e_ss ψ [°]', 'V RMS V0 / V1 [V]', 'Paro'], filas)


def robustez(pn, ctrl, n_azar=40):
    casos = [{k: 1 + 0.02 * sg} for k in ROB for sg in (-1, 1)]
    rng = np.random.default_rng(7)
    casos += [{k: 1 + 0.02 * (2 * rng.random() - 1) for k in ROB} for _ in range(n_azar)]
    filas = []; datos = {}
    for nom, b, col in ctrl:
        _, r0 = escalones(b(), pn, 1)
        _, h0 = mano(b(), pn)
        J0 = r0['IAE_p'] + r0['IAE_y'] / 3; H0 = h0['r1'] + h0['r2'] + h0['r3'] + h0['r4']
        cj = []; ch = []; paros = 0
        for caso in casos:
            q = dict(pn)
            for k, f in caso.items():
                q[k] = pn[k] * f
            _, r = escalones(b(), q, 1)
            _, h = mano(b(), q)
            paros += (r['paro'] > 0) + (h['paro'] > 0)
            cj.append(100 * ((r['IAE_p'] + r['IAE_y'] / 3) / J0 - 1))
            ch.append(h['r1'] + h['r2'] + h['r3'] + h['r4'] - H0)
        cj = np.array(cj); ch = np.array(ch); datos[nom] = (cj, ch, col)
        filas.append([nom, f'{J0:.1f}', f'{cj.min():+.1f} a {cj.max():+.1f}', f'{np.mean(np.abs(cj)):.1f}', f'{H0:.1f} s', f'{ch.min():+.1f} a {ch.max():+.1f} s', str(paros)])
    tabla_md('2gdl_final_robustez.md', ['Controlador', 'IAE combinado nominal, modo 1 [° s]', 'Cambio del IAE [%]', 'Cambio medio abs. [%]', 'Suma de regresos nominal, manos', 'Cambio de la suma', 'Paros'], filas)
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2))
    nombres = list(datos)
    for j, (a, tit) in enumerate(zip(ax, ('Cambio del IAE combinado, modo 1 [%]', 'Cambio de la suma de regresos, manos [s]'))):
        bp = a.boxplot([datos[n][j] for n in nombres], tick_labels=nombres, patch_artist=True, widths=0.5)
        for caja, n in zip(bp['boxes'], nombres):
            caja.set_facecolor(datos[n][2]); caja.set_alpha(0.8); caja.set_edgecolor(COL['ref'])
        for k in ('whiskers', 'caps', 'medians', 'fliers'):
            for e in bp[k]:
                e.set_color(COL['ref'])
        a.set_title(tit, fontsize=10)
    fig.suptitle(f'±2 % en {", ".join(ROB)} ({len(casos)} casos)', color=COL['texto'])
    guardar(fig, '2gdl_final_robustez.png')
    return filas


def plantas(pn, cfg, ctrl, n=30):
    rng = np.random.default_rng(99)
    P = [m.muestrear_valida(pn, cfg['dr'], rng, 0.8) for _ in range(n)]
    filas = []
    for nom, b, col in ctrl:
        F = []; paros = 0
        for i, q in enumerate(P):
            _, h = mano(b(), q, semilla=200 + i)
            paros += h['paro'] > 0
            F.append([h['r1'], h['r2'], h['r3'], h['r4']])
        F = np.array(F)
        filas.append([nom, str(paros)] + [f'{np.median(F[:, j]):.1f} / {np.percentile(F[:, j], 90):.1f}' for j in range(4)])
    tabla_md('2gdl_final_plantas.md', ['Controlador', 'Paros', 'Guiñada tras empujón [s]', 'Guiñada tras soltarla [s]', 'Cabeceo tras empujón [s]', 'Cabeceo tras soltarlo [s]'], filas)
    return filas


def entrenamiento():
    a = loadmat(os.path.join(m.RES, 'agente_gemelo2_r17_s22.mat'), squeeze_me=True, struct_as_record=False)
    fig, ax = plt.subplots(2, 1, figsize=(10, 6.5), sharex=True)
    ax[0].plot(a['curva'].episodio, a['curva'].promedio, color=COL['dqn'], lw=1.5)
    T = np.atleast_2d(a['tabla'])
    J = np.where(T[:, 5] > 1e4, np.nan, T[:, 5])
    ax[1].semilogy(T[:, 0], J, '-o', color=COL['dqn'], ms=3, lw=1.0)
    k = np.where(T[:, 0] == 325.0)[0]
    if len(k):
        ax[1].semilogy(T[k[0], 0], T[k[0], 5], '*', color=COL['medido'], ms=15, label='red entregada (episodio 325)')
        ax[1].legend(fontsize=8)
    ax[0].set_ylabel('Recompensa (promedio de 25)'); ax[0].set_title('Ronda 17: parte de la red de la ronda 16, 1500 episodios, semilla 22')
    ax[1].set_ylabel('Costo de validación'); ax[1].set_xlabel('Episodio'); ax[1].set_title('Bloque completo con manos, cambios de referencia y perturbaciones (8 casos)')
    guardar(fig, '2gdl_final_entrenamiento.png')
    tabla_md('2gdl_final_agente.md', ['Ronda', 'Semilla', 'Episodios', 'Tiempo', 'Pasos de experiencia', 'Red entregada'],
             [['17 (parte de la 16)', '22', '1500', f"{float(a['tiempo']) / 60:.0f} min", f"{float(a['pasos']) / 1e6:.2f} millones", 'episodio 325, elegida entre las 8 mejores en 12 plantas independientes']])


if __name__ == '__main__':
    pn, pol, lqr = bq.nucleos()
    cfg = m.preparar()['cfg']
    ctrl = [('DQN r17', lambda: bq.Bloque('dqn', pol, AJ), COL['dqn']), ('LQR+I', lambda: bq.Bloque('lqr', lqr, AJ), COL['rei'])]
    que = sys.argv[1:] or ['principales', 'robustez', 'plantas', 'entrenamiento']
    if 'principales' in que:
        principales(pn, ctrl)
    if 'robustez' in que:
        for f in robustez(pn, ctrl):
            print(' | '.join(f))
    if 'plantas' in que:
        for f in plantas(pn, cfg, ctrl):
            print(' | '.join(f))
    if 'entrenamiento' in que:
        entrenamiento()
