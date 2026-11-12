import numpy as np, json, sys, time, os

D2R = np.pi / 180.0

def params(**kw):
    p = dict(Jp=0.0219, Dp=0.0071, Ksp=0.0375, Kp=0.0011, Vmax=24.0,
             dzp=0.0, dzn=0.0, rneg=1.0, curv=0.0, tm=0.0, tc=0.0,
             q=2 * np.pi / 2880, delay=0)
    p.update(kw)
    return p

def tau_ss(u, p):
    u = min(max(u, -p['Vmax']), p['Vmax'])
    if u >= 0:
        v = max(u - p['dzp'], 0.0); k = p['Kp']
    else:
        v = max(-u - p['dzn'], 0.0); k = p['Kp'] * p['rneg']
    s = (1 - p['curv']) * v + p['curv'] * v * v / p['Vmax']
    return np.sign(u) * k * s

def deriv(x, ts, td, p):
    th, w, tr = x
    trq = tr if p['tm'] > 1e-4 else ts
    dw = (trq - p['Dp'] * w - p['Ksp'] * np.sin(th) - p['tc'] * np.tanh(w / 0.02) + td) / p['Jp']
    dtr = (ts - tr) / p['tm'] if p['tm'] > 1e-4 else 0.0
    return np.array([w, dw, dtr])

def plant_step(x, u, td, p, Ts, nsub=5):
    ts = tau_ss(u, p)
    h = Ts / nsub
    if p['tm'] > 0:
        a = np.exp(-h / p['tm']); am = np.exp(-h / (2 * p['tm'])); tr = x[2]
    else:
        a = 0.0; am = 0.0; tr = ts
    def f(s, trq):
        return np.array([s[1], (trq - p['Dp'] * s[1] - p['Ksp'] * np.sin(s[0]) - p['tc'] * np.tanh(s[1] / 0.02) + td) / p['Jp']])
    s = x[:2].copy()
    for _ in range(nsub):
        tmid = ts + (tr - ts) * am; tfin = ts + (tr - ts) * a
        k1 = f(s, tr); k2 = f(s + 0.5 * h * k1, tmid); k3 = f(s + 0.5 * h * k2, tmid); k4 = f(s + h * k3, tfin)
        s = s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        tr = tfin
    return np.array([s[0], s[1], tr])

