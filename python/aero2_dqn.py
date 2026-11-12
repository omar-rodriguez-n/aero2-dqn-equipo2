import os
for _v in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import sys, json, math, time
import numpy as np
from scipy.io import savemat, loadmat
from multiprocessing import Pool

D2R = math.pi / 180


def cargar_json(archivo):
    with open(archivo, encoding='utf-8') as f:
        d = json.load(f)
    esc = d['escenarios']
    if isinstance(esc, dict):
        esc = [esc]
    d['escenarios'] = {e['nombre']: {k: (np.asarray(v, float).ravel() if isinstance(v, list) else v) for k, v in e.items()} for e in esc}
    d['cfg']['A'] = np.asarray(d['cfg']['A'], float).ravel()
    s = d.get('semillas', 1)
    d['semillas'] = [int(x) for x in (s if isinstance(s, list) else [s])]
    return d


def par_rotor(u, p):
    u = min(max(u, -p['Vmax']), p['Vmax'])
    vp = max(u - p['dzp'], 0.0)
    vn = max(-u - p['dzn'], 0.0)
    return p['Kp'] * ((1 - p['cp']) * vp + p['cp'] * vp * vp / p['Vmax']) - p['Kn'] * ((1 - p['cn']) * vn + p['cn'] * vn * vn / p['Vmax'])


def _acel(th, w, trq, td, p):
    return (trq - p['Dp'] * w - p['Ksp'] * math.sin(th) - p['tc'] * math.tanh(w / 0.02) + td) / p['Jp']


def paso(x, u, td, p, Ts, n=5):
    h = Ts / n
    ts = par_rotor(u, p)
    if p['tm'] > 1e-4:
        a = math.exp(-h / p['tm']); am = math.exp(-h / (2 * p['tm'])); tr = x[2]
    else:
        a = am = 0.0; tr = ts
    th, w = x[0], x[1]
    for _ in range(n):
        tmid = ts + (tr - ts) * am
        tfin = ts + (tr - ts) * a
        k1t, k1w = w, _acel(th, w, tr, td, p)
        k2t, k2w = w + 0.5 * h * k1w, _acel(th + 0.5 * h * k1t, w + 0.5 * h * k1w, tmid, td, p)
        k3t, k3w = w + 0.5 * h * k2w, _acel(th + 0.5 * h * k2t, w + 0.5 * h * k2w, tmid, td, p)
        k4t, k4w = w + h * k3w, _acel(th + h * k3t, w + h * k3w, tfin, td, p)
        th += h / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
        w += h / 6 * (k1w + 2 * k2w + 2 * k3w + k4w)
        tr = tfin
    return [th, w, tr]


def incremental(modo):
    return modo.startswith('incremental')


def con_integral(modo):
    return modo.endswith('integral')


def observacion(m, e, west, ref, u, z):
    if m['modo'] == 'incremental':
        return np.array([e / m['thn'], west / m['wn'], ref / m['thn'], u / m['Vmax']])
    if m['modo'] == 'incremental_integral':
        return np.array([e / m['thn'], west / m['wn'], ref / m['thn'], u / m['Vmax'], z / m['zn']])
    if m['modo'] == 'absoluto_integral':
        return np.array([e / m['thn'], west / m['wn'], ref / m['thn'], z / m['zn']])
    return np.array([e / m['thn'], west / m['wn'], ref / m['thn']])


def recompensa(e, west, du, u, cfg, Vmax):
    R = cfg['rec']; en = e / cfg['thn']; wn = west / cfg['wn']
    if R['tipo'] == 'cuadratica':
        return -(R['we'] * en ** 2 + R['wv'] * wn ** 2 + R['wdu'] * (du / Vmax) ** 2 + R['wu'] * (u / Vmax) ** 2)
    if R['tipo'] == 'absoluta':
        return -(R['we'] * abs(en) + R['wv'] * abs(wn) + R['wdu'] * abs(du) / Vmax + R['wu'] * abs(u) / Vmax)
    gs = math.exp(-(e / R['sig']) ** 2)
    if R.get('sig2', 0) > 0:
        gs = 0.5 * gs + 0.5 * math.exp(-(e / R['sig2']) ** 2)
    return gs - R['we'] * abs(en) - R['wv'] * wn ** 2 - R['wdu'] * (du / Vmax) ** 2


