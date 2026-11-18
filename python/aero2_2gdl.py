import os
for _v in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import sys, json, math, time
import numpy as np
from scipy.io import savemat, loadmat
from scipy.linalg import expm, solve_discrete_are
from multiprocessing import Pool
import aero2_dqn as base

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(RAIZ, 'config', 'gemelo2_aero2.json')
ENTRENAMIENTO = os.path.join(RAIZ, 'config', 'entrenamiento_2gdl.json')
RES = os.path.join(RAIZ, 'resultados', '2gdl')
D2R = math.pi / 180
NSUB = 5


def cargar_config(archivo=None):
    with open(archivo or CONFIG, encoding='utf-8') as f:
        c = json.load(f)
    p = {k: float(v) for k, v in c['nominal'].items()}
    p.setdefault('rinv1', p['rinv'])
    p['dr'] = c['dr']
    return p, c


def cargar_entrenamiento(archivo=None):
    with open(archivo or ENTRENAMIENTO, encoding='utf-8') as f:
        d = json.load(f)
    c = d['cfg']
    c['A0'] = np.asarray(c['niveles0'], float); c['A1'] = np.asarray(c['niveles1'], float)
    c['A'] = np.array([[a, b] for a in c['A0'] for b in c['A1']], float)
    return d


def constantes(p):
    base_f = p['Dt'] * p['kf'] * p['rho']
    cs = base_f * (1 + p['rinv']) / 2; ca = base_f * (1 - p['rinv']) / 2
    r1 = p.get('rinv1', p['rinv'])
    cs1 = base_f * (1 + r1) / 2; ca1 = base_f * (1 - r1) / 2
    return (p['kt'] / (p['Rm'] * p['Jeq']), (p['kt'] * p['km'] / p['Rm'] + p['kv']) / p['Jeq'], p['kq'] * p['rho'] / p['Jeq'], p['Vd'],
            cs * p['g0'], ca * p['g0'], cs1 * p['g1'], ca1 * p['g1'], 1 / p['Jp'], p['Dp'], p['ka'], p['Ksp'], p['tc'], p['th0'],
            p['Jy0'], p['Jc'], p['Dy'], p['tcy'], p['kay'], p['kp'], p['ky'], p['cg'], p['Jeq'],
            p.get('tope_inf', -10.0), p.get('tope_sup', 10.0), p.get('ktope', 0.0), p.get('ctope', 0.0))


def derivada(th, w, ps, r, a, b, v0, v1, tdp, tdy, C, sin=math.sin, cos=math.cos, tanh=math.tanh):
    a1, a2, a3, Vd, s0, c0, s1, c1, iJp, Dp, ka, Ksp, tc, th0, Jy0, Jc, Dy, tcy, kay, kp, ky, cg, Jeq, ti, ts, kto, cto = C
    e0 = v0 - 0.5 * (abs(v0 + Vd) - abs(v0 - Vd))
    e1 = v1 - 0.5 * (abs(v1 + Vd) - abs(v1 - Vd))
    aa = abs(a); ab = abs(b)
    m0 = a1 * e0 - a2 * a; m1 = a1 * e1 - a2 * b
    st = sin(th); ct = cos(th)
    T0 = s0 * a * aa + c0 * a * a
    T1 = s1 * b * ab + c1 * b * b
    g = cg * a
    pen = th - ts if th > ts else (th - ti if th < ti else 0.0)
    tope = 0.0
    if pen != 0.0:
        tope = -kto * pen - cto * w
        if tope * pen > 0:
            tope = 0.0
    dw = (T0 + kp * Jeq * m1 + tdp - (Dp + ka * (aa + ab)) * w - Ksp * sin(th - th0) - tc * tanh(50 * w) - Jc * st * ct * r * r - g * r * st + tope) * iJp
    dr = (T1 * ct + ky * Jeq * m0 * ct + tdy - (Dy + kay * (aa + ab)) * r - tcy * tanh(50 * r) + 2 * Jc * st * ct * w * r + g * w * st) / (Jy0 - Jc * st * st)
    return w, dw, r, dr, m0 - a3 * a * aa, m1 - a3 * b * ab


def rk4(x, v0, v1, tdp, tdy, C, h):
    th, w, ps, r, a, b = x
    k1 = derivada(th, w, ps, r, a, b, v0, v1, tdp, tdy, C)
    h2 = 0.5 * h
    k2 = derivada(th + h2 * k1[0], w + h2 * k1[1], ps + h2 * k1[2], r + h2 * k1[3], a + h2 * k1[4], b + h2 * k1[5], v0, v1, tdp, tdy, C)
    k3 = derivada(th + h2 * k2[0], w + h2 * k2[1], ps + h2 * k2[2], r + h2 * k2[3], a + h2 * k2[4], b + h2 * k2[5], v0, v1, tdp, tdy, C)
    k4 = derivada(th + h * k3[0], w + h * k3[1], ps + h * k3[2], r + h * k3[3], a + h * k3[4], b + h * k3[5], v0, v1, tdp, tdy, C)
    h6 = h / 6
    return tuple(x[i] + h6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) for i in range(6))


def pasos_retardo(p, Ts, n=NSUB):
    return int(min(max(round(p['retardo'] / (Ts / n)), 0), 2 * n))


def avanzar(x, v, va, vb, tdp, tdy, C, h, n, nd):
    for j in range(n):
        u = v if j >= nd else (va if j + n >= nd else vb)
        x = rk4(x, u[0], u[1], tdp, tdy, C, h)
    return x


