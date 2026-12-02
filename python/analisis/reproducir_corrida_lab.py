import os, sys
import numpy as np
from scipy.io import loadmat
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
import aero2_2gdl as m
import bloque_2gdl as bq

RES = os.path.join(os.path.dirname(os.path.dirname(AQUI)), 'resultados', '2gdl')
REDES = dict(r17='agente_gemelo2.mat', r8='agente_gemelo2_r8_s5.mat')


def reproducir(archivo, pol):
    d = loadmat(archivo)['data']
    b = bq.Bloque('dqn', pol, dict(signo_guinada=1.0))
    V = np.zeros((d.shape[1], 2))
    for j in range(d.shape[1]):
        cc = round(d[1, j] / 360 * 2880)
        cg = round(d[2, j] / 360 * 4096)
        V[j], _ = b.paso(cc, cg, d[7, j], (0.0, 0.0), j * 0.002)
    return np.abs(V - d[5:7].T)


if __name__ == '__main__':
    pols = {k: m.cargar_pol(os.path.join(RES, f)) for k, f in REDES.items()}
    for archivo in sys.argv[1:]:
        print(os.path.basename(archivo))
        for nombre, pol in pols.items():
            e = reproducir(archivo, pol)
            print(f'  {nombre}: diferencia maxima {e.max():.3f} V, muestras iguales {np.mean(e.max(1) < 1e-6) * 100:.1f} %')