def muestrear_planta(pnom, dr, rng):
    p = dict(pnom)
    if not dr['activa']:
        return p
    for k in ('Jp', 'Dp', 'Ksp', 'Kp', 'Kn'):
        p[k] = pnom[k] * (1 + (2 * rng.random() - 1) * dr['rel'])
    p['Kn'] *= 1 + (2 * rng.random() - 1) * dr['asim']
    def intervalo(nom, ancho, maximo):
        lo = max(nom - ancho / 2, 0.0)
        return min(lo + rng.random() * ancho, maximo)
    p['dzp'] = intervalo(pnom['dzp'], dr['dz'], math.inf)
    p['dzn'] = intervalo(pnom['dzn'], dr['dz'], math.inf)
    p['cp'] = intervalo(pnom['cp'], dr['curv'], 1.0)
    p['cn'] = intervalo(pnom['cn'], dr['curv'], 1.0)
    p['tm'] = intervalo(pnom['tm'], dr['tm'], math.inf)
    p['tc'] = intervalo(pnom['tc'], dr['tc'], math.inf)
    p['retardo'] = float(rng.random() < dr['pretardo'])
    return p


def perfil_episodio(c, r, N):
    ref = np.zeros(N + 1)
    k = 0
    v = (2 * r.random() - 1) * c['refmax']
    while k <= N:
        L = math.floor((c['retencion'][0] + r.random() * (c['retencion'][1] - c['retencion'][0])) / c['Ts'])
        ref[k:min(k + L, N + 1)] = v
        k += L
        v = (2 * r.random() - 1) * c['refmax']
    td = np.zeros(N + 1)
    if r.random() < c['pdist']:
        k0 = int(r.integers(0, N))
        L = math.floor((1 + 7 * r.random()) / c['Ts'])
        td[k0:min(k0 + L, N + 1)] = (2 * r.random() - 1) * c['tdmax']
    th0 = (2 * r.random() - 1) * c['th0max']
    return ref, td, th0


class Entorno:
    def __init__(self, cfg, pnom, rng):
        self.c = cfg; self.pn = pnom; self.rng = rng
        self.N = int(round(cfg['T'] / cfg['Ts']))

    def reset(self):
        c, r = self.c, self.rng
        p = muestrear_planta(self.pn, c['dr'], r)
        ref, td, th0 = perfil_episodio(c, r, self.N)
        u0 = (2 * r.random() - 1) * c['u0frac'] * p['Vmax'] if incremental(c['modo']) else 0.0
        self.p, self.ref, self.td = p, ref, td
        self.x = [th0, 0.0, par_rotor(u0, p)]
        self.thm = round(th0 / p['q']) * p['q']
        self.west = 0.0; self.u = u0; self.uant = u0; self.z = 0.0; self.k = 0
        return observacion(c, ref[0] - self.thm, 0.0, ref[0], u0, 0.0)

    def step(self, a):
        c, p = self.c, self.p
        un = min(max(self.u + a, -p['Vmax']), p['Vmax']) if incremental(c['modo']) else a
        du = un - self.u
        self.u = un
        ua = self.uant if p['retardo'] > 0 else un
        self.uant = un
        self.x = paso(self.x, ua, self.td[self.k], p, c['Ts'])
        self.k += 1
        thn = round(self.x[0] / p['q']) * p['q']
        self.west = (thn - self.thm) / c['Ts']
        self.thm = thn
        e = self.ref[self.k] - self.thm
        if con_integral(c['modo']):
            self.z = min(max(self.z + e * c['Ts'], -3 * c['zn']), 3 * c['zn'])
        r = recompensa(e, self.west, du, self.u, c, c['Vmax'])
        fin = abs(self.x[0]) > c['thlim']
        if fin:
            r -= c['pterm']
        return observacion(c, e, self.west, self.ref[self.k], self.u, self.z), r, fin


