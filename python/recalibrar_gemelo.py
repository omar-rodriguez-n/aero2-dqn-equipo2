import os, sys, json, math, glob, shutil, datetime
import numpy as np
from scipy.io import loadmat, savemat
from scipy.optimize import least_squares
from scipy.signal import savgol_filter
import aero2_gemelo as g

D = 180 / math.pi
TS = 0.01
JSON_SENALES = os.path.join(g.RAIZ, 'config', 'senales_identificacion.json')
RESPALDO = os.path.join(g.RAIZ, 'config', 'gemelo_aero2_documentacion.json')


def cargar(carpeta, prefijo):
    L = []
    for f in sorted(glob.glob(os.path.join(carpeta, prefijo + '_*.mat'))):
        c = loadmat(f, squeeze_me=True, struct_as_record=False)['c']
        t0 = np.asarray(c.t, float); t = np.arange(t0[0], t0[-1] + 1e-9, TS)
        u = np.asarray(c.u, float)[np.clip(np.searchsorted(t0, t + 1e-9, side='right') - 1, 0, len(t0) - 1)]
        d = dict(nombre=os.path.basename(f), t=t - t[0], th=np.interp(t, t0, np.asarray(c.theta, float)), u=u)
        paro = np.asarray(getattr(c, 'paro', np.zeros_like(t0)), float)
        k = np.where(paro > 0.5)[0]
        if len(k):
            n = int(np.searchsorted(t, t0[k[0]])) - 20
            print(f'  {d["nombre"]}: paro en t = {t0[k[0]] - t0[0]:.1f} s; se usa solo lo anterior')
            d = {a: (b[:n] if isinstance(b, np.ndarray) else b) for a, b in d.items()}
        if len(d['t']) > 200:
            L.append(d)
    return L


def suavizar(th):
    return savgol_filter(th, 31, 2), savgol_filter(th, 31, 2, deriv=1, delta=TS)


def tramos_constantes(u):
    c = np.r_[0, np.where(np.diff(u) != 0)[0] + 1, len(u)]
    return [(a, b) for a, b in zip(c[:-1], c[1:])]


def ventanas_libres(runs, largo=7.0):
    V = []
    n = int(largo / TS)
    for d in runs:
        ths, ws = suavizar(d['th'])
        for a, b in tramos_constantes(d['u']):
            if d['u'][a] != 0:
                continue
            k = a + (150 if a > 0 else 0)
            while k + n <= b:
                y = d['th'][k:k + n + 1] if k + n < len(d['th']) else None
                if y is not None and len(y) == n + 1 and np.ptp(y) > 1.5 / D and np.max(np.abs(y)) < 48 / D:
                    V.append(dict(y=y, x0=(ths[k], ws[k], 0.0, 0.0), origen=d['nombre']))
                k += n
    return V


def ajustar_libre(V, p):
    Y = np.array([v['y'] for v in V]); X0 = np.array([v['x0'] for v in V]); U = np.zeros((len(V), Y.shape[1] - 1))
    def res(z, sel):
        q = dict(p, Ksp=z[0], Dp=z[1], tc=z[2], th0=z[3])
        return (g.simular_lote(U[sel], X0[sel], q, TS) - Y[sel]).ravel()
    sel = np.ones(len(V), bool)
    z = np.array([p['Ksp'], p['Dp'], p['tc'], 0.0])
    for _ in range(2):
        s = least_squares(res, z, args=(sel,), bounds=([0.004, 1e-5, 0.0, -0.15], [0.09, 0.03, 3e-3, 0.15]), x_scale=[0.02, 1e-3, 1e-4, 0.01], loss='soft_l1', f_scale=0.5 / D)
        z = s.x
        rms = np.sqrt(np.mean((g.simular_lote(U, X0, dict(p, Ksp=z[0], Dp=z[1], tc=z[2], th0=z[3]), TS) - Y) ** 2, 1))
        sel = rms <= max(3 * np.median(rms), 0.3 / D)
    q = dict(p, Ksp=z[0], Dp=z[1], tc=z[2], th0=z[3])
    return q, dict(Y=Y, S=g.simular_lote(U, X0, q, TS), sel=sel, rms=rms)