class Env:
    def __init__(self, cfg, p_nom, rng):
        self.c = cfg; self.pn = p_nom; self.rng = rng
        self.Ts = cfg['Ts']; self.N = int(round(cfg['T'] / cfg['Ts']))
        self.mode = cfg['mode']
        if self.mode == 'inc':
            self.A = np.array(cfg['dU'], float)
        else:
            self.A = np.linspace(-p_nom['Vmax'], p_nom['Vmax'], cfg['na'])
        self.nobs = 4 if self.mode in ('inc', 'absint') else 3

    def sample_params(self):
        p = dict(self.pn)
        dr = self.c.get('dr', None)
        if dr:
            r = self.rng
            for k in ('Jp', 'Dp', 'Ksp', 'Kp'):
                p[k] = self.pn[k] * (1 + r.uniform(-dr['rel'], dr['rel']))
            p['dzp'] = r.uniform(0, dr['dz']); p['dzn'] = r.uniform(0, dr['dz'])
            p['rneg'] = r.uniform(1 - dr['asym'], 1 + dr['asym'])
            p['curv'] = r.uniform(0, dr['curv']); p['tm'] = r.uniform(0, dr['tm'])
            p['tc'] = r.uniform(0, dr['tc']); p['delay'] = int(r.random() < dr['pdelay'])
        return p

    def make_schedule(self):
        r = self.rng; c = self.c; N = self.N
        ref = np.zeros(N + 1)
        t = 0; val = r.uniform(-c['refmax'], c['refmax']) * D2R
        while t <= N:
            L = int(r.uniform(c['hold'][0], c['hold'][1]) / self.Ts)
            ref[t:t + L] = val
            t += L
            val = r.uniform(-c['refmax'], c['refmax']) * D2R
        td = np.zeros(N + 1)
        if r.random() < c['pdist']:
            t0 = r.integers(0, N); L = int(r.uniform(1, 8) / self.Ts)
            td[t0:t0 + L] = r.uniform(-c['tdmax'], c['tdmax'])
        return ref, td

    def obs(self):
        e = self.ref[self.k] - self.thm
        o = [e / self.c['thn'], self.west / self.c['wn'], self.ref[self.k] / self.c['thn']]
        if self.mode == 'inc':
            o.append(self.u / self.p['Vmax'])
        elif self.mode == 'absint':
            o.append(self.z / self.c['zn'])
        return np.array(o, np.float32)

    def reset(self, p=None, ref=None, td=None, x0=None, u0=None):
        self.p = p if p is not None else self.sample_params()
        if ref is None:
            self.ref, self.td = self.make_schedule()
        else:
            self.ref, self.td = ref, td
        self.N = len(self.ref) - 1
        r = self.rng
        th0 = r.uniform(-self.c['th0max'], self.c['th0max']) * D2R if x0 is None else x0
        self.u = (r.uniform(-1, 1) * self.c['u0frac'] * self.p['Vmax']) if u0 is None else u0
        if self.mode != 'inc':
            self.u = 0.0
        self.x = np.array([th0, 0.0, tau_ss(self.u, self.p)])
        self.thm = np.round(th0 / self.p['q']) * self.p['q']
        self.west = 0.0; self.z = 0.0; self.k = 0
        self.ubuf = [self.u, self.u]
        return self.obs()

    def step(self, a):
        c = self.c; p = self.p
        if self.mode == 'inc':
            du = self.A[a]; unew = min(max(self.u + du, -p['Vmax']), p['Vmax'])
        else:
            unew = self.A[a]
        du_eff = unew - self.u
        self.u = unew
        self.ubuf.append(unew)
        uapp = self.ubuf[-1 - p['delay']]
        self.x = plant_step(self.x, uapp, self.td[self.k], p, self.Ts)
        self.k += 1
        thm_new = np.round(self.x[0] / p['q']) * p['q']
        self.west = (thm_new - self.thm) / self.Ts
        self.thm = thm_new
        e = self.ref[self.k] - self.thm
        if self.mode == 'absint':
            self.z = float(np.clip(self.z + e * self.Ts, -c['zn'] * 3, c['zn'] * 3))
        en = e / c['thn']; wn = self.west / c['wn']
        R = c['rew']
        if R['type'] == 'quad':
            cost = R['we'] * en ** 2 + R['wv'] * wn ** 2 + R['wdu'] * (du_eff / p['Vmax']) ** 2 + R['wu'] * (self.u / p['Vmax']) ** 2
            r = -cost
        elif R['type'] == 'abs':
            cost = R['we'] * abs(en) + R['wv'] * abs(wn) + R['wdu'] * abs(du_eff) / p['Vmax'] + R['wu'] * abs(self.u) / p['Vmax']
            r = -cost
        elif R['type'] == 'gauss':
            r = np.exp(-(e / (R['sig'] * D2R)) ** 2) - R['we'] * abs(en) - R['wv'] * wn ** 2 - R['wdu'] * (du_eff / p['Vmax']) ** 2
        if R.get('bonus', 0) and abs(e) < R['etol'] * D2R:
            r += R['bonus']
        term = abs(self.x[0]) > c['thlim'] * D2R
        if term:
            r -= c['pterm']
        trunc = self.k >= self.N
        return self.obs(), float(r), bool(term), bool(trunc)