def rotor_ss(v, p):
    e = v - min(max(v, -p['Vd']), p['Vd'])
    a1 = p['kt'] / p['Rm']; a2 = p['kt'] * p['km'] / p['Rm'] + p['kv']; a3 = p['kq'] * p['rho']
    return math.copysign((-a2 + math.sqrt(a2 * a2 + 4 * a3 * a1 * abs(e))) / (2 * a3), e)


def empuje(w, p, g, rinv=None):
    k = p['Dt'] * p['kf'] * p['rho'] * g
    return k * w * w if w >= 0 else -k * (p['rinv'] if rinv is None else rinv) * w * w


def reaccion(w, p):
    return p['kq'] * p['rho'] * w * abs(w)


def voltaje_de_rotor(w, p):
    a1 = p['kt'] / p['Rm']; a2 = p['kt'] * p['km'] / p['Rm'] + p['kv']; a3 = p['kq'] * p['rho']
    e = (a2 * w + a3 * w * abs(w)) / a1
    return e + math.copysign(p['Vd'], e) if abs(e) > 1e-12 else 0.0


def voltaje_para_par(tau, p, g, vlin=0.0, rinv=None):
    k = p['Dt'] * p['kf'] * p['rho'] * g
    r = p['rinv'] if rinv is None else rinv
    if vlin > 0:
        tl = empuje(rotor_ss(vlin, p), p, g, r) if tau >= 0 else -empuje(rotor_ss(-vlin, p), p, g, r)
        if abs(tau) < abs(tl):
            return vlin * tau / abs(tl)
    w = math.sqrt(tau / k) if tau >= 0 else -math.sqrt(-tau / (k * r))
    return voltaje_de_rotor(w, p)


def equilibrio(th, p):
    v0 = voltaje_para_par(p['Ksp'] * math.sin(th - p['th0']), p, p['g0'])
    w0 = rotor_ss(v0, p)
    v1 = 0.0
    for _ in range(6):
        w1 = rotor_ss(v1, p)
        v0 = voltaje_para_par(p['Ksp'] * math.sin(th - p['th0']) - p['kp'] * reaccion(w1, p), p, p['g0'])
        w0 = rotor_ss(v0, p)
        v1 = voltaje_para_par(-p['ky'] * reaccion(w0, p), p, p['g1'], rinv=p.get('rinv1'))
    return v0, v1


def muestrear(pnom, dr, rng):
    p = dict(pnom)
    if not dr.get('activa', True):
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


def lazo_reaccion(p):
    return p['kp'] * p['ky'] * p['kq'] ** 2 / (p['Dt'] ** 2 * p['kf'] ** 2 * p['g0'] * p['g1'])


def cola_sobre_friccion(p, V=12.0):
    w = rotor_ss(V, p)
    return p['Dt'] * p['kf'] * p['rho'] * p['g1'] * w * w / max(p['tcy'], 1e-9)


def muestrear_valida(pnom, dr, rng, Lmax=None, cola=None, cola_rev=None):
    for _ in range(200):
        p = muestrear(pnom, dr, rng)
        ok = (Lmax is None or lazo_reaccion(p) < Lmax) and p['Jc'] < 0.9 * p['Jy0']
        if ok and cola is not None:
            rc = cola_sobre_friccion(p)
            ok = cola[0] <= rc <= cola[1]
        if ok and cola_rev is not None:
            ok = rc * p['rinv1'] >= cola_rev
        if ok:
            return p
    return p


def coef_ruido(p, Ts):
    a = math.exp(-Ts / max(p.get('tauF', 0.5), 1e-3))
    return (a, p.get('sigF', 0.0) * math.sqrt(1 - a * a))


def ruido(n, x, C, k, rng):
    n0 = k[0] * n[0] + k[1] * rng.standard_normal()
    n1 = k[0] * n[1] + k[1] * rng.standard_normal()
    a, b = x[4], x[5]
    return (n0, n1), n0 * (C[4] * a * abs(a) + C[5] * a * a), n1 * (C[6] * b * abs(b) + C[7] * b * b) * math.cos(x[0])


def envolver(e):
    return (e + math.pi) % (2 * math.pi) - math.pi


def medir(v, q, pr, rng):
    m = round(v / q) * q
    if pr > 0 and rng.random() < pr:
        m += q if rng.random() < 0.5 else -q
    return m


def observacion(c, ep, wp, refp, ey, wy, u0, u1, zp, zy):
    return np.array([ep / c['thn'], wp / c['wn'], refp / c['thn'], ey / c['psn'], wy / c['rn'], u0 / c['Vmax'], u1 / c['Vmax'], zp / c['zn'], zy / c['zyn']])


def recompensa(ep, wp, ey, wy, d0, d1, c):
    R = c['rec']
    g = 0.5 * math.exp(-(ep / R['sigp']) ** 2) + 0.5 * math.exp(-(ey / R['sigy']) ** 2)
    if R.get('sigy2'):
        g += 0.25 * math.exp(-(ey / R['sigy2']) ** 2)
    return (g - R['we'] * 0.5 * abs(ep) / c['thn'] - R.get('wey', R['we']) * 0.5 * abs(ey) / c['psn'] - R['wv'] * 0.5 * ((wp / c['wn']) ** 2 + (wy / c['rn']) ** 2)
            - R['wdu'] * 0.5 * ((d0 / c['Vmax']) ** 2 + (d1 / c['Vmax']) ** 2))


def escalones(r, N, Ts, ret, amax, inicio=0.0):
    ref = np.zeros(N + 1); k = 0
    v = inicio
    while k <= N:
        L = max(1, math.floor((ret[0] + r.random() * (ret[1] - ret[0])) / Ts))
        ref[k:min(k + L, N + 1)] = v
        k += L
        v = (2 * r.random() - 1) * amax
    return ref