def puntos_estaticos(runs, p):
    Tn = 2 * math.pi / math.sqrt(p['Ksp'] / p['Jp'])
    P = []
    for d in runs:
        for a, b in tramos_constantes(d['u']):
            L = (b - a) * TS
            if L < 4.5 or b <= a:
                continue
            nper = max(1, min(2, math.floor((L - 1) / Tn))) if L > Tn + 1 else 0
            nv = int(min(round(nper * Tn / TS), (b - a) - 100)) if nper else int((b - a) - 150)
            th = float(np.mean(d['th'][b - nv:b]))
            if abs(th) < 47 / D:
                P.append((d['u'][a], th, 1.0 if nper else 0.4))
    return np.array(P)


def ajustar_mapa(P, p):
    u, th, w = P[:, 0], P[:, 1], P[:, 2]
    obj = np.sin(th - p['th0'])
    solo_ganancia = len(np.unique(np.abs(u[u != 0]))) < 3
    def modelo(z):
        q = dict(p, g0=z[0], g1=z[0] if solo_ganancia else z[1], Vd=p['Vd'] if solo_ganancia else z[2])
        return q, np.array([g.par_estatico(x, q) for x in u]) / p['Ksp']
    def res(z):
        return np.r_[(modelo(z)[1] - obj) * w, 0.02 * (z[2] - p['Vd'])]
    s = least_squares(res, [p['g0'], p['g1'], p['Vd']], bounds=([0.2, 0.2, 0.0], [4.0, 4.0, 2.5]))
    q, y = modelo(s.x)
    r = q['rinv']
    if min(q['g0'], q['g1']) < 0.25:
        Gp, Gn = q['g0'] + r * q['g1'], r * q['g0'] + q['g1']
        r = min(0.98, 0.95 * min(Gp / Gn, Gn / Gp))
        q.update(rinv=r, g0=(Gp - r * Gn) / (1 - r * r), g1=(Gn - r * Gp) / (1 - r * r))
    return q, dict(u=u, obj=obj * p['Ksp'], mod=np.array([g.par_estatico(x, q) for x in u]))


def ventanas_dinamicas(runs, p, antes=0.3, largo=4.0):
    V = []
    na, n = int(antes / TS), int(largo / TS)
    for d in runs:
        ths, ws = suavizar(d['th'])
        T = tramos_constantes(d['u'])
        for (a, b), (a2, b2) in zip(T[:-1], T[1:]):
            k = a2 - na
            if (b - a) * TS < 1.2 or k < 0 or k + n + 1 > len(d['th']) or np.max(np.abs(d['th'][k:k + n + 1])) > 48 / D:
                continue
            up = d['u'][a]
            V.append(dict(y=d['th'][k:k + n + 1], u=d['u'][k:k + n], x0=(ths[k], ws[k], g.rotor_ss(up, p), g.rotor_ss(-up, p)), up=up, origen=d['nombre']))
    return V


def retrasar(U, td):
    k = td / TS
    i = int(math.floor(k)); f = k - i; n = U.shape[1]
    A = np.concatenate([np.repeat(U[:, :1], i, 1), U], 1)[:, :n]
    B = np.concatenate([np.repeat(U[:, :1], i + 1, 1), U], 1)[:, :n]
    return (1 - f) * A + f * B


def ajustar_dinamica(V, p):
    Y = np.array([v['y'] for v in V]); U = np.array([v['u'] for v in V])
    def planta(z):
        return dict(p, Jeq=p['Jeq'] * z[0], ka=z[2], g0=p['g0'] * z[3], g1=p['g1'] * z[3])
    def sim(z):
        q = planta(z)
        X0 = np.array([(v['x0'][0], v['x0'][1], g.rotor_ss(v['up'], q), g.rotor_ss(-v['up'], q)) for v in V])
        return g.simular_lote(retrasar(U, z[1]), X0, q, TS)
    s = least_squares(lambda z: (sim(z) - Y).ravel(), [1.0, 0.01, p['ka'], 1.0], bounds=([0.4, 0.0, 0.0, 0.7], [3.0, 0.09, 6e-5, 1.4]), x_scale=[0.3, 0.01, 5e-6, 0.1], loss='soft_l1', f_scale=1.0 / D)
    q = planta(s.x); q['retardo'] = float(s.x[1])
    return q, dict(Y=Y, S=sim(s.x), U=U)


