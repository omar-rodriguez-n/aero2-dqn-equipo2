import os, sys, json, math
import numpy as np
from scipy.linalg import expm
import aero2_dqn as base

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(RAIZ, 'config', 'gemelo_aero2.json')
D2R = math.pi / 180
NSUB = 5


def cargar_config(archivo=None):
    with open(archivo or CONFIG, encoding='utf-8') as f:
        c = json.load(f)
    p = {k: float(v) for k, v in c['nominal'].items()}
    p['tipo'] = 'gemelo'
    p['fuente'] = 'gemelo'
    p['dr'] = c['dr']
    return p, c


def constantes(p):
    cs = p['Dt'] * p['kf'] * p['rho'] * (1 + p['rinv']) / 2
    ca = p['Dt'] * p['kf'] * p['rho'] * (1 - p['rinv']) / 2
    return (p['kt'] / (p['Rm'] * p['Jeq']), (p['kt'] * p['km'] / p['Rm'] + p['kv']) / p['Jeq'], p['kq'] * p['rho'] / p['Jeq'], p['Vd'],
            cs * p['g0'], ca * p['g0'], cs * p['g1'], ca * p['g1'], 1 / p['Jp'], p['Dp'], p['ka'], p['Ksp'], p['tc'], p['th0'])


def derivada(th, w, a, b, v0, v1, td, C, sin=math.sin, tanh=math.tanh):
    a1, a2, a3, Vd, s0, c0, s1, c1, iJ, Dp, ka, Ksp, tc, th0 = C
    e0 = v0 - 0.5 * (abs(v0 + Vd) - abs(v0 - Vd))
    e1 = v1 - 0.5 * (abs(v1 + Vd) - abs(v1 - Vd))
    aa = abs(a); ab = abs(b)
    tau = s0 * a * aa + c0 * a * a - s1 * b * ab - c1 * b * b
    dw = (tau + td - (Dp + ka * (aa + ab)) * w - Ksp * sin(th - th0) - tc * tanh(50 * w)) * iJ
    return w, dw, a1 * e0 - a2 * a - a3 * a * aa, a1 * e1 - a2 * b - a3 * b * ab


def rk4(x, v, td, C, h, sin=math.sin, tanh=math.tanh, v1=None):
    th, w, a, b = x
    if v1 is None:
        v1 = -v
    k1 = derivada(th, w, a, b, v, v1, td, C, sin, tanh)
    k2 = derivada(th + 0.5 * h * k1[0], w + 0.5 * h * k1[1], a + 0.5 * h * k1[2], b + 0.5 * h * k1[3], v, v1, td, C, sin, tanh)
    k3 = derivada(th + 0.5 * h * k2[0], w + 0.5 * h * k2[1], a + 0.5 * h * k2[2], b + 0.5 * h * k2[3], v, v1, td, C, sin, tanh)
    k4 = derivada(th + h * k3[0], w + h * k3[1], a + h * k3[2], b + h * k3[3], v, v1, td, C, sin, tanh)
    h6 = h / 6
    return (th + h6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]), w + h6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
            a + h6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]), b + h6 * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3]))


def pasos_retardo(p, Ts, n=NSUB):
    return int(min(max(round(p['retardo'] / (Ts / n)), 0), 2 * n))


def avanzar(x, v, v1, v2, td, C, h, n, nd):
    for j in range(n):
        x = rk4(x, v if j >= nd else (v1 if j + n >= nd else v2), td, C, h)
    return x


def rotor_ss(v, p):
    e = v - min(max(v, -p['Vd']), p['Vd'])
    a1 = p['kt'] / p['Rm']; a2 = p['kt'] * p['km'] / p['Rm'] + p['kv']; a3 = p['kq'] * p['rho']
    if a3 < 1e-15:
        return a1 * e / a2
    return math.copysign((-a2 + math.sqrt(a2 * a2 + 4 * a3 * a1 * abs(e))) / (2 * a3), e)