def pulsos(r, N, Ts, pr, amax, n=1):
    td = np.zeros(N + 1)
    for _ in range(n):
        if r.random() < pr:
            k0 = int(r.integers(0, N))
            L = math.floor((1 + 6 * r.random()) / Ts)
            td[k0:min(k0 + L, N + 1)] += (2 * r.random() - 1) * amax
    return td


def rampa_ref(ref, x0, d, circular=False):
    out = np.zeros(len(ref)); y = x0
    for k in range(len(ref)):
        e = envolver(ref[k] - y) if circular else ref[k] - y
        y = y + min(max(e, -d), d)
        out[k] = y
    return out


class Entorno:
    def __init__(self, cfg, pnom, rng):
        self.c = cfg; self.pn = pnom; self.rng = rng
        self.N = int(round(cfg['T'] / cfg['Ts']))
        self.Vsat = float(cfg['Vsat'])
        self.h = cfg['Ts'] / NSUB

    def reset(self):
        c, r = self.c, self.rng
        p = muestrear_valida(self.pn, c['dr'], r, c.get('Lmax'), c.get('cola'), c.get('cola_rev'))
        th0 = (2 * r.random() - 1) * c['th0max']; ps0 = (2 * r.random() - 1) * c['ps0max']
        self.refp = escalones(r, self.N, c['Ts'], c['retp'], c['refpmax'], (2 * r.random() - 1) * c['refpmax'])
        self.refy = escalones(r, self.N, c['Ts'], c['rety'], c['refymax'], ps0 + (2 * r.random() - 1) * c['refymax'] * 0.5)
        npu = int(c.get('npulsos', 1))
        self.tdp = pulsos(r, self.N, c['Ts'], c['pdist'], c['tdmax'], npu); self.tdy = pulsos(r, self.N, c['Ts'], c['pdist'], c.get('tdmaxy', c['tdmax']), npu)
        for _ in range(2):
            if r.random() < c.get('pempuje', 0.0):
                k0 = int(r.integers(0, self.N)); dur = 0.3 + 0.5 * r.random(); L = max(1, math.floor(dur / c['Ts']))
                dw = c.get('dwempuje', [0.4, 1.2])
                self.tdy[k0:min(k0 + L, self.N + 1)] += (1 if r.random() < 0.5 else -1) * p['Jy0'] * (dw[0] + (dw[1] - dw[0]) * r.random()) / (L * c['Ts'])
        if r.random() < c.get('pempuje_p', 0.0):
            k0 = int(r.integers(0, self.N)); L = max(1, math.floor((0.2 + 0.3 * r.random()) / c['Ts']))
            dwp = c.get('dwempuje_p', [0.3, 1.0])
            self.tdp[k0:min(k0 + L, self.N + 1)] += (1 if r.random() < 0.5 else -1) * p['Jp'] * (dwp[0] + (dwp[1] - dwp[0]) * r.random()) / (L * c['Ts'])
        self.sost = None; self.sostp = None
        if r.random() < c.get('psost', 0.0):
            k0 = int(r.integers(0, int(0.7 * self.N))); L = int((2 + 6 * r.random()) / c['Ts'])
            self.sost = (k0, k0 + L, (2 * r.random() - 1) * 0.8)
        if r.random() < c.get('psost_p', 0.0):
            k0 = int(r.integers(0, int(0.7 * self.N))); L = int((1 + 4 * r.random()) / c['Ts'])
            self.sostp = (k0, k0 + L, (2 * r.random() - 1) * 0.25)
        if r.random() < c.get('pconst', 0.0):
            self.refp = np.full(self.N + 1, (2 * r.random() - 1) * c['refpmax'] * 0.5)
            self.refy = np.full(self.N + 1, (2 * r.random() - 1) * math.pi)
        if r.random() < c.get('plejos', 0.0):
            ps0 = (2 * r.random() - 1) * 1.6
            self.refy = escalones(r, self.N, c['Ts'], [30, 31], 0.0, 0.0)
        v0, v1 = equilibrio(th0, p)
        u0 = min(max(v0 + (2 * r.random() - 1) * c['u0frac'] * self.Vsat, -self.Vsat), self.Vsat)
        u1 = min(max(v1 + (2 * r.random() - 1) * c['u0frac'] * self.Vsat, -self.Vsat), self.Vsat)
        w0 = r0 = 0.0
        if r.random() < c.get('phand', 0.0):
            th0 = (-16 + 19 * r.random()) * D2R; w0 = 0.1 * (2 * r.random() - 1); r0 = -0.6 * r.random()
            u0 = 8 * r.random(); u1 = -(3 + 7 * r.random())
        elif r.random() < c.get('prearme', 0.0):
            th0 = (2 * r.random() - 1) * 10 * D2R; w0 = 0.3 * (2 * r.random() - 1); r0 = 0.5 * (2 * r.random() - 1)
            u0 = 0.0; u1 = 0.0
        if c.get('vrefp', 0.0) > 0:
            self.refp = rampa_ref(self.refp, th0, c['vrefp'] * c['Ts'])
        if c.get('vrefy', 0.0) > 0:
            self.refy = rampa_ref(self.refy, ps0, c['vrefy'] * c['Ts'], True)
        self.dv0 = pulsos(r, self.N, c['Ts'], c.get('pdv', 0.0), c.get('dvmax', 0.0)); self.dv1 = pulsos(r, self.N, c['Ts'], c.get('pdv', 0.0), c.get('dvmax', 0.0))
        self.p = p; self.C = constantes(p); self.nd = pasos_retardo(p, c['Ts']); self.kn = coef_ruido(p, c['Ts']); self.n = (0.0, 0.0)
        self.x = (th0, w0, ps0, r0, rotor_ss(u0, p), rotor_ss(u1, p))
        self.thm = round(th0 / p['qp']) * p['qp']; self.psm = round(ps0 / p['qy']) * p['qy']
        self.wp = w0; self.wy = r0; self.u = (u0, u1); self.va = self.u; self.vb = self.u; self.zp = 0.0; self.zy = 0.0; self.k = 0
        self.ep_ant = self.refp[0] - self.thm; self.ey_ant = envolver(self.refy[0] - self.psm)
        return observacion(c, self.refp[0] - self.thm, w0, self.refp[0], envolver(self.refy[0] - self.psm), r0, u0, u1, 0.0, 0.0)

    def step(self, a):
        c, p, V = self.c, self.p, self.Vsat
        u0 = min(max(self.u[0] + a[0], -V), V); u1 = min(max(self.u[1] + a[1], -V), V)
        d0 = u0 - self.u[0]; d1 = u1 - self.u[1]
        self.u = (u0, u1)
        self.n, n0, n1 = ruido(self.n, self.x, self.C, self.kn, self.rng)
        k = self.k
        ua = (min(max(u0 + self.dv0[k], -V), V), min(max(u1 + self.dv1[k], -V), V))
        ep_, ey_ = 0.0, 0.0
        if self.sost is not None and self.sost[0] <= k < self.sost[1]:
            if k == self.sost[0]:
                self.psih = self.x[2] + self.sost[2]
            ey_ = -c.get('kmano', 0.3) * (self.x[2] - self.psih) - c.get('dmano', 0.08) * self.x[3]
        if self.sostp is not None and self.sostp[0] <= k < self.sostp[1]:
            if k == self.sostp[0]:
                self.thh = self.x[0] + self.sostp[2]
            ep_ = -c.get('kmano', 0.3) * (self.x[0] - self.thh) - c.get('dmano', 0.08) * self.x[1]
        self.x = avanzar(self.x, ua, self.va, self.vb, self.tdp[k] + n0 + ep_, self.tdy[k] + n1 + ey_, self.C, self.h, NSUB, self.nd)
        self.vb = self.va; self.va = ua
        self.k = k = k + 1
        thn = medir(self.x[0], p['qp'], p['pruido'], self.rng); psn = medir(self.x[2], p['qy'], p['pruido'], self.rng)
        self.wp = (thn - self.thm) / c['Ts']; self.wy = (psn - self.psm) / c['Ts']
        self.thm = thn; self.psm = psn
        ep = self.refp[k] - thn; ey = envolver(self.refy[k] - psn)
        self.zp = min(max(self.zp + ep * c['Ts'], -3 * c['zn']), 3 * c['zn'])
        fy = 1.0 - c['Ts'] / c['fuga_y'] if c.get('fuga_y') else 1.0
        self.zy = min(max(self.zy * fy + ey * c['Ts'], -3 * c['zyn']), 3 * c['zyn'])
        r = recompensa(ep, self.wp, ey, self.wy, d0, d1, c)
        if c.get('kprog'):
            g = c['gamma']; kp_, ky_ = c['kprog']
            r += kp_ * (abs(self.ep_ant) - g * abs(ep)) / c['thn'] + ky_ * (abs(self.ey_ant) - g * abs(ey)) / c['psn']
        self.ep_ant = ep; self.ey_ant = ey
        fin = abs(self.x[0]) > c['thlim']
        if fin:
            r -= c['pterm']
        return observacion(c, ep, self.wp, self.refp[k], ey, self.wy, u0, u1, self.zp, self.zy), r, fin