def ruido(runs):
    pr = []
    for d in runs:
        k = np.where(d['u'] != 0)[0]
        n = k[0] if len(k) else len(d['u'])
        y = d['th'][:n]
        if n > 150 and np.ptp(savgol_filter(y, 51, 1)) < 0.25 / D:
            pr.append(float(np.mean(np.abs(y - np.median(y)) > 0.5 * 2 * math.pi / 2880)))
    return float(np.mean(pr)) if pr else None


def fit(y, s):
    return 100 * (1 - np.linalg.norm(y - s) / max(np.linalg.norm(y - np.mean(y)), 1e-9))


def validar(runs, p):
    R = []
    for d in runs:
        ths, ws = suavizar(d['th'])
        q = dict(p, th0=0.0)
        Ud = retrasar(d['u'][None, :], p['retardo'])
        s = g.simular_lote(Ud, np.array([[ths[0], ws[0], g.rotor_ss(d['u'][0], q), g.rotor_ss(-d['u'][0], q)]]), q, TS)[0][:len(d['th'])]
        n = int(5 / TS); F = []
        for k in range(0, len(d['th']) - n, n):
            if np.ptp(d['th'][k:k + n]) > 1 / D:
                sv = g.simular_lote(Ud[:, k:k + n], np.array([[ths[k], ws[k], g.rotor_ss(Ud[0, k], q), g.rotor_ss(-Ud[0, k], q)]]), q, TS)[0]
                F.append(fit(d['th'][k:k + n + 1][:len(sv)], sv[:len(d['th'][k:k + n + 1])]))
        R.append(dict(nombre=d['nombre'], t=d['t'], y=d['th'], s=s, u=d['u'], fit=fit(d['th'], s), fit5=float(np.mean(F)) if F else float('nan')))
    return R