def par_rotores(a, b, p):
    C = constantes(p)
    return C[4] * a * abs(a) + C[5] * a * a - C[6] * b * abs(b) - C[7] * b * b


def par_estatico(u, p):
    u = min(max(u, -p['Vmax']), p['Vmax'])
    return par_rotores(rotor_ss(u, p), rotor_ss(-u, p), p)


def voltaje_para(th, p):
    obj = p['Ksp'] * math.sin(th - p['th0'])
    lo, hi = -p['Vmax'], p['Vmax']
    for _ in range(60):
        m = 0.5 * (lo + hi)
        if par_estatico(m, p) < obj:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


def corriente(v, a, b, p):
    e0 = v - min(max(v, -p['Vd']), p['Vd'])
    e1 = -v - min(max(-v, -p['Vd']), p['Vd'])
    return (e0 - p.get('ki', p['km']) * a) / p.get('Ri', p['Rm']), (e1 - p.get('ki', p['km']) * b) / p.get('Ri', p['Rm'])


def modelo_lineal(p, th_op=20 * D2R):
    u = voltaje_para(th_op + p['th0'], p)
    K = par_estatico(u, p) / u
    return dict(Jp=p['Jp'], Ksp=p['Ksp'], Dp=p['Dp'] + p['ka'] * (abs(rotor_ss(u, p)) + abs(rotor_ss(-u, p))), Kp=K, Kn=K, u_op=u)


def disenar_rei(pl, Ts, polos=(-2, -2 + 1.2j, -2 - 1.2j)):
    a0 = pl['Ksp'] / pl['Jp']; a1 = pl['Dp'] / pl['Jp']; b = 0.5 * (pl['Kp'] + pl['Kn']) / pl['Jp']
    A = np.array([[0, 1, 0], [-a0, -a1, 0], [-1, 0, 0]], float)
    M = expm(np.block([[A, np.array([[0], [b], [0]])], [np.zeros((1, 4))]]) * Ts)
    Ad, Bd = M[:3, :3], M[:3, 3:4]
    co = np.real(np.poly(np.exp(np.asarray(polos) * Ts)))
    phi = Ad @ Ad @ Ad + co[1] * Ad @ Ad + co[2] * Ad + co[3] * np.eye(3)
    return (np.array([[0, 0, 1]]) @ np.linalg.solve(np.hstack([Bd, Ad @ Bd, Ad @ Ad @ Bd]), phi)).ravel()


def muestrear(pnom, dr, rng):
    p = dict(pnom)
    if not dr['activa']:
        return p
    s = float(dr.get('escala', 1.0))
    for k in sorted(pnom['dr']):
        e = pnom['dr'][k]
        lo, hi = float(e['lo']), float(e['hi'])
        if e['tipo'] == 'log':
            c = 0.5 * (math.log(lo) + math.log(hi)); d = 0.5 * (math.log(hi) - math.log(lo)) * s
            p[k] = math.exp(c + (2 * rng.random() - 1) * d)
            continue
        c = 0.5 * (lo + hi); d = 0.5 * (hi - lo) * s
        v = c + (2 * rng.random() - 1) * d
        if e['tipo'] == 'rel':
            p[k] = pnom[k] * max(v, 0.05)
        else:
            p[k] = v if lo < 0 else max(v, 0.0)
    p['rinv'] = min(p['rinv'], 1.0)
    return p


def ruido_empuje(n, x, C, k, rng):
    n0 = k[0] * n[0] + k[1] * rng.standard_normal()
    n1 = k[0] * n[1] + k[1] * rng.standard_normal()
    a, b = x[2], x[3]
    return (n0, n1), n0 * (C[4] * a * abs(a) + C[5] * a * a) - n1 * (C[6] * b * abs(b) + C[7] * b * b)


def coef_ruido(p, Ts):
    a = math.exp(-Ts / max(p.get('tauF', 0.5), 1e-3))
    return (a, p.get('sigF', 0.0) * math.sqrt(1 - a * a))


