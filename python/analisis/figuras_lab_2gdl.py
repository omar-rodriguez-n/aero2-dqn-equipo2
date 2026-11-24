import os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.io import loadmat
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from evaluar_gemelo import COL, guardar, tabla_md
import aero2_2gdl as m

LAB = os.path.join(m.RAIZ, 'datos', 'laboratorio')
CORRIDAS = [
    ('17 nov', 'lab_17nov_EXP2_manual_dqn_01.mat', 'volteados', 'red de la mañana del 17 nov', 'la guiñada se fue hasta −55° con perturbaciones; paro de cabeceo a los 37 s'),
    ('17 nov', 'lab_17nov_EXP2_dqn_final_01.mat', 'volteados', 'r8 s5', 'cabeceo quieto en ±1.5° sin manos; con empujones y la guiñada sostenida, paro de cabeceo a los 35 s (todavía sin rearme) y la guiñada se atoró lejos de 0'),
    ('24 nov', 'lab_24nov_EXP2_dqn_final_r17_motores_volteados.mat', 'volteados', 'r17', 'guiñada en ±2.5°, pero el cabeceo osciló de −13° a +5°'),
    ('24 nov', 'lab_24nov_EXP2_r17_motoresbien_sostener.mat', 'bien armados', 'r17', 'sostuvo [0 0] los 36 s'),
    ('24 nov', 'lab_24nov_EXP2_r17_motoresbien_empujon.mat', 'bien armados', 'r17', 'sostuvo [0 0]; empujón a los 36 s: el cabeceo regresó, la guiñada quedó en −3° a −4°'),
]


def cargar(f):
    d = loadmat(os.path.join(LAB, f))['data']
    return d[0], d[1:]


def tabla():
    filas = []
    for fecha, f, mot, red, nota in CORRIDAS:
        t, R = cargar(f)
        c = R[7] == 2
        if c.any():
            k = np.where(c)[0][0]
            k = k + np.searchsorted(t[k:], t[k] + 5.0)
            th = R[0, k:]; ps = R[1, k:]
            q = f'{np.sqrt(np.mean(th ** 2)):.1f}° / {np.sqrt(np.mean(ps ** 2)):.1f}°'
            mx = f'{np.max(np.abs(th)):.1f}° / {np.max(np.abs(ps)):.1f}°'
        else:
            q = mx = '—'
        paro = int(np.max(R[8]))
        filas.append([f'{fecha}, {t[-1]:.0f} s', mot, red, q, 'no' if paro == 0 else f'SI ({paro})', nota])
    tabla_md('2gdl_lab_corridas.md', ['Corrida', 'Motores', 'Red', 'RMS θ / ψ', 'Paro', 'Qué pasó'], filas)


def comparacion():
    sel = [(CORRIDAS[2], 'r17 con los motores volteados (24 nov)'), (CORRIDAS[3], 'r17 con los motores bien armados (24 nov)')]
    fig, ax = plt.subplots(2, 1, figsize=(10.5, 6.2), sharex=True)
    for a, ((fecha, f, mot, red, nota), tit) in zip(ax, sel):
        t, R = cargar(f)
        a.axhspan(-1, 1, color=COL['rejilla'], alpha=0.18, lw=0)
        a.plot(t, R[0], color=COL['rei'], lw=1.5, label='cabeceo θ')
        a.plot(t, R[1], color=COL['dqn'], lw=1.5, label='guiñada ψ')
        a.axhline(0, color=COL['ref'], lw=0.8, ls='--')
        a.set_ylim(-15, 8); a.set_ylabel('ángulo [°]'); a.set_title(tit); a.legend(loc='lower left', fontsize=8, ncol=2)
    ax[1].set_xlabel('t [s]'); ax[1].set_xlim(0, 40)
    guardar(fig, '2gdl_lab_volteados_vs_bien.png')


def empujon():
    fecha, f, mot, red, nota = CORRIDAS[4]
    t, R = cargar(f)
    fig, ax = plt.subplots(3, 1, figsize=(10.5, 8), sharex=True, gridspec_kw=dict(height_ratios=[2, 1, 1]))
    ax[0].axhspan(-1, 1, color=COL['rejilla'], alpha=0.18, lw=0)
    ax[0].axvspan(35.8, 37.3, color=COL['medido'], alpha=0.18, lw=0)
    ax[0].plot(t, R[0], color=COL['rei'], lw=1.5, label='cabeceo θ')
    ax[0].plot(t, R[1], color=COL['dqn'], lw=1.5, label='guiñada ψ')
    ax[0].axhline(0, color=COL['ref'], lw=0.8, ls='--')
    ax[0].set_ylabel('ángulo [°]'); ax[0].legend(loc='lower left', fontsize=8, ncol=2)
    ax[0].set_title('r17 con los motores bien armados: sostener [0 0] y empujón a los 36 s (franja amarilla)')
    k = 25
    ax[1].plot(t, np.convolve(R[4], np.ones(k) / k, 'same'), color=COL['rei'], lw=1.0); ax[1].set_ylabel('V0 [V]')
    ax[2].plot(t, np.convolve(R[5], np.ones(k) / k, 'same'), color=COL['dqn'], lw=1.0); ax[2].set_ylabel('V1 [V]'); ax[2].set_xlabel('t [s]')
    for a in ax[1:]:
        a.set_ylim(-13, 13); a.axhline(0, color=COL['ref'], lw=0.6, ls='--')
    ax[2].set_xlim(0, t[-1])
    guardar(fig, '2gdl_lab_empujon.png')


if __name__ == '__main__':
    tabla(); comparacion(); empujon()