def escribir_config(p, pdoc, cdoc, ident, archivo, nota):
    c = json.loads(json.dumps(cdoc))
    for k in ident:
        c['nominal'][k] = float(f'{p[k]:.5g}')
        c['detalle'][k]['certeza'] = 'alta'
        c['detalle'][k]['fuente'] = f'Identificado con datos del Aero real ({nota}). Valor de la documentacion: {pdoc[k]:.4g}'
    c['nominal']['th0'] = 0.0
    n = c['nominal']
    rel = lambda a: dict(tipo='rel', lo=1 - a, hi=1 + a)
    nuevos = dict(Ksp=rel(0.12), Dp=dict(tipo='log', lo=n['Dp'] / 1.6, hi=n['Dp'] * 1.6), tc=dict(tipo='abs', lo=0.0, hi=2 * n['tc'] + 5e-5), g0=rel(0.12), g1=rel(0.12),
                  Vd=dict(tipo='abs', lo=max(n['Vd'] - 0.3, 0.0), hi=n['Vd'] + 0.3), Jeq=rel(0.15), retardo=dict(tipo='abs', lo=max(n['retardo'] - 0.01, 0.0), hi=n['retardo'] + 0.02),
                  ka=dict(tipo='abs', lo=n['ka'] / 2, hi=2 * n['ka'] + 2e-6), pruido=dict(tipo='abs', lo=0.0, hi=2 * n['pruido'] + 0.02))
    for k in ident:
        if k in nuevos:
            c['dr'][k] = nuevos[k]
    if 'g0' in ident:
        c['nominal']['rinv'] = float(f'{p["rinv"]:.4g}')
        c['dr']['rinv'] = dict(tipo='abs', lo=max(n['rinv'] - 0.03, 0.2), hi=min(n['rinv'] + 0.03, 1.0))
        c['dr']['rho'] = dict(tipo='abs', lo=n['rho'] - 0.01, hi=n['rho'] + 0.01)
    c['version'] = datetime.date.today().isoformat()
    c['estado'] = f'calibrado con datos del Aero real: {nota}'
    json.dump(c, open(archivo, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    return c


def figuras(pre, p, pdoc, L, M, Dn, R, Rdoc):
    import evaluar_gemelo as ev
    plt = ev.plt; C = ev.COL
    if L:
        k = [i for i in np.argsort(-np.ptp(L['Y'], 1)) if L['sel'][i]][:4]
        fig, ax = plt.subplots(len(k), 1, figsize=(9.5, 2.3 * len(k)), squeeze=False)
        for a, i in zip(ax[:, 0], k):
            t = np.arange(L['Y'].shape[1]) * TS
            a.plot(t, L['Y'][i] * D, color=C['medido'], lw=1.6, label='medido'); a.plot(t, L['S'][i] * D, color=C['dqn'], lw=1.3, ls='--', label='gemelo calibrado')
            a.set_ylabel('θ [deg]'); a.legend(fontsize=8, loc='upper right')
        ax[0, 0].set_title(f'Oscilacion libre: K_sp = {p["Ksp"]:.4f} N m/rad, D_p = {p["Dp"]:.5f} N m s/rad, τ_c = {p["tc"]:.1e} N m'); ax[-1, 0].set_xlabel('t [s]')
        ev.guardar(fig, pre + 'gemelo_recal_libre.png')
    if M:
        fig, ax = plt.subplots(figsize=(8.5, 4.8))
        uu = np.linspace(-max(np.max(np.abs(M['u'])) * 1.15, 4), max(np.max(np.abs(M['u'])) * 1.15, 4), 300)
        ax.plot(M['u'], 1e3 * M['obj'], 'o', color=C['medido'], ms=5, label='medido (K_sp sin θ)')
        ax.plot(uu, [1e3 * g.par_estatico(x, p) for x in uu], color=C['dqn'], lw=2, label='gemelo calibrado')
        ax.plot(uu, [1e3 * g.par_estatico(x, pdoc) for x in uu], color=C['rei'], lw=1.2, ls='--', label='gemelo de la documentacion')
        ax.set_xlabel('u [V]'); ax.set_ylabel('par de los rotores [mN m]'); ax.legend(fontsize=8)
        ax.set_title(f'Mapa estatico: g0 = {p["g0"]:.2f}, g1 = {p["g1"]:.2f}, V_d = {p["Vd"]:.2f} V')
        ev.guardar(fig, pre + 'gemelo_recal_mapa.png')
    if Dn:
        k = np.argsort(-np.ptp(Dn['Y'], 1))[:6]
        fig, ax = plt.subplots(2, 3, figsize=(12, 5.6))
        for a, i in zip(ax.ravel(), k):
            t = np.arange(Dn['Y'].shape[1]) * TS
            a.plot(t, Dn['Y'][i] * D, color=C['medido'], lw=1.6, label='medido'); a.plot(t, Dn['S'][i] * D, color=C['dqn'], lw=1.3, ls='--', label='gemelo')
            b = a.twinx(); b.step(t[:-1], Dn['U'][i], where='post', color=C['rei'], lw=0.8, alpha=0.7); b.tick_params(colors=C['texto'], labelsize=7)
            a.set_xlabel('t [s]'); a.set_ylabel('θ [deg]')
        ax[0, 0].legend(fontsize=7)
        fig.suptitle(f'Ventanas dinamicas: J_eq = {p["Jeq"]:.2e} kg m², retardo = {1e3 * p["retardo"]:.0f} ms, k_a = {p["ka"]:.1e}', color=C['texto'])
        ev.guardar(fig, pre + 'gemelo_recal_dinamica.png')
    if R:
        r, r0 = R[0], Rdoc[0]
        fig, ax = plt.subplots(2, 1, figsize=(10, 6), sharex=True, gridspec_kw=dict(height_ratios=[2, 1]))
        ax[0].plot(r['t'], r['y'] * D, color=C['medido'], lw=1.6, label='Aero real')
        ax[0].plot(r['t'], r['s'] * D, color=C['dqn'], lw=1.3, label=f'gemelo calibrado (FIT {r["fit"]:.1f} %, ventanas de 5 s {r["fit5"]:.1f} %)')
        ax[0].plot(r0['t'], r0['s'] * D, color=C['rei'], lw=1, ls='--', label=f'gemelo de la documentacion (FIT {r0["fit"]:.1f} %)')
        ax[0].set_ylabel('θ [deg]'); ax[0].legend(fontsize=8); ax[0].set_title(f'Validacion cruzada en lazo abierto con {r["nombre"]}')
        ax[1].step(r['t'], r['u'], where='post', color=C['rei'], lw=1); ax[1].set_ylabel('u [V]'); ax[1].set_xlabel('t [s]')
        ev.guardar(fig, pre + 'gemelo_recal_validacion.png')


def recalibrar(carpeta, salida=None, escribir=True, verdad=None, pre=''):
    pdoc, cdoc = g.cargar_config(RESPALDO if os.path.exists(RESPALDO) else None)
    p = dict(pdoc); ident = []
    print(f'Recalibrando el gemelo con los datos de {carpeta}')
    E = {k: cargar(carpeta, k) for k in ('P1', 'P2', 'E1', 'E2', 'E3', 'E4', 'R0')}
    print('Archivos: ' + ', '.join(f'{k}: {len(v)}' for k, v in E.items()))
    L = M = Dn = None; R = Rdoc = []
    V = ventanas_libres(E['E1'] + E['E4'] + E['P1'] + E['E2'])
    if len(V) >= 2:
        p, L = ajustar_libre(V, p); ident += ['Ksp', 'Dp', 'tc']
        print(f'Oscilacion libre: {int(L["sel"].sum())} de {len(V)} ventanas utiles; error RMS {np.median(L["rms"][L["sel"]]) * D:.2f} deg')
    else:
        print('Sin oscilacion libre util: Ksp, Dp y tc quedan con los valores de la documentacion')
    P = puntos_estaticos(E['E2'] + E['P2'], p)
    if len(P) >= 2 and np.any(P[:, 0] > 0) and np.any(P[:, 0] < 0):
        p, M = ajustar_mapa(P, dict(p, th0=p['th0'] if E['E2'] else 0.0)); ident += ['g0', 'g1', 'Vd']
        print(f'Mapa estatico: {len(P)} niveles entre {P[:, 0].min():.1f} y {P[:, 0].max():.1f} V; error RMS {np.sqrt(np.mean((M["mod"] - M["obj"]) ** 2)) * 1e3:.2f} mN m')
    else:
        print('Sin niveles estaticos en ambos sentidos: el empuje queda con los valores de la documentacion')
    V = ventanas_dinamicas(E['E3'] + E['E1'] + E['E2'], p)
    if len(V) >= 6:
        th0 = p['th0']
        p, Dn = ajustar_dinamica(V, p); ident += ['Jeq', 'retardo', 'ka']
        print(f'Dinamica: {len(V)} ventanas; error RMS {np.sqrt(np.mean((Dn["S"] - Dn["Y"]) ** 2)) * D:.2f} deg')
    else:
        print('Sin ventanas dinamicas suficientes: Jeq, retardo y ka quedan con los valores de la documentacion')
    pr = ruido(E['R0'] + E['E1'] + E['E3'] + E['P2'])
    if pr is not None:
        p['pruido'] = pr; ident += ['pruido']
    th0 = p['th0']; p['th0'] = 0.0
    val = E['E4'] or E['E3']
    if val:
        R = validar(val, p); Rdoc = validar(val, pdoc)
        for a, b in zip(R, Rdoc):
            print(f'Validacion con {a["nombre"]}: FIT libre {a["fit"]:.1f} % (documentacion {b["fit"]:.1f} %), ventanas de 5 s {a["fit5"]:.1f} % (documentacion {b["fit5"]:.1f} %)')
    filas = []
    print(f'\n{"Parametro":10s} {"documentacion":>14s} {"identificado":>14s} {"cambio":>9s}' + (f' {"verdad":>12s} {"error":>8s}' if verdad else ''))
    for k in ('Ksp', 'Dp', 'tc', 'g0', 'g1', 'rinv', 'Vd', 'Jeq', 'retardo', 'ka', 'pruido'):
        fila = [k, f'{pdoc[k]:.4g}', f'{p[k]:.4g}' if k in ident or k == 'rinv' else 'sin datos', f'{100 * (p[k] / pdoc[k] - 1):+.0f} %' if pdoc[k] and k in ident else '-']
        txt = f'{k:10s} {pdoc[k]:14.5g} {p[k]:14.5g} {fila[3]:>9s}'
        if verdad:
            txt += f' {verdad[k]:12.5g} {(100 * (p[k] / verdad[k] - 1) if verdad[k] else float("nan")):+7.1f}%'
            fila += [f'{verdad[k]:.4g}']
        filas.append(fila); print(txt)
    Gi = (p['g0'] + p['rinv'] * p['g1'], p['rinv'] * p['g0'] + p['g1'])
    print(f'Empuje total relativo a la documentacion: {Gi[0] / (1 + pdoc["rinv"]):.2f} con u > 0 y {Gi[1] / (1 + pdoc["rinv"]):.2f} con u < 0; desfase del cero del encoder en estas corridas: {th0 * D:+.2f} deg')
    if verdad:
        Gv = (verdad['g0'] + verdad['rinv'] * verdad['g1'], verdad['rinv'] * verdad['g0'] + verdad['g1'])
        print(f'Empuje total: error {100 * (Gi[0] / Gv[0] - 1):+.1f} % con u > 0 y {100 * (Gi[1] / Gv[1] - 1):+.1f} % con u < 0')
    try:
        import evaluar_gemelo as ev
        figuras(pre, p, pdoc, L, M, Dn, R, Rdoc)
        ev.tabla_md(pre + 'gemelo_recalibracion.md', ['Parametro', 'Documentacion', 'Identificado', 'Cambio'] + (['Verdad del ensayo'] if verdad else []),
                    filas + ([['FIT libre en validacion [%]', f'{Rdoc[0]["fit"]:.1f}', f'{R[0]["fit"]:.1f}', '-'] + ([''] if verdad else []),
                              ['FIT en ventanas de 5 s [%]', f'{Rdoc[0]["fit5"]:.1f}', f'{R[0]["fit5"]:.1f}', '-'] + ([''] if verdad else [])] if R else []))
    except Exception as e:
        print('Figuras omitidas:', e)
    if escribir and ident:
        salida = salida or g.CONFIG
        if salida == g.CONFIG and not os.path.exists(RESPALDO):
            shutil.copyfile(g.CONFIG, RESPALDO)
        nota = f'{datetime.date.today().isoformat()}, ' + ', '.join(sorted(d['nombre'] for v in E.values() for d in v))
        escribir_config(p, pdoc, cdoc, ident, salida, nota)
        print(f'\nConfiguracion escrita en {salida}. Reentrena con: python python/aero2_gemelo.py entrenar gemelo_15V 1 2 3')
    return p, ident, R


def senal(S, nombre, k):
    c = np.atleast_2d(np.array(S[nombre]['cambios'], float)); N = int(round(S[nombre]['T'] / TS))
    t = np.arange(N + 1) * TS
    u = c[np.searchsorted(c[:, 0], t + 1e-9, side='right') - 1, 1]
    if nombre.startswith('E'):
        u = np.sign(u) * np.minimum(np.round(np.abs(u) * k * 10) / 10, 14)
    return t, u


def escala_recomendada(th3, pn, umax=3.0):
    s3 = max(math.sin(th3), math.sin(0.3 / D)); w3 = g.rotor_ss(umax, pn); k = 0.5
    for kk in np.arange(0.5, 1.6001, 0.01):
        if math.asin(min(1, s3 * (g.rotor_ss(8 * kk, pn) / w3) ** 2)) * D <= 28 and 2 * math.asin(min(1, s3 * (g.rotor_ss(5 * kk, pn) / w3) ** 2)) * D <= 40:
            k = kk
    return round(float(k), 2)


def experimento(t, u, q, rng, Vsat=15.0, x0=(0.0, 0.0, 0.0, 0.0), td=None, guia=None):
    C = g.constantes(q); nd = int(round(q['retardo'] / 0.002)); x = x0; kn = g.coef_ruido(q, TS); n = (0.0, 0.0)
    th = np.zeros(len(t)); ua = np.zeros(len(t)); paro = np.zeros(len(t)); parado = False
    cola = [0.0] * (nd + 1)
    for i in range(len(t)):
        m = round(x[0] / q['q']) * q['q'] + (q['q'] * (1 if rng.random() < 0.5 else -1) if rng.random() < q['pruido'] else 0.0)
        parado = parado or abs(m) > 50 / D
        v = 0.0 if parado else min(max(u[i], -Vsat), Vsat)
        th[i] = m; ua[i] = v; paro[i] = float(parado)
        n, tn = g.ruido_empuje(n, x, C, kn, rng)
        for j in range(5):
            cola.append(v); va = cola.pop(0)
            if guia is not None and guia[i] is not None:
                x = (guia[i], 0.0, 0.0, 0.0)
            else:
                x = g.rk4(x, va, tn + (0.0 if td is None else td[i]), C, 0.002)
    return dict(t=t.reshape(-1, 1), theta=th.reshape(-1, 1), u=ua.reshape(-1, 1), paro=paro.reshape(-1, 1), fecha='sintetico')


def generar_sinteticos(carpeta, semilla=7):
    pn, _ = g.cargar_config(RESPALDO if os.path.exists(RESPALDO) else None)
    S = json.load(open(JSON_SENALES))
    rng = np.random.default_rng(semilla)
    v = dict(pn, Ksp=0.0215, Dp=0.0009, tc=1.2e-4, th0=0.0, g0=1.1, g1=0.92, rinv=0.62, Vd=0.6, Jeq=7.2e-5, retardo=0.012, ka=1.1e-5, pruido=0.03, kq=pn['kq'] * 1.06, sigF=0.04)
    os.makedirs(carpeta, exist_ok=True)
    for f in glob.glob(os.path.join(carpeta, '*.mat')):
        os.remove(f)
    t = np.arange(0, 40 + 1e-9, TS)
    guia = [None] * len(t); td = np.zeros(len(t))
    for i, ti in enumerate(t):
        if 3 <= ti < 8:
            guia[i] = 18 / D * min((ti - 3) / 3, 1.0)
        if ti >= 34:
            td[i] = 0.03
    savemat(os.path.join(carpeta, 'P1_sint.mat'), dict(c=experimento(t, np.zeros(len(t)), v, rng, guia=guia, td=td)))
    savemat(os.path.join(carpeta, 'R0_sint.mat'), dict(c=experimento(np.arange(0, 30, TS), np.zeros(3000), v, rng)))
    t, u = senal(S, 'P2', 1)
    c = experimento(t, u, v, rng)
    savemat(os.path.join(carpeta, 'P2_sint.mat'), dict(c=c))
    m = (u >= 3 - 1e-6) & (t >= t[np.argmax(u >= 3 - 1e-6)] + 1)
    k = escala_recomendada(abs(float(np.mean(c['theta'][m]))), pn)
    for e in ('E1', 'E2', 'E3', 'E4'):
        t, u = senal(S, e, k)
        c = experimento(t, u, v, rng)
        savemat(os.path.join(carpeta, f'{e}_sint.mat'), dict(c=c))
        print(f'  {e}: {t[-1]:.0f} s, |theta| max {np.max(np.abs(c["theta"])) * D:.1f} deg, paro {"si" if c["paro"].any() else "no"}')
    json.dump({a: b for a, b in v.items() if isinstance(b, float)}, open(os.path.join(carpeta, 'verdad.json'), 'w'), indent=1)
    print(f'Datos sinteticos en {carpeta} (escala k = {k})')
    return v


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'ensayo':
        carpeta = os.path.join(g.RAIZ, 'datos', 'sinteticos_gemelo')
        v = generar_sinteticos(carpeta)
        recalibrar(carpeta, salida=os.path.join(g.RAIZ, 'config', 'gemelo_aero2_ensayo.json'), verdad=v, pre='ensayo_')
    else:
        recalibrar(a[0] if a else os.path.join(g.RAIZ, 'datos'), escribir='--sin-escribir' not in a)
