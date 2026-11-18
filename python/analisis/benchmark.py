import sys, math, numpy as np
sys.path.insert(0, '/home/claude/aero2-dqn-equipo2/python')
import aero2_2gdl as m, bloque_2gdl as bq
D2R = math.pi / 180
pn = m.cargar_config('/home/claude/trabajo/gemelo2_r12.json')[0]


def regreso(t, e, t0, banda, tmax):
    k = np.where((t >= t0) & (t < t0 + tmax))[0]
    em = np.convolve(np.abs(e), np.ones(10) / 10, mode='same')
    fuera = np.where(em[k] >= banda)[0]
    if not len(fuera):
        return 0.0
    if fuera[-1] == len(k) - 1:
        return tmax
    return float(t[k[fuera[-1] + 1]] - t0)


def prueba(bloque, p, etiqueta, mostrar=False):
    S = bq.simular(bloque, p, 3, (0.0, 0.0), 65.0, 1.0, semilla=800, ruido=True, pert=bq.pert_costo(4, p))
    R = S['R']; t = S['t']
    ey = (R[:, 3] - R[:, 1] + 180) % 360 - 180; ep = R[:, 2] - R[:, 0]
    r = [regreso(t, ey, 15.5, 8.0, 10.4), regreso(t, ey, 32.0, 8.0, 9.9), regreso(t, ep, 42.3, 3.0, 7.6), regreso(t, ep, 53.0, 3.0, 11.9)]
    quieto = (np.mean(np.abs(ep[(t > 5) & (t < 15)])), np.mean(np.abs(ey[(t > 5) & (t < 15)])))
    print(f'{etiqueta:34s} paro {int(np.max(R[:, 8]))} | psi empujon {r[0]:4.1f} s, psi soltar {r[1]:4.1f} s | th empujon {r[2]:4.1f} s, th soltar {r[3]:4.1f} s | quieto {quieto[0]:.1f}/{quieto[1]:.1f} grados | |V| rms {np.sqrt(np.mean(S["V"][:, 0]**2)):.1f}/{np.sqrt(np.mean(S["V"][:, 1]**2)):.1f}', flush=True)
    if mostrar:
        for tt in range(30, 46, 1):
            k = int(tt / 0.05); print(f'     t {tt} th {R[k,0]:6.1f} psi {R[k,1]:6.1f} V {R[k,4]:6.1f} {R[k,5]:6.1f}')
    return r


if __name__ == '__main__':
    sys.path.insert(0, '/home/claude/trabajo/lqr')
    from lqr_acoplado import disenar
    pol = m.cargar_pol('/home/claude/aero2-dqn-equipo2/resultados/2gdl/agente_gemelo2.mat')
    pol8 = m.cargar_pol('/home/claude/aero2-dqn-equipo2/resultados/2gdl/agente_gemelo2_r8_s5.mat')
    for nombre, q in (('nominal', dict(pn)), ('cola debil', dict(pn, ky=0.2, g1=0.45, rinv1=0.88, tcy=0.0035, Jy0=0.015, Dy=0.004)), ('friccion alta', dict(pn, ky=-0.5, g1=2.2, rinv1=0.81, tcy=0.018, Jy0=0.045, Dy=0.001))):
        print('== planta', nombre)
        prueba(bq.Bloque('dqn', pol, dict(rearme=0.0, signo_guinada=1.0)), q, 'DQN r16')
        prueba(bq.Bloque('dqn', pol8, dict(rearme=0.0, signo_guinada=1.0)), q, 'DQN r8 s5 (lab)')
        for et, Q, R in (('LQR+I base', None, None),
                         ('LQR+I rapido', (1 / (3 * D2R) ** 2, 0.05, 1 / (4 * D2R) ** 2, 0.05, 20.0, 5.0), (1 / 0.004 ** 2, 1 / 0.004 ** 2)),
                         ('LQR+I muy rapido', (1 / (2 * D2R) ** 2, 0.02, 1 / (2 * D2R) ** 2, 0.02, 40.0, 10.0), (1 / 0.006 ** 2, 1 / 0.006 ** 2))):
            kw = {} if Q is None else dict(Q=Q, R=R)
            K = disenar(q, 0.05, ky=0.0, **kw)
            c = m.controlador_lqr(q, 0.05, 12.0, K=K)
            prueba(bq.Bloque('lqr', c, dict(rearme=0.0, signo_guinada=1.0)), q, et, mostrar=(et == 'LQR+I rapido' and nombre == 'nominal'))