def politica(pol, o):
    h = np.maximum(pol['W1'] @ o + pol['b1'], 0)
    h = np.maximum(pol['W2'] @ h + pol['b2'], 0)
    return int(np.argmax(pol['W3'] @ h + pol['b3']))


def disenar_lqr(p, Ts, Q=(1 / (8 * D2R) ** 2, 0.05, 1 / (8 * D2R) ** 2, 0.05, 5.0, 2.0), R=(1 / 0.002 ** 2, 1 / 0.002 ** 2)):
    Jy = p['Jy0']
    A = np.zeros((6, 6)); B = np.zeros((6, 2))
    A[0, 1] = 1; A[1, 0] = -p['Ksp'] * math.cos(p['th0']) / p['Jp']; A[1, 1] = -p['Dp'] / p['Jp']
    A[2, 3] = 1; A[3, 3] = -p['Dy'] / Jy
    A[4, 0] = 1; A[5, 2] = 1
    B[1, 0] = 1 / p['Jp']; B[3, 1] = 1 / Jy
    M = expm(np.block([[A, B], [np.zeros((2, 8))]]) * Ts)
    Ad, Bd = M[:6, :6], M[:6, 6:]
    Qm = np.diag(Q); Rm = np.diag(R)
    P = solve_discrete_are(Ad, Bd, Qm, Rm)
    return np.linalg.solve(Rm + Bd.T @ P @ Bd, Bd.T @ P @ Ad)


def controlador_lqr(p, Ts, Vsat, **kw):
    c = dict(tipo='lqr', Vsat=Vsat, p=dict(p), vlin=10.0, tf=0.25, zlim=0.5)
    c['p']['ky'] = kw.pop('ky_ff', 0.0)
    c.update(kw)
    if 'K' not in c:
        c['K'] = disenar_lqr(p, Ts)
    return c


