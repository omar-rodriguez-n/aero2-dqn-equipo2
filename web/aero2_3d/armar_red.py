import sys, json, re, numpy as np
import os
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RAIZ, 'python'))
import aero2_2gdl as m, bloque_2gdl as bq

agente, log, nombre, salida = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
pol = m.cargar_pol(agente)
pj = {k: (pol[k].tolist() if isinstance(pol[k], np.ndarray) else pol[k]) for k in ('W1', 'b1', 'W2', 'b2', 'W3', 'b3', 'A', 'thn', 'wn', 'psn', 'rn', 'zn', 'zyn', 'Vmax', 'Vsat', 'Ts', 'episodio', 'fy')}
base = m.cargar_config(os.path.join(RAIZ, 'config', 'gemelo2_aero2_r12.json'))[0]
claves = ['Jp', 'Ksp', 'Dp', 'ka', 'tc', 'th0', 'Dt', 'Jy0', 'Jc', 'Dy', 'tcy', 'kay', 'kp', 'ky', 'cg', 'Rm', 'kt', 'km', 'Jeq', 'kv', 'kq', 'kf', 'rinv', 'rinv1', 'g0', 'g1', 'rho', 'Vd', 'qp', 'qy', 'retardo', 'pruido', 'sigF', 'tauF', 'tope_inf', 'tope_sup', 'ktope', 'ctope']
plantas = {
    'nominal': dict(base),
    'cola_debil': dict(base, ky=0.2, g1=0.45, rinv1=0.88, tcy=0.0035, Jy0=0.015, Dy=0.004),
    'friccion_alta': dict(base, ky=-0.5, g1=2.2, rinv1=0.81, tcy=0.018, Jy0=0.045, Dy=0.001),
    'ky_pos': dict(base, ky=1.0),
    'ky_neg': dict(base, ky=-1.0),
}
info = {n: dict(cola=round(m.cola_sobre_friccion(p), 2), cola_rev=round(m.cola_sobre_friccion(p) * p['rinv1'], 2)) for n, p in plantas.items()}
ep, J = [], []
for l in open(log):
    r = re.search(r'ep (\d+)/(\d+).*J_val\s+([\d.]+)', l)
    if r:
        ep.append(int(r.group(1))); J.append(float(r.group(3)))
total = int(re.search(r'ep \d+/(\d+)', open(log).read()).group(1))
e_el = int(pol['episodio'])
J_el = J[ep.index(e_el)] if e_el in ep else min(J)
curva = dict(episodio=ep, J=J, elegido=e_el, Jelegido=J_el,
             texto=f'Entrenamiento de {total} episodios de 30 s en el gemelo, con plantas sorteadas en cada episodio (fricción, empuje, acoplamientos), empujones, perturbaciones de voltaje y arranques tipo rearme. Cada 25 episodios la red se prueba con el bloque completo y se guardan las mejores.',
             nota=f'La red elegida es la del episodio {e_el}. No es la última: se escogió probando las mejores candidatas en plantas que el entrenamiento no vio.')
aj = dict(bq.AJUSTES, signo_guinada=1.0)
json.dump(dict(nombre=nombre, pol=pj, plantas={k: {c: float(v[c]) for c in claves} for k, v in plantas.items()}, info=info, ajustes=aj, curva=curva), open(salida, 'w'))
print('listo', salida, 'episodio', e_el, 'J', round(J_el))