def medir(th, p, rng):
    m = round(th / p['q']) * p['q']
    if p['pruido'] > 0 and rng.random() < p['pruido']:
        m += p['q'] if rng.random() < 0.5 else -p['q']
    return m


class Entorno:
    def __init__(self, cfg, pnom, rng):
        self.c = cfg; self.pn = pnom; self.rng = rng
        self.N = int(round(cfg['T'] / cfg['Ts']))
        self.Vsat = float(cfg.get('Vsat', cfg['Vmax']))
        self.h = cfg['Ts'] / NSUB

    def reset(self):
        c, r = self.c, self.rng
        p = muestrear(self.pn, c['dr'], r)
        ref, td, th0 = base.perfil_episodio(c, r, self.N)
        u0 = (2 * r.random() - 1) * c['u0frac'] * self.Vsat if base.incremental(c['modo']) else 0.0
        self.p, self.ref, self.td = p, ref, td
        self.C = constantes(p); self.nd = pasos_retardo(p, c['Ts']); self.kn = coef_ruido(p, c['Ts']); self.n = (0.0, 0.0)
        self.x = (th0, 0.0, rotor_ss(u0, p), rotor_ss(-u0, p))
        self.thm = round(th0 / p['q']) * p['q']
        self.west = 0.0; self.u = u0; self.v1 = u0; self.v2 = u0; self.z = 0.0; self.k = 0
        return base.observacion(c, ref[0] - self.thm, 0.0, ref[0], u0, 0.0)

    def step(self, a):
        c, p = self.c, self.p
        un = min(max(self.u + a, -self.Vsat), self.Vsat) if base.incremental(c['modo']) else min(max(a, -self.Vsat), self.Vsat)
        du = un - self.u
        self.u = un
        self.n, tn = ruido_empuje(self.n, self.x, self.C, self.kn, self.rng)
        self.x = avanzar(self.x, un, self.v1, self.v2, self.td[self.k] + tn, self.C, self.h, NSUB, self.nd)
        self.v2 = self.v1; self.v1 = un
        self.k += 1
        thn = medir(self.x[0], p, self.rng)
        self.west = (thn - self.thm) / c['Ts']
        self.thm = thn
        e = self.ref[self.k] - self.thm
        if base.con_integral(c['modo']):
            self.z = min(max(self.z + e * c['Ts'], -3 * c['zn']), 3 * c['zn'])
        r = base.recompensa(e, self.west, du, self.u, c, c['Vmax'])
        fin = abs(self.x[0]) > c['thlim']
        if fin:
            r -= c['pterm']
        return base.observacion(c, e, self.west, self.ref[self.k], self.u, self.z), r, fin


def simular_lazo(ctrl, p, esc, Ts, thlim=60 * D2R, semilla=0, completo=False):
    ref, td, dv = esc['ref'], esc['td'], esc['dv']
    N = len(ref) - 1
    rng = np.random.default_rng(semilla)
    C = constantes(p); nd = pasos_retardo(p, Ts); h = Ts / NSUB; kn = coef_ruido(p, Ts); n = (0.0, 0.0)
    x0 = float(esc['x0']); u = float(esc['u0'])
    x = (x0, 0.0, rotor_ss(u, p), rotor_ss(-u, p))
    thm = round(x0 / p['q']) * p['q']; west = 0.0; z = 0.0; v1 = v2 = u
    TH = np.zeros(N + 1); U = np.zeros(N + 1); X = np.zeros((N + 1, 4)); TH[0] = x0; U[0] = u; X[0] = x
    nfin = N + 1
    for k in range(N):
        u, z = base.paso_control(ctrl, thm, west, ref[k], u, z, Ts)
        v = min(max(u + dv[k], -ctrl['Vsat']), ctrl['Vsat'])
        tn = 0.0
        if kn[1] > 0:
            n, tn = ruido_empuje(n, x, C, kn, rng)
        x = avanzar(x, v, v1, v2, td[k] + tn, C, h, NSUB, nd)
        v2 = v1; v1 = v
        thn = medir(x[0], p, rng)
        west = (thn - thm) / Ts; thm = thn
        if ctrl['tipo'] == 'dqn' and base.con_integral(ctrl['pol']['modo']):
            z = min(max(z + (ref[k + 1] - thm) * Ts, -3 * ctrl['pol']['zn']), 3 * ctrl['pol']['zn'])
        TH[k + 1] = x[0]; U[k + 1] = u; X[k + 1] = x
        if abs(x[0]) > thlim:
            nfin = k + 2
            break
    if completo:
        return TH[:nfin], U[:nfin], X[:nfin]
    return TH[:nfin], U[:nfin]