def paso_lqr(ctrl, thm, wp, psm, wy, refp, refy, u, zp, zy, Ts):
    K = ctrl['K']; p = ctrl['p']; V = ctrl['Vsat']; vl = ctrl['vlin']
    al = Ts / (Ts + ctrl['tf'])
    f = ctrl.get('filtro') or [wp, wy]
    f = [f[0] + al * (wp - f[0]), f[1] + al * (wy - f[1])]
    ctrl['filtro'] = f
    x = np.array([thm - refp, f[0], -envolver(refy - psm), f[1], zp, zy])
    tp, ty = -(K @ x)
    tp += p['Ksp'] * math.sin(refp - p['th0'])
    w1 = rotor_ss(u[1], p)
    v0 = voltaje_para_par(tp - p['kp'] * reaccion(w1, p), p, p['g0'], vl)
    v0 = min(max(v0, -V), V)
    w0 = rotor_ss(v0, p)
    v1 = voltaje_para_par(ty / max(math.cos(thm), 0.3) - p['ky'] * reaccion(w0, p), p, p['g1'], vl, p.get('rinv1'))
    v1 = min(max(v1, -V), V)
    dzp = (thm - refp) * Ts; dzy = -envolver(refy - psm) * Ts
    lim = ctrl.get('zlim', 0.5)
    zp = min(max(zp + dzp, -lim), lim); zy = min(max(zy + dzy, -lim), lim)
    return (v0, v1), zp, zy


def paso_control(ctrl, thm, wp, psm, wy, refp, refy, u, zp, zy, Ts):
    if ctrl['tipo'] == 'lqr':
        return paso_lqr(ctrl, thm, wp, psm, wy, refp, refy, u, zp, zy, Ts)
    pol = ctrl['pol']; V = ctrl['Vsat']
    a = politica(pol, observacion(pol, refp - thm, wp, refp, envolver(refy - psm), wy, u[0], u[1], zp, zy))
    u0 = min(max(u[0] + pol['A'][a, 0], -V), V); u1 = min(max(u[1] + pol['A'][a, 1], -V), V)
    return (u0, u1), zp, zy


def simular_lazo(ctrl, p, esc, Ts, thlim=45 * D2R, semilla=0, completo=False):
    refp, refy, tdp, tdy = esc['refp'], esc['refy'], esc['tdp'], esc['tdy']
    N = len(refp) - 1
    rng = np.random.default_rng(semilla)
    C = constantes(p); nd = pasos_retardo(p, Ts); h = Ts / NSUB; kn = coef_ruido(p, Ts); n = (0.0, 0.0)
    th0 = float(esc.get('th0', 0.0)); ps0 = float(esc.get('ps0', 0.0))
    v0, v1 = equilibrio(th0, p)
    u = (v0, v1) if esc.get('u_eq', True) else (0.0, 0.0)
    x = (th0, 0.0, ps0, 0.0, rotor_ss(u[0], p), rotor_ss(u[1], p))
    thm = round(th0 / p['qp']) * p['qp']; psm = round(ps0 / p['qy']) * p['qy']
    wp = wy = zp = zy = 0.0; va = vb = u
    pol = ctrl.get('pol')
    ctrl['filtro'] = None
    X = np.zeros((N + 1, 6)); U = np.zeros((N + 1, 2)); Y = np.zeros((N + 1, 4))
    X[0] = x; U[0] = u; Y[0] = (thm, psm, 0, 0)
    nfin = N + 1
    for k in range(N):
        u, zp, zy = paso_control(ctrl, thm, wp, psm, wy, refp[k], refy[k], u, zp, zy, Ts)
        n0 = n1 = 0.0
        if kn[1] > 0:
            n, n0, n1 = ruido(n, x, C, kn, rng)
        x = avanzar(x, u, va, vb, tdp[k] + n0, tdy[k] + n1, C, h, NSUB, nd)
        vb = va; va = u
        thn = medir(x[0], p['qp'], p['pruido'], rng); psn = medir(x[2], p['qy'], p['pruido'], rng)
        wp = (thn - thm) / Ts; wy = (psn - psm) / Ts; thm = thn; psm = psn
        if ctrl['tipo'] == 'dqn':
            zp = min(max(zp + (refp[k + 1] - thm) * Ts, -3 * pol['zn']), 3 * pol['zn'])
            zy = min(max(zy + envolver(refy[k + 1] - psm) * Ts, -3 * pol['zyn']), 3 * pol['zyn'])
        X[k + 1] = x; U[k + 1] = u; Y[k + 1] = (thm, psm, wp, wy)
        if abs(x[0]) > thlim:
            nfin = k + 2
            break
    if completo:
        return X[:nfin], U[:nfin], Y[:nfin]
    return X[:nfin], U[:nfin]