class MLP:
    def __init__(self, sizes, rng):
        self.P = []
        for fi, fo in zip(sizes[:-1], sizes[1:]):
            lim = np.sqrt(6.0 / (fi + fo))
            self.P += [rng.uniform(-lim, lim, (fi, fo)).astype(np.float32), np.zeros(fo, np.float32)]
        self.m = [np.zeros_like(x) for x in self.P]; self.v = [np.zeros_like(x) for x in self.P]; self.t = 0

    def fwd(self, x, keep=False):
        h = x; acts = [x]
        L = len(self.P) // 2
        for i in range(L):
            z = h @ self.P[2 * i] + self.P[2 * i + 1]
            h = np.maximum(z, 0) if i < L - 1 else z
            acts.append(h)
        return (h, acts) if keep else h

    def copy_from(self, o, tau=1.0):
        for i in range(len(self.P)):
            self.P[i] = (1 - tau) * self.P[i] + tau * o.P[i] if tau < 1 else o.P[i].copy()

    def train(self, x, a, y, lr, gth, l2=1e-4):
        q, acts = self.fwd(x, keep=True)
        B = x.shape[0]
        g = np.zeros_like(q); idx = np.arange(B)
        g[idx, a] = (q[idx, a] - y) / B
        L = len(self.P) // 2; grads = [None] * len(self.P)
        for i in reversed(range(L)):
            hin = acts[i]
            grads[2 * i] = hin.T @ g + l2 * self.P[2 * i]
            grads[2 * i + 1] = g.sum(0) + l2 * self.P[2 * i + 1]
            if i > 0:
                g = (g @ self.P[2 * i].T) * (acts[i] > 0)
        self.t += 1
        b1, b2, eps = 0.9, 0.999, 1e-8
        for j in range(len(self.P)):
            gr = grads[j]
            n = np.linalg.norm(gr)
            if n > gth:
                gr = gr * (gth / n)
            self.m[j] = b1 * self.m[j] + (1 - b1) * gr
            self.v[j] = b2 * self.v[j] + (1 - b2) * gr * gr
            mh = self.m[j] / (1 - b1 ** self.t); vh = self.v[j] / (1 - b2 ** self.t)
            self.P[j] -= (lr * mh / (np.sqrt(vh) + eps)).astype(np.float32)
        return float(np.mean((q[idx, a] - y) ** 2))

def train_dqn(cfg, seed=0, log=None):
    rng = np.random.default_rng(seed)
    pn = params(**cfg.get('pnom', {}))
    env = Env(cfg, pn, rng)
    na = len(env.A); h = cfg['hidden']
    net = MLP([env.nobs] + h + [na], rng); tgt = MLP([env.nobs] + h + [na], rng); tgt.copy_from(net)
    Nbuf = cfg['buf']; S = np.zeros((Nbuf, env.nobs), np.float32); S2 = np.zeros_like(S)
    Aa = np.zeros(Nbuf, np.int64); Rr = np.zeros(Nbuf, np.float32); Dd = np.zeros(Nbuf, np.float32)
    nb = 0; ptr = 0
    eps = cfg['eps0']; gstep = 0; ep_rewards = []; t0 = time.time(); best = [1e18, None, 0]
    for ep in range(cfg['episodes']):
        s = env.reset(); R = 0.0
        for k in range(env.N):
            if rng.random() < eps:
                a = int(rng.integers(na))
            else:
                a = int(np.argmax(net.fwd(s[None])[0]))
            s2, r, term, trunc = env.step(a)
            S[ptr] = s; Aa[ptr] = a; Rr[ptr] = r; S2[ptr] = s2; Dd[ptr] = float(term)
            ptr = (ptr + 1) % Nbuf; nb = min(nb + 1, Nbuf)
            R += r; s = s2; gstep += 1
            if eps > cfg['epsmin']:
                eps *= (1 - cfg['epsdecay'])
            if nb >= cfg['warm'] and gstep % cfg['lfreq'] == 0:
                for _ in range(cfg['nmb']):
                    idx = rng.integers(0, nb, cfg['B'])
                    q2t = tgt.fwd(S2[idx])
                    if cfg['double']:
                        a2 = np.argmax(net.fwd(S2[idx]), 1)
                        qn = q2t[np.arange(len(idx)), a2]
                    else:
                        qn = q2t.max(1)
                    y = Rr[idx] + cfg['gamma'] * (1 - Dd[idx]) * qn
                    net.train(S[idx], Aa[idx], y, cfg['lr'], cfg['gth'])
                    net.nupd = getattr(net, 'nupd', 0) + 1
                    if cfg['tgt'] == 'soft':
                        tgt.copy_from(net, cfg['tau'])
                    elif net.nupd % cfg['C'] == 0:
                        tgt.copy_from(net)
            if term or trunc:
                break
        ep_rewards.append(R)
        if (ep + 1) % 25 == 0:
            refv, tdv = scenario_val(cfg['Ts'])
            ctrlv = DQNCtrl(net, cfg, env.A, pn['Vmax'])
            thv, wv, uv = simulate(ctrlv, pn, refv, tdv, cfg['Ts'])
            mv = metrics(thv, uv, refv, cfg['Ts'])
            iv = mv['IAE'] + 20 * mv['essmax'] if len(thv) == len(refv) else 1e9
            if iv < best[0]:
                best[0] = iv; best[1] = [x.copy() for x in net.P]; best[2] = ep + 1
        if log and (ep + 1) % 25 == 0:
            print(f"ep {ep+1} R {np.mean(ep_rewards[-25:]):.1f} eps {eps:.3f} t {time.time()-t0:.0f}s", file=log, flush=True)
    net.final_P = [x.copy() for x in net.P]
    if best[1] is not None:
        net.P = best[1]
    net.best_ep = best[2]; net.best_iae = best[0]
    return net, env, np.array(ep_rewards)

