import sys, json, re, numpy as np
import os
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RAIZ, 'python'))
import aero2_2gdl as m, bloque_2gdl as bq

config, salida = sys.argv[1], sys.argv[2]
claves = ['Jp', 'Ksp', 'Dp', 'ka', 'tc', 'th0', 'Dt', 'Jy0', 'Jc', 'Dy', 'tcy', 'kay', 'kp', 'ky', 'cg', 'Rm', 'kt', 'km', 'Jeq', 'kv', 'kq', 'kf', 'rinv', 'rinv1', 'g0', 'g1', 'rho', 'Vd', 'qp', 'qy', 'retardo', 'pruido', 'sigF', 'tauF', 'tope_inf', 'tope_sup', 'ktope', 'ctope']
base = m.cargar_config(config)[0]
plantas = {
    'identificada': dict(base),
    'friccion_alta': dict(base, tcy=0.0045, g1=base['g1'] * 0.8),
    'cola_debil': dict(base, g1=base['g1'] * 0.8, rinv1=0.65),
    'ky_neg': dict(base, ky=-0.4),
    'ky_pos': dict(base, ky=0.3),
}
info = {n: dict(cola=round(m.cola_sobre_friccion(p), 2), cola_rev=round(m.cola_sobre_friccion(p) * p['rinv1'], 2)) for n, p in plantas.items()}
redes = {}
for arg in sys.argv[3:]:
    clave, resto = arg.split('=', 1)
    nombre, agente, log, nota = resto.split('|')
    pol = m.cargar_pol(agente)
    pj = {k: (pol[k].tolist() if isinstance(pol[k], np.ndarray) else pol[k]) for k in ('W1', 'b1', 'W2', 'b2', 'W3', 'b3', 'A', 'thn', 'wn', 'psn', 'rn', 'zn', 'zyn', 'Vmax', 'Vsat', 'Ts', 'episodio', 'fy')}
    ep, J = [], []
    texto = open(log).read()
    for l in texto.splitlines():
        r = re.search(r'ep (\d+)/(\d+).*J_val\s+([\d.]+)', l)
        if r:
            ep.append(int(r.group(1))); J.append(float(r.group(3)))
    total = int(re.search(r'ep \d+/(\d+)', texto).group(1))
    e_el = int(pol['episodio'])
    J_el = J[ep.index(e_el)] if e_el in ep else min(J)
    curva = dict(episodio=ep, J=J, elegido=e_el, Jelegido=J_el,
                 texto=f'Entrenamiento de {total} episodios de 30 s en el gemelo, con plantas sorteadas alrededor de la identificada, empujones y sostener con la mano en los dos ejes, perturbaciones de voltaje y arranques tipo rearme. Cada 25 episodios la red se prueba con el bloque completo (signo fijo, desde reposo) y se guardan las 8 mejores.',
                 nota=nota)
    redes[clave] = dict(nombre=nombre, pol=pj, curva=curva)
aj = dict(bq.AJUSTES, signo_guinada=1.0)
json.dump(dict(redes=redes, plantas={k: {c: float(v[c]) for c in claves} for k, v in plantas.items()}, info=info, ajustes=aj), open(salida, 'w'))
print('listo', list(redes), info)