def politica(pol, o):
    h = np.maximum(pol['W1'] @ o + pol['b1'], 0)
    h = np.maximum(pol['W2'] @ h + pol['b2'], 0)
    return int(np.argmax(pol['W3'] @ h + pol['b3']))


def paso_control(ctrl, thm, west, refk, u, z, Ts):
    if ctrl['tipo'] == 'dqn':
        pol = ctrl['pol']
        a = politica(pol, observacion(pol, refk - thm, west, refk, u, z))
        u = u + pol['A'][a] if incremental(pol['modo']) else pol['A'][a]
        u = min(max(u, -ctrl['Vsat']), ctrl['Vsat'])
    else:
        K = ctrl['K']
        v = -(K[0] * (thm - refk) + K[1] * west + K[2] * z)
        dz = (refk - thm) * Ts; dU = -K[2] * dz
        if not ((v > ctrl['Vsat'] and dU > 0) or (v < -ctrl['Vsat'] and dU < 0)):
            z += dz
        u = min(max(v, -ctrl['Vsat']), ctrl['Vsat'])
    return u, z


def simular_lazo(ctrl, p, esc, Ts, thlim=60 * D2R):
    ref, td, dv = esc['ref'], esc['td'], esc['dv']
    N = len(ref) - 1
    x0 = float(esc['x0']); u = float(esc['u0'])
    x = [x0, 0.0, par_rotor(u, p)]
    thm = round(x0 / p['q']) * p['q']; west = 0.0; uant = u; z = 0.0
    TH = np.zeros(N + 1); U = np.zeros(N + 1); TH[0] = x0; U[0] = u
    n = N + 1
    for k in range(N):
        u, z = paso_control(ctrl, thm, west, ref[k], u, z, Ts)
        ua = uant if p['retardo'] > 0 else u
        uant = u
        x = paso(x, ua + dv[k], td[k], p, Ts)
        thn = round(x[0] / p['q']) * p['q']
        west = (thn - thm) / Ts; thm = thn
        if ctrl['tipo'] == 'dqn' and con_integral(ctrl['pol']['modo']):
            z = min(max(z + (ref[k + 1] - thm) * Ts, -3 * ctrl['pol']['zn']), 3 * ctrl['pol']['zn'])
        TH[k + 1] = x[0]; U[k + 1] = u
        if abs(x[0]) > thlim:
            n = k + 2
            break
    return TH[:n], U[:n]


def metricas(th, u, ref, Ts):
    n = len(th); e = ref[:n] - th; d = 180 / math.pi
    M = round(2 / Ts)
    chg = np.where(np.abs(np.diff(ref)) > 1e-9)[0]
    fines = list(chg) + [len(ref) - 1]
    ss = []
    for f in fines:
        i1 = min(f, n - 1)
        ss.append(np.mean(np.abs(e[max(i1 - M, 0):i1])) * d)
    return dict(IAE=float(np.sum(np.abs(e)) * Ts * d), ess=float(np.mean(ss)), essmax=float(np.max(ss)), completo=bool(n == len(ref)))