def scenario_track(Ts, T=40.0):
    N = int(round(T / Ts)); t = np.arange(N + 1) * Ts
    ref = np.zeros(N + 1)
    for (t0, v) in [(1, 10), (9, 25), (17, -15), (25, -30), (33, 0)]:
        ref[t >= t0] = v * D2R
    return ref, np.zeros(N + 1)

def scenario_val(Ts, T=36.0):
    N = int(round(T / Ts)); t = np.arange(N + 1) * Ts
    ref = np.zeros(N + 1)
    for (t0, v) in [(1, -30), (8, 20), (15, 30), (22, -10), (29, 5)]:
        ref[t >= t0] = v * D2R
    return ref, np.zeros(N + 1)

def scenario_dist(Ts, T=30.0):
    N = int(round(T / Ts)); t = np.arange(N + 1) * Ts
    ref = np.zeros(N + 1); ref[t >= 1] = 15 * D2R
    td = np.zeros(N + 1); td[(t >= 8) & (t < 16)] = 0.004; td[(t >= 20) & (t < 20.2)] = 0.03
    return ref, td

def run_policy(env, policy, p, ref, td, x0=0.0, u0=0.0):
    s = env.reset(p=p, ref=ref, td=td, x0=x0, u0=u0)
    th = [env.x[0]]; w = [env.x[1]]; u = [env.u]
    for k in range(env.N):
        a = policy(s)
        s, r, term, trunc = env.step(a)
        th.append(env.x[0]); w.append(env.x[1]); u.append(env.u)
        if term:
            break
    return np.array(th), np.array(w), np.array(u)

def metrics(th, u, ref, Ts):
    n = len(th); e = ref[:n] - th
    iae = np.sum(np.abs(e)) * Ts / D2R
    ise = np.sum(e ** 2) * Ts / D2R ** 2
    du = np.sum(np.abs(np.diff(u)))
    tv = du
    ss = []
    chg = np.where(np.abs(np.diff(ref)) > 1e-9)[0]
    seg_ends = list(chg) + [len(ref) - 1]
    for se in seg_ends:
        i1 = min(se, n - 1); i0 = max(i1 - int(2.0 / Ts), 0)
        ss.append(np.mean(np.abs(e[i0:i1])) / D2R)
    return dict(IAE=iae, ISE=ise, TV=tv, ess=float(np.mean(ss)), essmax=float(np.max(ss)),
                energy=float(np.sum(u ** 2) * Ts), complete=bool(n == len(ref)))