def metricas_eje(y, ref, pert, Ts):
    n = len(y); e = ref[:n] - y; D = 180 / math.pi
    M = round(2 / Ts)
    cam = np.where(np.abs(np.diff(ref)) > 1e-9)[0]
    ss = []
    for f in list(cam) + [len(ref) - 1]:
        i1 = min(f, n - 1)
        if i1 - M >= 0:
            ss.append(np.mean(np.abs(e[i1 - M:i1])) * D)
    ini = list(cam + 1); lim = ini[1:] + [len(ref)]
    Mp = []; ts = []
    for k0, kf in zip(ini, lim):
        k1 = min(kf, n)
        pp = np.where(pert[k0:k1])[0]
        if len(pp):
            k1 = k0 + pp[0]
        if k1 - k0 < 2:
            continue
        paso = ref[k0] - ref[k0 - 1]
        yy = y[k0:k1]
        Mp.append(100 * max(0.0, float(np.max((yy - ref[k0]) * np.sign(paso)))) / abs(paso))
        fuera = np.where(np.abs(yy - ref[k0]) > max(0.05 * abs(paso), 1 * D2R))[0]
        ts.append((fuera[-1] + 1 if len(fuera) else 0) * Ts)
    return dict(IAE=float(np.sum(np.abs(e)) * Ts * D), ess=float(np.mean(ss)) if ss else 0.0, essmax=float(np.max(ss)) if ss else 0.0,
                Mp=float(max(Mp)) if Mp else 0.0, ts=float(np.mean(ts)) if ts else 0.0)


def metricas(X, U, esc, Ts):
    n = len(X); pert = (esc['tdp'] != 0) | (esc['tdy'] != 0)
    mp = metricas_eje(X[:, 0], esc['refp'], pert, Ts); my = metricas_eje(X[:, 2], esc['refy'], pert, Ts)
    m = {f'{k}_p': v for k, v in mp.items()}
    m.update({f'{k}_y': v for k, v in my.items()})
    m['TV'] = float(np.sum(np.abs(np.diff(U, axis=0))))
    m['completo'] = bool(n == len(esc['refp']))
    m['J'] = mp['IAE'] + my['IAE'] / 3 + 20 * mp['essmax'] + 10 * my['essmax'] + 1e6 * (not m['completo'])
    return m


def escenario(nombre, Ts=0.05):
    if nombre == 'seguimiento':
        T = 64; cp = [(2, 10), (18, -10), (34, 15), (50, 0)]; cy = [(10, 40), (26, -40), (42, 0)]
    elif nombre == 'validacion':
        T = 40; cp = [(2, 12), (14, -8), (26, 4)]; cy = [(8, 30), (20, -20), (32, 10)]
    elif nombre == 'suave':
        T = 48; cp = [(2, 8), (26, 0)]; cy = [(10, 20), (34, 0)]
    elif nombre == 'perturbacion':
        T = 40; cp = [(2, 10)]; cy = [(2, 20)]
    else:
        raise ValueError(nombre)
    N = int(round(T / Ts)); t = np.arange(N + 1) * Ts
    refp = np.zeros(N + 1); refy = np.zeros(N + 1)
    for t0, v in cp:
        refp[t >= t0] = v * D2R
    for t0, v in cy:
        refy[t >= t0] = v * D2R
    tdp = np.zeros(N + 1); tdy = np.zeros(N + 1)
    if nombre == 'perturbacion':
        tdp[(t >= 15) & (t < 20)] = 0.004; tdy[(t >= 27) & (t < 32)] = 0.004
    return dict(nombre=nombre, refp=refp, refy=refy, tdp=tdp, tdy=tdy, th0=0.0, ps0=0.0)


def red_a_pol(red, cfg, episodio=0):
    P = red.P
    return dict(W1=P[0].T.copy(), b1=P[1].copy(), W2=P[2].T.copy(), b2=P[3].copy(), W3=P[4].T.copy(), b3=P[5].copy(), A=np.asarray(cfg['A'], float),
                thn=float(cfg['thn']), wn=float(cfg['wn']), psn=float(cfg['psn']), rn=float(cfg['rn']), zn=float(cfg['zn']), zyn=float(cfg['zyn']),
                Vmax=float(cfg['Vmax']), Vsat=float(cfg['Vsat']), Ts=float(cfg['Ts']), episodio=float(episodio),
                fy=1.0 - float(cfg['Ts']) / float(cfg['fuga_y']) if cfg.get('fuga_y') else 1.0)


def cargar_pol(archivo):
    s = loadmat(archivo, squeeze_me=True, struct_as_record=False)['pol']
    pol = {k: np.asarray(getattr(s, k), float) for k in ('W1', 'b1', 'W2', 'b2', 'W3', 'b3', 'A')}
    for k in ('thn', 'wn', 'psn', 'rn', 'zn', 'zyn', 'Vmax', 'Vsat', 'Ts', 'episodio'):
        pol[k] = float(getattr(s, k))
    pol['fy'] = float(getattr(s, 'fy', 1.0))
    pol['A'] = pol['A'].reshape(-1, 2)
    return pol


def evaluar_pol(pol, p, esc, Ts, Vsat):
    X, U = simular_lazo(dict(tipo='dqn', pol=pol, Vsat=Vsat), p, esc, Ts)
    m = metricas(X, U, esc, Ts)
    return m, m['J']