class Red:
    def __init__(self, tam, rng, duelo=False):
        self.P = []; self.duelo = duelo
        tam = list(tam[:-1]) + [tam[-1] + int(duelo)]
        for fi, fo in zip(tam[:-1], tam[1:]):
            lim = math.sqrt(6.0 / (fi + fo))
            self.P += [rng.uniform(-lim, lim, (fi, fo)), np.zeros(fo)]
        self.m = [np.zeros_like(x) for x in self.P]; self.v = [np.zeros_like(x) for x in self.P]; self.t = 0

    def fwd(self, x, guardar=False):
        h = x; act = [x]; L = len(self.P) // 2
        for i in range(L):
            z = h @ self.P[2 * i] + self.P[2 * i + 1]
            h = np.maximum(z, 0) if i < L - 1 else z
            act.append(h)
        if self.duelo:
            h = h[..., -1:] + h[..., :-1] - h[..., :-1].mean(-1, keepdims=True)
        return (h, act) if guardar else h

    def copiar(self, o, tau=1.0):
        for i in range(len(self.P)):
            self.P[i] = (1 - tau) * self.P[i] + tau * o.P[i]

    def entrenar(self, x, a, y, lr, gth, l2):
        q, act = self.fwd(x, True)
        B = x.shape[0]; idx = np.arange(B)
        g = np.zeros_like(q); g[idx, a] = (q[idx, a] - y) / B
        if self.duelo:
            g = np.concatenate([g - g.mean(1, keepdims=True), g.sum(1, keepdims=True)], 1)
        L = len(self.P) // 2; gr = [None] * len(self.P)
        for i in reversed(range(L)):
            gr[2 * i] = act[i].T @ g + l2 * self.P[2 * i]
            gr[2 * i + 1] = g.sum(0) + l2 * self.P[2 * i + 1]
            if i > 0:
                g = (g @ self.P[2 * i].T) * (act[i] > 0)
        self.t += 1
        for j in range(len(self.P)):
            gj = gr[j]; nrm = np.linalg.norm(gj)
            if nrm > gth:
                gj = gj * (gth / nrm)
            self.m[j] = 0.9 * self.m[j] + 0.1 * gj
            self.v[j] = 0.999 * self.v[j] + 0.001 * gj * gj
            self.P[j] -= lr * (self.m[j] / (1 - 0.9 ** self.t)) / (np.sqrt(self.v[j] / (1 - 0.999 ** self.t)) + 1e-8)

    def pol(self, cfg, episodio=0):
        P = self.P; na = P[5].size - int(self.duelo)
        return dict(W1=P[0].T.copy(), b1=P[1].copy(), W2=P[2].T.copy(), b2=P[3].copy(), W3=P[4].T[:na].copy(), b3=P[5][:na].copy(),
                    modo=cfg['modo'], A=np.asarray(cfg['A'], float), thn=float(cfg['thn']), wn=float(cfg['wn']), zn=float(cfg['zn']),
                    Vmax=float(cfg['Vmax']), Vsat=float(cfg.get('Vsat', cfg['Vmax'])), Ts=float(cfg['Ts']), episodio=float(episodio))