class LQI:
    def __init__(self, p, Ts, poles_c, aw=True):
        import scipy.signal as sg
        a0 = p['Ksp'] / p['Jp']; a1 = p['Dp'] / p['Jp']; b = p['Kp'] / p['Jp']
        A = np.array([[0, 1, 0], [-a0, -a1, 0], [-1, 0, 0]]); B = np.array([[0], [b], [0]])
        Ad, Bd, *_ = sg.cont2discrete((A, B, np.eye(3), np.zeros((3, 1))), Ts, method='zoh')
        zp = np.exp(np.array(poles_c) * Ts)
        K = sg.place_poles(Ad, Bd, zp).gain_matrix
        self.K = K[0]; self.Ts = Ts; self.Vmax = p['Vmax']; self.aw = aw

    def reset(self):
        self.z = 0.0

    def __call__(self, thm, west, ref, uprev):
        u = -(self.K[0] * (thm - ref) + self.K[1] * west + self.K[2] * self.z)
        dz = (ref - thm) * self.Ts
        du = -self.K[2] * dz
        if not (self.aw and ((u > self.Vmax and du > 0) or (u < -self.Vmax and du < 0))):
            self.z += dz
        return min(max(u, -self.Vmax), self.Vmax)

class DQNCtrl:
    def __init__(self, net, cfg, A, Vmax):
        self.net = net; self.c = cfg; self.A = A; self.Vmax = Vmax; self.mode = cfg['mode']

    def reset(self):
        self.z = 0.0

    def __call__(self, thm, west, ref, uprev):
        c = self.c; e = ref - thm
        o = [e / c['thn'], west / c['wn'], ref / c['thn']]
        if self.mode == 'inc':
            o.append(uprev / self.Vmax)
        elif self.mode == 'absint':
            o.append(self.z / c['zn'])
        a = int(np.argmax(self.net.fwd(np.array(o, np.float32)[None])[0]))
        if self.mode == 'inc':
            u = min(max(uprev + self.A[a], -self.Vmax), self.Vmax)
        else:
            u = self.A[a]
        return u

def simulate(ctrl, p, ref, td, Ts, x0=0.0, u0=0.0, thlim=60.0, dist_volts=None):
    N = len(ref) - 1
    x = np.array([x0, 0.0, tau_ss(u0, p)])
    thm = np.round(x0 / p['q']) * p['q']; west = 0.0; u = u0
    ctrl.reset()
    TH = np.zeros(N + 1); W = np.zeros(N + 1); U = np.zeros(N + 1); WE = np.zeros(N + 1)
    TH[0] = x[0]; U[0] = u
    ubuf = [u, u]
    for k in range(N):
        u = ctrl(thm, west, ref[k], u)
        ubuf.append(u)
        uapp = ubuf[-1 - p['delay']]
        if dist_volts is not None:
            uapp = uapp + dist_volts[k]
        x = plant_step(x, uapp, td[k], p, Ts)
        thn = np.round(x[0] / p['q']) * p['q']
        west = (thn - thm) / Ts; thm = thn
        if hasattr(ctrl, 'z') and getattr(ctrl, 'mode', '') == 'absint':
            ctrl.z = float(np.clip(ctrl.z + (ref[k + 1] - thm) * Ts, -ctrl.c['zn'] * 3, ctrl.c['zn'] * 3))
        TH[k + 1] = x[0]; W[k + 1] = x[1]; U[k + 1] = u; WE[k + 1] = west
        if abs(x[0]) > thlim * D2R:
            return TH[:k + 2], W[:k + 2], U[:k + 2]
    return TH, W, U