def entrenar(d, semilla, episodios=None, guardar=True, eco=True, aviso=None):
    cfg, pnom = d['cfg'], d['pnom']
    episodios = int(episodios or cfg['episodios'])
    rng = np.random.default_rng(semilla)
    env = Entorno(cfg, pnom, rng)
    nobs = len(env.reset()); A = cfg['A']; na = len(A)
    tam = [nobs] + [int(c) for c in cfg['capas']] + [na]
    red = base.Red(tam, rng); obj = base.Red(tam, rng); obj.copiar(red)
    if cfg.get('inicio'):
        q = cargar_pol(cfg['inicio'])
        W3, b3 = q['W3'], q['b3']
        if q['A'].shape != np.asarray(A).shape or not np.allclose(q['A'], A):
            idx = [int(np.argmin(np.sum((q['A'] - np.asarray(a)) ** 2, axis=1))) for a in A]
            W3 = W3[idx]; b3 = b3[idx] - 0.05 * np.array([float(np.sum((q['A'][j] - np.asarray(a)) ** 2) > 0) for j, a in zip(idx, A)])
        red.P = [q['W1'].T.copy(), q['b1'].copy(), q['W2'].T.copy(), q['b2'].copy(), W3.T.copy(), b3.copy()]
        obj.copiar(red)
    beta = float(cfg.get('polyak', 0)); prom = base.Red(tam, np.random.default_rng(0)); prom.copiar(red)
    Nb = int(cfg['buffer']); B = int(cfg['B'])
    S = np.zeros((Nb, nobs)); S2 = np.zeros((Nb, nobs)); Aa = np.zeros(Nb, int); Rr = np.zeros(Nb); Dd = np.zeros(Nb)
    nb = ptr = pasos = 0
    eps = cfg['eps0']
    val = escenario('validacion', cfg['Ts'])
    rv = np.random.default_rng(2024)
    plantas = [pnom] + [muestrear_valida(pnom, cfg['dr'], rv, cfg.get('Lmax'), cfg.get('cola'), cfg.get('cola_rev')) for _ in range(int(cfg['nval']))]
    if cfg.get('val_bloque'):
        import bloque_2gdl as bq
        casos_val = [(pnom, 1.0), (pnom, -1.0)] + [(q, 1.0 if i % 2 else -1.0) for i, q in enumerate(plantas[1:])]
    curva = dict(episodio=[], recompensa=[], promedio=[], pasos=[])
    tabla = []; mejor = (math.inf, None, 0); top = []
    t0 = time.time()
    for ep in range(1, episodios + 1):
        s = env.reset(); R = 0.0; k = 0
        lr = cfg['lr'] + (cfg['lrfin'] - cfg['lr']) * (ep - 1) / max(episodios - 1, 1)
        for k in range(1, env.N + 1):
            a = int(rng.integers(na)) if rng.random() < eps else int(np.argmax(red.fwd(s[None])[0]))
            s2, r, fin = env.step(A[a])
            S[ptr] = s; Aa[ptr] = a; Rr[ptr] = r; S2[ptr] = s2; Dd[ptr] = float(fin)
            ptr = (ptr + 1) % Nb; nb = min(nb + 1, Nb); pasos += 1
            R += r; s = s2
            if eps > cfg['epsmin']:
                eps *= 1 - cfg['epsdecay']
            if nb >= cfg['warm'] and pasos % int(cfg.get('cada', 1)) == 0:
                idx = rng.integers(0, nb, B)
                q2 = obj.fwd(S2[idx])
                a2 = np.argmax(red.fwd(S2[idx]), 1)
                y = Rr[idx] + cfg['gamma'] * (1 - Dd[idx]) * q2[np.arange(B), a2]
                red.entrenar(S[idx], Aa[idx], y, lr, cfg['gth'], cfg['l2'])
                obj.copiar(red, cfg['tau'])
                prom.copiar(red, beta)
            if fin:
                break
        curva['episodio'].append(ep); curva['recompensa'].append(R); curva['pasos'].append(k)
        curva['promedio'].append(float(np.mean(curva['recompensa'][-25:])))
        if ep % int(cfg['evalcada']) == 0 or ep == episodios:
            J = math.inf
            for cand in (red, prom):
                polc = red_a_pol(cand, cfg, ep)
                if cfg.get('val_bloque'):
                    if cfg.get('val_modos'):
                        mv = cfg['val_modos']
                        Js = [bq.costo(polc, q, sy, i, modo=int(mv[i % len(mv)]), signo=cfg.get('val_signo'), vsat=cfg['Vsat']) for i, (q, sy) in enumerate(casos_val)]
                    elif cfg.get('val_empuje'):
                        Js = [bq.costo(polc, q, sy, i, modo=1 if i < 2 else (1, 2, 3)[i % 3]) for i, (q, sy) in enumerate(casos_val)]
                    else:
                        Js = [bq.costo(polc, q, sy, i, modo=2 if (cfg.get('val_modo2') and i >= 2 and i % 2) else 1) for i, (q, sy) in enumerate(casos_val)]
                    Jc = float(np.mean([j[0] for j in Js])); m0 = Js[0][1]
                    if Jc < J:
                        J, m, pol = Jc, m0, polc
                    continue
                Js = []; m0 = None
                for pv in plantas:
                    mc, Jc = evaluar_pol(polc, pv, val, cfg['Ts'], cfg['Vsat'])
                    m0 = m0 or mc; Js.append(Jc)
                    if Jc > 1e5:
                        break
                Jc = float(np.mean(Js)) if len(Js) == len(plantas) else 1e6
                if Jc < J:
                    J, m, pol = Jc, m0, polc
            tabla.append([ep, m['IAE_p'], m['IAE_y'], m['essmax_p'], m['essmax_y'], J])
            if J < mejor[0]:
                mejor = (J, pol, ep)
            cada = int(cfg.get('guardar_cada', 0))
            if cada and guardar and ep % cada == 0:
                carpeta = os.path.join(RES, 'puntos', f'{cfg["nombre"]}_s{semilla}')
                os.makedirs(carpeta, exist_ok=True)
                savemat(os.path.join(carpeta, f'ep{ep:05d}.mat'), base.flotante(dict(pol=pol, Jval=float(J), episodio=float(ep), semilla=float(semilla))), oned_as='column', do_compression=True)
            ntop = int(cfg.get('guardar_top', 0))
            if ntop and guardar and (len(top) < ntop or J < top[-1][0]):
                top = sorted(top + [(J, pol, ep)], key=lambda x: x[0])[:ntop]
                carpeta = os.path.join(RES, 'candidatas')
                os.makedirs(carpeta, exist_ok=True)
                for i, (Jt, pt, et) in enumerate(top):
                    savemat(os.path.join(carpeta, f'candidata_{cfg["nombre"]}_s{semilla}_{i + 1}.mat'), base.flotante(dict(pol=pt, Jval=float(Jt), episodio=float(et), semilla=float(semilla))), oned_as='column', do_compression=True)
            if eco:
                print(f'[{cfg["nombre"]} s{semilla}] ep {ep}/{episodios}  R25 {curva["promedio"][-1]:8.1f}  eps {eps:.3f}  J_val {J:9.1f}  IAE {m["IAE_p"]:6.1f}/{m["IAE_y"]:6.1f}  {time.time() - t0:5.0f} s', flush=True)
        if aviso is not None:
            aviso(dict(ep=ep, episodios=episodios, R=R, promedio=curva['promedio'][-1], eps=eps, mejor=mejor[0], mejor_ep=mejor[2], t=time.time() - t0))
    tiempo = time.time() - t0
    salida = dict(pol=mejor[1], curva={k: np.asarray(v, float) for k, v in curva.items()}, tabla=np.asarray(tabla, float), tiempo=tiempo,
                  Jval=float(mejor[0]), semilla=float(semilla), episodio=float(mejor[2]), pasos=float(pasos))
    if guardar:
        os.makedirs(RES, exist_ok=True)
        archivo = os.path.join(RES, f'agente_{cfg["nombre"]}_s{semilla}.mat')
        savemat(archivo, base.flotante(salida), oned_as='column', do_compression=True)
        if eco:
            print(f'[{cfg["nombre"]} s{semilla}] listo en {tiempo / 60:.1f} min; mejor: episodio {mejor[2]}, J_val {mejor[0]:.1f} -> {archivo}', flush=True)
    return semilla, float(mejor[0]), tiempo, pasos