def flotante(o):
    if isinstance(o, dict):
        return {k: flotante(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return np.asarray([flotante(v) for v in o], float) if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in o) else [flotante(v) for v in o]
    if isinstance(o, (bool, np.bool_)):
        return float(o)
    if isinstance(o, (int, np.integer)):
        return float(o)
    if isinstance(o, np.ndarray) and o.dtype.kind in 'iub':
        return o.astype(float)
    return o


def plantas_validacion(pnom, cfg, n=4, semilla=2024, muestrear=None):
    if not cfg['dr']['activa']:
        return [pnom]
    rv = np.random.default_rng(semilla)
    muestrear = muestrear or muestrear_planta
    return [pnom] + [muestrear(pnom, cfg['dr'], rv) for _ in range(n)]


def evaluar_pol(pol, pnom, esc, Ts, simular=None, Vsat=None):
    th, u = (simular or simular_lazo)(dict(tipo='dqn', pol=pol, Vsat=Vsat or pnom['Vmax']), pnom, esc, Ts)
    m = metricas(th, u, esc['ref'], Ts)
    return m, m['IAE'] + 20 * m['essmax'] + 1e6 * (not m['completo'])


def entrenar(d, semilla, episodios=None, guardar=True, eco=True):
    cfg, pnom = d['cfg'], d['pnom']
    episodios = int(episodios or cfg['episodios'])
    rng = np.random.default_rng(semilla)
    Ent = d.get('Entorno', Entorno); sim = d.get('simular'); mues = d.get('muestrear'); Vs = cfg.get('Vsat')
    env = Ent(cfg, pnom, rng)
    nobs = len(env.reset()); A = cfg['A']; na = len(A)
    tam = [nobs] + [int(c) for c in np.atleast_1d(cfg['capas'])] + [na]
    duelo = bool(cfg.get('duelo', False))
    red = Red(tam, rng, duelo); obj = Red(tam, rng, duelo); obj.copiar(red)
    beta = float(cfg.get('polyak', 0)); prom = None
    if beta > 0:
        prom = Red(tam, np.random.default_rng(0), duelo); prom.copiar(red)
    Nb = int(cfg['buffer']); B = int(cfg['B'])
    S = np.zeros((Nb, nobs)); S2 = np.zeros((Nb, nobs)); Aa = np.zeros(Nb, int); Rr = np.zeros(Nb); Dd = np.zeros(Nb)
    nb = ptr = pasos = 0
    eps = cfg['eps0']
    val = d['escenarios']['validacion']
    plantas_val = plantas_validacion(pnom, cfg, int(cfg.get('nval', 4)), 2024, mues)
    curva = dict(episodio=[], recompensa=[], promedio=[], pasos=[], evaluacion=[])
    tabla = []; mejor = (math.inf, None, 0)
    t0 = time.time()
    nupd = int(cfg.get('nupd', 1)); lrfin = float(cfg.get('lrfin', cfg['lr'])); aviso = d.get('aviso')
    for ep in range(1, episodios + 1):
        s = env.reset(); R = 0.0; k = 0
        lr = cfg['lr'] + (lrfin - cfg['lr']) * (ep - 1) / max(episodios - 1, 1)
        for k in range(1, env.N + 1):
            a = int(rng.integers(na)) if rng.random() < eps else int(np.argmax(red.fwd(s[None])[0]))
            s2, r, fin = env.step(A[a])
            S[ptr] = s; Aa[ptr] = a; Rr[ptr] = r; S2[ptr] = s2; Dd[ptr] = float(fin)
            ptr = (ptr + 1) % Nb; nb = min(nb + 1, Nb); pasos += 1
            R += r; s = s2
            if eps > cfg['epsmin']:
                eps *= 1 - cfg['epsdecay']
            if nb >= cfg['warm']:
                for _ in range(nupd):
                    idx = rng.integers(0, nb, B)
                    q2 = obj.fwd(S2[idx])
                    a2 = np.argmax(red.fwd(S2[idx]), 1)
                    y = Rr[idx] + cfg['gamma'] * (1 - Dd[idx]) * q2[np.arange(B), a2]
                    red.entrenar(S[idx], Aa[idx], y, lr, cfg['gth'], cfg['l2'])
                    obj.copiar(red, cfg['tau'])
                    if prom is not None:
                        prom.copiar(red, beta)
            if fin:
                break
        curva['episodio'].append(ep); curva['recompensa'].append(R); curva['pasos'].append(k)
        curva['promedio'].append(float(np.mean(curva['recompensa'][-25:])))
        ev = math.nan
        punto = None
        if ep % int(cfg['evalcada']) == 0 or ep == episodios:
            J = math.inf
            for cand in ([red] if prom is None or nb < cfg['warm'] else [red, prom]):
                polc = cand.pol(cfg, ep)
                mc, Jc = evaluar_pol(polc, pnom, val, cfg['Ts'], sim, Vs)
                if len(plantas_val) > 1:
                    Jc = float(np.mean([Jc] + [evaluar_pol(polc, pv, val, cfg['Ts'], sim, Vs)[1] for pv in plantas_val[1:]]))
                if Jc < J:
                    J, m, pol = Jc, mc, polc
            tabla.append([ep, m['IAE'], m['essmax'], J])
            if J < mejor[0]:
                mejor = (J, pol, ep)
            punto = (J, pol)
            envg = Ent(cfg, pnom, np.random.default_rng(1000)); sg = envg.reset(); ev = 0.0
            for _ in range(envg.N):
                sg, rg, fg = envg.step(A[int(np.argmax(red.fwd(sg[None])[0]))]); ev += rg
                if fg:
                    break
            if eco:
                print(f'[{cfg["nombre"]} s{semilla}] ep {ep}/{episodios}  R25 {curva["promedio"][-1]:8.1f}  eps {eps:.3f}  J_val {J:8.1f}  {time.time() - t0:5.0f} s', flush=True)
        curva['evaluacion'].append(ev)
        if aviso is not None:
            aviso(dict(ep=ep, episodios=episodios, R=R, promedio=curva['promedio'][-1], eps=eps, pasos=pasos, punto=punto, mejor=mejor[0], mejor_ep=mejor[2], t=time.time() - t0))
    tiempo = time.time() - t0
    pol = mejor[1]
    salida = dict(pol=pol, curva={k: np.asarray(v, float) for k, v in curva.items()}, tabla=np.asarray(tabla, float),
                  tiempo=tiempo, Jval=float(mejor[0]), pnom=pnom, cfg=cfg, origen='python', semilla=float(semilla),
                  criterio='robusto' if cfg['dr']['activa'] else 'nominal')
    if guardar:
        archivo = os.path.join(d['resultados'], f'agente_{cfg["nombre"]}_s{semilla}.mat')
        savemat(archivo, flotante(salida), oned_as='column', do_compression=True)
        if eco:
            print(f'[{cfg["nombre"]} s{semilla}] listo en {tiempo / 60:.1f} min; mejor punto de control: episodio {mejor[2]}, J_val {mejor[0]:.1f} -> {archivo}', flush=True)
    return semilla, float(mejor[0]), tiempo, pasos


def _trabajo(args):
    return entrenar(*args)


def modo_entrenar(archivo):
    d = cargar_json(archivo)
    if d['pnom'].get('tipo') == 'gemelo':
        import aero2_gemelo
        aero2_gemelo.preparar(d)
    sem = d['semillas']
    if len(sem) == 1:
        res = [entrenar(d, sem[0])]
    else:
        with Pool(min(len(sem), os.cpu_count() or 1)) as pool:
            res = pool.map(_trabajo, [(d, s) for s in sem])
    for s, J, t, n in res:
        print(f'RESULTADO semilla={s} Jval={J:.3f} tiempo={t:.1f}', flush=True)


def modo_verificar(archivo, archivo_pol):
    d = cargar_json(archivo)
    pnom = d['pnom']; Ts = d['cfg']['Ts']; esc = d['escenarios']['seguimiento']
    th, u = simular_lazo(dict(tipo='rei', K=np.asarray(d['K_rei'], float).ravel(), Vsat=pnom['Vmax']), pnom, esc, Ts)
    m1 = metricas(th, u, esc['ref'], Ts)
    s = loadmat(archivo_pol, squeeze_me=True, struct_as_record=False)['pol']
    pol = {k: (np.atleast_1d(np.asarray(getattr(s, k), float)) if k != 'modo' else str(getattr(s, k))) for k in ('W1', 'b1', 'W2', 'b2', 'W3', 'b3', 'A', 'modo')}
    for k in ('W1', 'W2', 'W3'):
        pol[k] = np.atleast_2d(pol[k])
    pol.update(thn=float(s.thn), wn=float(s.wn), zn=float(s.zn), Vmax=float(s.Vmax))
    th, u = simular_lazo(dict(tipo='dqn', pol=pol, Vsat=pnom['Vmax']), pnom, esc, Ts)
    m2 = metricas(th, u, esc['ref'], Ts)
    d['cfg']['warm'] = 64
    t0 = time.time()
    _, _, _, n = entrenar(d, 0, episodios=6, guardar=False, eco=False)
    t600 = 1.5 * (time.time() - t0) / n * d['cfg']['episodios'] * round(d['cfg']['T'] / d['cfg']['Ts']) / 60
    print(f'VERIFICAR IAE_REI={m1["IAE"]:.3f} IAE_DQN={m2["IAE"]:.3f} T600={t600:.1f} NUMPY={np.__version__}', flush=True)


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'entrenar':
        modo_entrenar(sys.argv[2])
    elif len(sys.argv) >= 4 and sys.argv[1] == 'verificar':
        modo_verificar(sys.argv[2], sys.argv[3])
    else:
        print('Uso: python aero2_dqn.py entrenar config.json | verificar config.json pol.mat')
        sys.exit(1)