def simular_abierto(u, p, Ts, x0=None, td=None):
    C = constantes(p); nd = pasos_retardo(p, Ts); h = Ts / NSUB
    N = len(u)
    x = tuple(x0) if x0 is not None else (0.0, 0.0, 0.0, 0.0)
    X = np.zeros((N + 1, 4)); X[0] = x
    v1 = v2 = float(u[0])
    for k in range(N):
        v = min(max(float(u[k]), -p['Vmax']), p['Vmax'])
        x = avanzar(x, v, v1, v2, 0.0 if td is None else float(td[k]), C, h, NSUB, nd)
        v2 = v1; v1 = v
        X[k + 1] = x
    return X


def simular_lote(U, X0, p, h, U1=None):
    C = constantes(p)
    U = np.clip(np.atleast_2d(np.asarray(U, float)), -p['Vmax'], p['Vmax'])
    x = tuple(np.asarray(X0, float).T)
    TH = np.zeros((U.shape[0], U.shape[1] + 1)); TH[:, 0] = x[0]
    for k in range(U.shape[1]):
        x = rk4(x, U[:, k], 0.0, C, h, np.sin, np.tanh, None if U1 is None else U1[:, k])
        TH[:, k + 1] = x[0]
    return TH


def controlador_rei(p, Ts, Vsat):
    return dict(tipo='rei', K=disenar_rei(modelo_lineal(p), Ts), Vsat=Vsat)


def cargar_pol(archivo):
    from scipy.io import loadmat
    s = loadmat(archivo, squeeze_me=True, struct_as_record=False)['pol']
    pol = {k: np.atleast_1d(np.asarray(getattr(s, k), float)) for k in ('W1', 'b1', 'W2', 'b2', 'W3', 'b3', 'A')}
    for k in ('W1', 'W2', 'W3'):
        pol[k] = np.atleast_2d(pol[k])
    pol.update(modo=str(s.modo), thn=float(s.thn), wn=float(s.wn), zn=float(s.zn), Vmax=float(s.Vmax), Ts=float(s.Ts),
               Vsat=float(getattr(s, 'Vsat', s.Vmax)), episodio=float(getattr(s, 'episodio', 0)))
    return pol


def preparar(d, archivo=None):
    if os.path.exists(archivo or CONFIG):
        d['pnom'] = cargar_config(archivo)[0]
    d['pnom']['tipo'] = 'gemelo'
    d['cfg'].setdefault('Vsat', d['cfg']['Vmax'])
    d['Entorno'] = Entorno; d['simular'] = simular_lazo; d['muestrear'] = muestrear
    return d


def cargar_entrenamiento(nombre, semillas=None):
    d = base.cargar_json(os.path.join(RAIZ, 'config', f'entrenamiento_{nombre}.json'))
    d['resultados'] = os.path.join(RAIZ, 'resultados')
    if semillas:
        d['semillas'] = [int(s) for s in semillas]
    return preparar(d)