def preparar(archivo_ent=None, archivo_cfg=None):
    d = cargar_entrenamiento(archivo_ent)
    d['pnom'] = cargar_config(archivo_cfg)[0]
    return d


def _trabajo(args):
    d, s = args
    return entrenar(d, s)


def modo_entrenar(semillas, archivo_ent=None):
    d = preparar(archivo_ent)
    if semillas and semillas[0].endswith('.json'):
        extra = json.load(open(semillas[0]))
        if 'config' in extra:
            d['pnom'] = cargar_config(extra.pop('config'))[0]
        d['cfg'].update(extra)
        if 'niveles0' in extra or 'niveles1' in extra:
            c = d['cfg']
            c['A0'] = np.asarray(c['niveles0'], float); c['A1'] = np.asarray(c['niveles1'], float)
            c['A'] = np.array([[a, b] for a in c['A0'] for b in c['A1']], float)
        semillas = semillas[1:]
    sem = [int(s) for s in semillas] if semillas else d['semillas']
    if len(sem) == 1:
        res = [entrenar(d, sem[0])]
    else:
        with Pool(min(len(sem), os.cpu_count() or 1)) as pool:
            res = pool.map(_trabajo, [(d, s) for s in sem])
    for s, J, t, n in res:
        print(f'RESULTADO semilla={s} Jval={J:.2f} tiempo={t / 60:.1f} min pasos={n}', flush=True)


def seleccionar(nombre='gemelo2', semillas=(1, 2, 3)):
    import shutil
    import glob
    mejor = None
    for f in sorted(glob.glob(os.path.join(RES, f'agente_{nombre}*_s*.mat'))):
        s = os.path.basename(f)[len('agente_'):-4]
        if True:
            m = loadmat(f, squeeze_me=True)
            J = float(m['Jval'])
            print(f'  {s}: J_val {J:.1f} (episodio {float(m["episodio"]):.0f})')
            if mejor is None or J < mejor[0]:
                mejor = (J, f, s)
    shutil.copyfile(mejor[1], os.path.join(RES, f'agente_{nombre}.mat'))
    print(f'Agente principal: {mejor[2]}, J_val {mejor[0]:.1f}')
    return mejor


def modo_info():
    p, c = cargar_config()
    print(c['estado'])
    for th in (-20, -10, 0, 10, 20):
        v0, v1 = equilibrio(th * D2R, p)
        print(f'  sostener theta = {th:4d} grados: V0 = {v0:6.2f} V, V1 = {v1:6.2f} V')
    for v in (3, 5, 8):
        w = rotor_ss(v, p)
        print(f'  rotor trasero solo con {v} V: guinada a {empuje(w, p, p["g1"]) / p["Dy"]:.2f} rad/s en estado estacionario (sin friccion seca)')
    Ksp, Jp, Dp = p['Ksp'], p['Jp'], p['Dp']
    print(f'  periodo libre de cabeceo {2 * math.pi / math.sqrt(Ksp / Jp):.2f} s, zeta {Dp / (2 * math.sqrt(Ksp * Jp)):.3f}; constante de tiempo de guinada {p["Jy0"] / p["Dy"]:.1f} s')


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == 'info':
        modo_info()
    elif len(sys.argv) >= 2 and sys.argv[1] == 'entrenar':
        modo_entrenar(sys.argv[2:])
    elif len(sys.argv) >= 2 and sys.argv[1] == 'seleccionar':
        seleccionar()
    else:
        print('Uso: python aero2_2gdl.py info | entrenar [semillas] | seleccionar')
