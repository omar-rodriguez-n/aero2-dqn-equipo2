import sys, numpy as np
from scipy.io import loadmat
sys.path.insert(0, '/home/claude/aero2-dqn-equipo2/python')
import aero2_2gdl as m
import bloque_2gdl as bq

R = '/home/claude/aero2-dqn-equipo2/resultados/2gdl/'
POL = dict(r17=m.cargar_pol(R + 'agente_gemelo2.mat'), r8=m.cargar_pol(R + 'agente_gemelo2_r8_s5.mat'))


def replay(f, red, vref_cab, signo=1.0, fy=None):
    d = loadmat(f)['data']
    pol = dict(POL[red])
    if fy is not None:
        pol['fy'] = fy
    b = bq.Bloque('dqn', pol, dict(signo_guinada=signo, vref_cab=vref_cab))
    N = d.shape[1]
    V = np.zeros((N, 2)); F = np.zeros(N)
    for j in range(N):
        cc = round(d[1, j] / 360 * 2880); cg = round(d[2, j] / 360 * 4096)
        v, reg = b.paso(cc, cg, d[7, j], (0.0, 0.0), j * 0.002)
        V[j] = v; F[j] = reg[7]
    return d, V, F


if __name__ == '__main__':
    for f in sys.argv[1:]:
        print(f.split('/')[-1])
        for red in ('r17', 'r8'):
            for vc in (5.0, 10.0, 15.0, 20.0, 30.0, 0.0):
                for fy in (None, 1.0, 0.9875):
                    d, V, F = replay(f, red, vc, fy=fy)
                    e = np.abs(V - d[5:7].T)
                    print(f'  {red} vref_cab {vc:5.1f} fy {fy}: err max {e.max():.3f} V, medio {e.mean():.4f} V, coinciden {np.mean(e.max(1) < 1e-6) * 100:.1f}%')