def crear_gym(nombre='gemelo_15V', semilla=0):
    import gymnasium as gym

    class Aero2Gemelo(gym.Env):
        metadata = {'render_modes': []}

        def __init__(self):
            self.d = cargar_entrenamiento(nombre)
            self.A = self.d['cfg']['A']
            self.observation_space = gym.spaces.Box(-np.inf, np.inf, (len(Entorno(self.d['cfg'], self.d['pnom'], np.random.default_rng(0)).reset()),), np.float64)
            self.action_space = gym.spaces.Discrete(len(self.A))
            self.env = Entorno(self.d['cfg'], self.d['pnom'], np.random.default_rng(semilla))

        def reset(self, seed=None, options=None):
            super().reset(seed=seed)
            if seed is not None:
                self.env.rng = np.random.default_rng(seed)
            return self.env.reset(), {}

        def step(self, a):
            o, r, fin = self.env.step(self.A[int(a)])
            return o, r, bool(fin), self.env.k >= self.env.N, {'theta': self.env.x[0], 'u': self.env.u}

    return Aero2Gemelo()


def modo_info():
    p, c = cargar_config()
    print(f'Gemelo {c["version"]}: {c["estado"]}')
    print(f'wn = {math.sqrt(p["Ksp"] / p["Jp"]):.3f} rad/s (periodo {2 * math.pi / math.sqrt(p["Ksp"] / p["Jp"]):.2f} s), zeta = {p["Dp"] / (2 * math.sqrt(p["Ksp"] * p["Jp"])):.3f}')
    print(' u [V]   w0 [rad/s]  w1 [rad/s]  par [mN m]  theta_ss [deg]  i0 [A]')
    for u in (1, 2, 3, 5, 7, 9, 12, 15, 18, 24):
        a, b = rotor_ss(u, p), rotor_ss(-u, p)
        t = par_estatico(u, p); s = t / p['Ksp']
        print(f'{u:5.0f} {a:10.1f} {b:11.1f} {1e3 * t:10.2f} {(math.degrees(math.asin(s)) if abs(s) <= 1 else float("nan")):12.1f} {corriente(u, a, b, p)[0]:9.2f}')
    for th in (10, 20, 30):
        print(f'Sostener {th} grados pide {voltaje_para(th * D2R, p):.2f} V')
    pl = modelo_lineal(p)
    print('Modelo lineal equivalente para el RE+I:', {k: round(v, 6) for k, v in pl.items()}, 'K =', np.round(disenar_rei(pl, 0.05), 2))


def modo_entrenar(nombre, semillas):
    from multiprocessing import Pool
    d = cargar_entrenamiento(nombre, semillas)
    sem = d['semillas']
    if len(sem) == 1:
        res = [base.entrenar(d, sem[0])]
    else:
        with Pool(min(len(sem), os.cpu_count() or 1)) as pool:
            res = pool.map(base._trabajo, [(d, s) for s in sem])
    for s, J, t, n in res:
        print(f'RESULTADO semilla={s} Jval={J:.3f} tiempo={t:.1f}', flush=True)


def seleccionar(nombre, semillas=(1, 2, 3)):
    import shutil
    from scipy.io import loadmat
    res = os.path.join(RAIZ, 'resultados')
    cand = []
    for sm in semillas:
        f = os.path.join(res, f'agente_{nombre}_s{sm}.mat')
        if os.path.exists(f):
            cand.append((float(loadmat(f, squeeze_me=True)['Jval']), sm, f))
            print(f'  {nombre} s{sm}: J_val {cand[-1][0]:.1f}')
    J, sm, f = min(cand)
    shutil.copyfile(f, os.path.join(res, f'agente_{nombre}.mat'))
    print(f'Agente principal {nombre}: semilla {sm}, J_val {J:.1f}')


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'entrenar':
        modo_entrenar(sys.argv[2], sys.argv[3:])
        seleccionar(sys.argv[2])
    elif len(sys.argv) >= 3 and sys.argv[1] == 'seleccionar':
        seleccionar(sys.argv[2])
    elif len(sys.argv) >= 2 and sys.argv[1] == 'info':
        modo_info()
    else:
        print('Uso: python aero2_gemelo.py info | entrenar gemelo_15V [semillas...] | seleccionar gemelo_15V')
        sys.exit(1)
