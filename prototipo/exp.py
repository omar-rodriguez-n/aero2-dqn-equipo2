import numpy as np, json, sys, time, pickle, itertools
from aero2 import *

BASE = dict(Ts=0.05, T=20.0, refmax=30.0, hold=(4.0, 8.0), th0max=30.0, u0frac=0.6,
            pdist=0.5, tdmax=0.004, thn=30 * D2R, wn=1.0, zn=0.5, thlim=50.0, pterm=200.0,
            hidden=[64, 64], buf=100000, B=64, gamma=0.99, lr=1e-3, gth=1.0,
            eps0=1.0, epsmin=0.02, epsdecay=5e-5, warm=1000, lfreq=1, nmb=1,
            double=True, tgt='soft', tau=1e-3, C=1000, episodes=400,
            dU=[-4.0, -1.5, -0.5, -0.1, 0.0, 0.1, 0.5, 1.5, 4.0], na=21)

CFGS = {
    'inc_quad': dict(mode='inc', rew=dict(type='quad', we=1.0, wv=0.05, wdu=0.1, wu=0.0)),
    'inc_abs': dict(mode='inc', rew=dict(type='abs', we=1.0, wv=0.05, wdu=0.05, wu=0.0)),
    'inc_gauss': dict(mode='inc', rew=dict(type='gauss', sig=3.0, we=0.5, wv=0.05, wdu=0.05)),
    'absint_abs': dict(mode='absint', rew=dict(type='abs', we=1.0, wv=0.05, wdu=0.02, wu=0.0)),
    'abs_abs': dict(mode='abs', rew=dict(type='abs', we=1.0, wv=0.05, wdu=0.02, wu=0.0)),
}

def get_cfg(name, **over):
    c = dict(BASE); c.update(CFGS[name.split('+')[0]])
    for tag in name.split('+')[1:]:
        if tag == 'dr':
            c['dr'] = dict(rel=0.15, dz=1.5, asym=0.2, curv=0.4, tm=0.2, tc=5e-4, pdelay=0.3)
        if tag == 'hard':
            c['tgt'] = 'hard'
        if tag.startswith('ep'):
            c['episodes'] = int(tag[2:])
        if tag.startswith('lr'):
            c['lr'] = float(tag[2:])
        if tag.startswith('lf'):
            c['lfreq'] = int(tag[2:]); c['nmb'] = int(tag[2:])
        if tag.startswith('sig'):
            c['rew'] = dict(c['rew']); c['rew']['sig'] = float(tag[3:])
        if tag == 'h128':
            c['hidden'] = [128, 128]
    c.update(over)
    return c

def evaluate(ctrl, Ts, p):
    out = {}
    for nm, sc in (('track', scenario_track), ('dist', scenario_dist)):
        ref, td = sc(Ts)
        th, w, u = simulate(ctrl, p, ref, td, Ts)
        out[nm] = dict(m=metrics(th, u, ref, Ts), th=th, w=w, u=u, ref=ref, td=td)
    return out

def robustness(ctrl, Ts, pnom, rel=0.02, nmc=100, seed=1):
    keys = ['Jp', 'Dp', 'Ksp', 'Kp']
    rng = np.random.default_rng(seed)
    ref, td = scenario_track(Ts)
    res = []
    for signs in itertools.product([-1, 1], repeat=4):
        p = dict(pnom)
        for k, s in zip(keys, signs):
            p[k] = pnom[k] * (1 + s * rel)
        th, w, u = simulate(ctrl, p, ref, td, Ts)
        res.append(metrics(th, u, ref, Ts))
    for _ in range(nmc):
        p = dict(pnom)
        for k in keys:
            p[k] = pnom[k] * (1 + rng.uniform(-rel, rel))
        th, w, u = simulate(ctrl, p, ref, td, Ts)
        res.append(metrics(th, u, ref, Ts))
    return res

if __name__ == '__main__':
    name = sys.argv[1]; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    cfg = get_cfg(name)
    log = open(f'log_{name}_{seed}.txt', 'w')
    t0 = time.time()
    net, env, R = train_dqn(cfg, seed=seed, log=log)
    print('train time', time.time() - t0, 'best ep', net.best_ep, 'best val IAE', net.best_iae, file=log, flush=True)
    pn = params()
    ctrl = DQNCtrl(net, cfg, env.A, pn['Vmax'])
    ev = evaluate(ctrl, cfg['Ts'], pn)
    print(json.dumps({k: v['m'] for k, v in ev.items()}), file=log, flush=True)
    rb = {}
    for rel in (0.02, 0.10, 0.20):
        rb[rel] = robustness(ctrl, cfg['Ts'], pn, rel=rel, nmc=40)
        iae = [r['IAE'] for r in rb[rel]]; ess = [r['ess'] for r in rb[rel]]
        print(f'rob {rel}: IAE {np.mean(iae):.1f} [{np.min(iae):.1f},{np.max(iae):.1f}] ess {np.mean(ess):.3f} max {np.max(ess):.3f}', file=log, flush=True)
    pdr = params(dzp=1.0, dzn=1.0, rneg=0.85, curv=0.3, tm=0.15, tc=2e-4)
    ev2 = evaluate(ctrl, cfg['Ts'], pdr)
    print('nonlin plant', json.dumps({k: v['m'] for k, v in ev2.items()}), file=log, flush=True)
    pickle.dump(dict(cfg=cfg, P=net.P, R=R, ev=ev, rb=rb, ev2=ev2), open(f'res_{name}_{seed}.pkl', 'wb'))
    print('done', time.time() - t0, file=log, flush=True)
