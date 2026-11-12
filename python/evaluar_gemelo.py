import os, sys, json, math, shutil, itertools, datetime
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.io import loadmat
import aero2_dqn as base
import aero2_gemelo as g

RES = os.path.join(g.RAIZ, 'resultados')
IMG = os.path.join(g.RAIZ, 'assets', 'img')
TAB = os.path.join(g.RAIZ, '_includes', 'tablas')
D = 180 / math.pi
COL = dict(fondo='#0b0d1f', ejes='#11142e', texto='#dbdef5', rejilla='#61669e', dqn='#9e85ff', dr='#ff73c7', rei='#54d1ff', ref='#f2f2ff',
           medido='#facc59', extra='#73f2a6', extra2='#ff9e66', extra3='#8c9eff')


def estilo(fig):
    fig.patch.set_facecolor(COL['fondo'])
    for ax in fig.axes:
        ax.set_facecolor(COL['ejes'])
        ax.tick_params(colors=COL['texto'], labelsize=9)
        for s in ax.spines.values():
            s.set_color(COL['rejilla'])
        ax.grid(True, color=COL['rejilla'], alpha=0.35, linewidth=0.6)
        ax.xaxis.label.set_color(COL['texto']); ax.yaxis.label.set_color(COL['texto']); ax.title.set_color(COL['texto'])
        lg = ax.get_legend()
        if lg:
            lg.get_frame().set_facecolor(COL['ejes']); lg.get_frame().set_edgecolor(COL['rejilla'])
            for t in lg.get_texts():
                t.set_color(COL['texto'])


def guardar(fig, nombre):
    estilo(fig)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, nombre), dpi=130, facecolor=fig.get_facecolor())
    plt.close(fig)


def tabla_md(nombre, enc, filas):
    with open(os.path.join(TAB, nombre), 'w', encoding='utf-8') as f:
        f.write('| ' + ' | '.join(enc) + ' |\n|' + ' --- |' * len(enc) + '\n')
        for fila in filas:
            f.write('| ' + ' | '.join(str(x) for x in fila) + ' |\n')
        f.write(f'\n<small>Generada automaticamente el {datetime.datetime.now():%Y-%m-%d %H:%M}</small>\n')


def metricas(th, u, esc, Ts):
    ref = esc['ref']; n = len(th); e = ref[:n] - th
    m = dict(IAE=float(np.sum(np.abs(e)) * Ts * D), TV=float(np.sum(np.abs(np.diff(u)))), energia=float(np.sum(u ** 2) * Ts), umax=float(np.max(np.abs(u))))
    M = round(2 / Ts)
    cam = np.where(np.abs(np.diff(ref)) > 1e-9)[0]
    ss = []
    for f in list(cam) + [len(ref) - 1]:
        i1 = min(f, n - 1)
        ss.append(np.mean(np.abs(e[max(i1 - M, 0):i1])) * D)
    m['ess'] = float(np.mean(ss)); m['essmax'] = float(np.max(ss))
    pert = (esc['td'][:n] != 0) | (esc['dv'][:n] != 0)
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
        y = th[k0:k1]
        Mp.append(100 * max(0.0, float(np.max((y - ref[k0]) * np.sign(paso)))) / abs(paso))
        fuera = np.where(np.abs(y - ref[k0]) > max(0.05 * abs(paso), 0.5 / D))[0]
        ts.append((fuera[-1] + 1 if len(fuera) else 0) * Ts)
    m['Mp'] = float(max(Mp)) if Mp else 0.0
    m['ts'] = float(np.mean(ts)) if ts else 0.0
    if pert.any():
        act = np.convolve(pert.astype(float), np.ones(round(3 / Ts)))[:n] > 0
        m['dmax'] = float(np.max(np.abs(e[act])) * D)
    else:
        m['dmax'] = 0.0
    m['completo'] = bool(n == len(ref))
    return m


def contexto():
    d = g.cargar_entrenamiento('gemelo_15V')
    return d['pnom'], d['escenarios'], d['cfg']


def agente(nombre):
    return g.cargar_pol(os.path.join(RES, f'agente_{nombre}.mat'))


def seleccionar(nombre, semillas=(1, 2, 3)):
    mejor = None
    for s in semillas:
        f = os.path.join(RES, f'agente_{nombre}_s{s}.mat')
        if os.path.exists(f):
            J = float(loadmat(f, squeeze_me=True)['Jval'])
            print(f'  {nombre} s{s}: J_val {J:.1f}')
            if mejor is None or J < mejor[0]:
                mejor = (J, f, s)
    shutil.copyfile(mejor[1], os.path.join(RES, f'agente_{nombre}.mat'))
    print(f'Agente principal {nombre}: semilla {mejor[2]}, J_val {mejor[0]:.1f}')
    return mejor


def correr(ctrl, p, esc, Ts=0.05, semilla=0):
    th, u, X = g.simular_lazo(ctrl, p, esc, Ts, semilla=semilla, completo=True)
    m = metricas(th, u, esc, Ts)
    I = np.array([g.corriente(u[k], X[k, 2], X[k, 3], p) for k in range(1, len(u))])
    m['irms'] = float(np.sqrt(np.mean(I ** 2))); m['imax'] = float(np.max(np.abs(I))); m['thmax'] = float(np.max(np.abs(th)) * D)
    return th, u, X, m


def lista_controladores(p, Vsat, Ts=0.05):
    L = []
    f = os.path.join(RES, f'agente_gemelo_{Vsat:.0f}V.mat')
    if os.path.exists(f):
        L.append((f'DQN gemelo {Vsat:.0f} V', dict(tipo='dqn', pol=g.cargar_pol(f), Vsat=Vsat), COL['dqn']))
    L.append(('RE+I', g.controlador_rei(p, Ts, Vsat), COL['rei']))
    for arch, nom, c in (('agente_propuesto_s1.mat', 'DQN anterior (Cuadro 3)', COL['extra2']), ('agente_propuesto_dr_s2.mat', 'DQN anterior con aleatorizacion', COL['dr'])):
        f = os.path.join(RES, arch)
        if os.path.exists(f):
            L.append((nom, dict(tipo='dqn', pol=g.cargar_pol(f), Vsat=Vsat), c))
    return L


def fmt(m):
    return [f'{m["IAE"]:.1f}', f'{m["ess"]:.2f}', f'{m["Mp"]:.1f}', f'{m["ts"]:.2f}', f'{m["dmax"]:.1f}', f'{m["energia"]:.0f}', f'{m["TV"]:.0f}', f'{m["irms"]:.2f}', 'no' if m['completo'] else 'SI']


def figura_respuestas(S, esc, titulo, archivo, Ts=0.05):
    fig, ax = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True, gridspec_kw=dict(height_ratios=[2, 1]))
    t = np.arange(len(esc['ref'])) * Ts
    ax[0].step(t, esc['ref'] * D, where='post', color=COL['ref'], lw=1.2, ls='--', label='referencia')
    for i, (nom, th, u, col) in reversed(list(enumerate(S))):
        ax[0].plot(t[:len(th)], th * D, color=col, lw=1.9 if i < 2 else 1.0, alpha=1.0 if i < 2 else 0.75, label=nom)
        if i < 2:
            ax[1].step(t[:len(u)], u, where='post', color=col, lw=1.0, alpha=0.9)
    h, l = ax[0].get_legend_handles_labels()
    ax[0].set_ylabel('θ [deg]'); ax[0].set_title(titulo); ax[0].legend(h[::-1], l[::-1], loc='upper center', bbox_to_anchor=(0.5, -0.02), ncol=3, fontsize=8, frameon=True)
    ax[1].set_ylabel(f'u [V] ({S[0][0]} y {S[1][0]})' if len(S) > 1 else 'u [V]'); ax[1].set_xlabel('t [s]')
    guardar(fig, archivo)


def comparar():
    p, E, cfg = contexto()
    Ts = cfg['Ts']
    filas = []
    for Vsat in (15.0, 24.0):
        C = lista_controladores(p, Vsat, Ts)
        for e in ('seguimiento', 'seguimiento_suave', 'perturbacion_par', 'perturbacion_voltaje'):
            S = []
            for nom, c, col in C:
                th, u, X, m = correr(c, p, E[e], Ts)
                filas.append([f'{Vsat:.0f} V', e.replace('_', ' '), nom] + fmt(m))
                S.append((nom, th, u, col))
            figura_respuestas(S, E[e], f'{E[e]["descripcion"]} (gemelo nominal, saturacion {Vsat:.0f} V)', f'gemelo_{e}_{Vsat:.0f}V.png', Ts)
    enc = ['Saturacion', 'Escenario', 'Controlador', 'IAE [deg s]', 'e_ss [deg]', 'Mp [%]', 't_s [s]', 'Desv. max pert. [deg]', 'Esfuerzo [V^2 s]', 'TV [V]', 'Corriente RMS [A]', 'Paro']
    tabla_md('gemelo_metricas.md', enc, filas)
    for f in filas:
        print(' | '.join(f))
    return filas


def robustez_2pct():
    p, E, cfg = contexto()
    Ts = cfg['Ts']; esc = E['seguimiento']
    claves = ('Jp', 'Dp', 'Ksp', 'kf')
    semillas = (0, 1, 2)
    filas = []; datos = {}
    for Vsat in (15.0, 24.0):
        for nom, c, col in lista_controladores(p, Vsat, Ts):
            iae0 = float(np.mean([correr(c, p, esc, Ts, semilla=sm)[3]['IAE'] for sm in semillas]))
            cam = []; ess = []; comp = True
            for v in itertools.product((-0.02, 0.0, 0.02), repeat=4):
                q = dict(p)
                for k, dv in zip(claves, v):
                    q[k] = p[k] * (1 + dv)
                M = [correr(c, q, esc, Ts, semilla=sm)[3] for sm in semillas]
                cam.append(100 * (np.mean([m['IAE'] for m in M]) / iae0 - 1)); ess.append(np.mean([m['essmax'] for m in M])); comp = comp and all(m['completo'] for m in M)
            datos[(Vsat, nom)] = (np.array(cam), col)
            filas.append([f'{Vsat:.0f} V', nom, f'{iae0:.1f}', f'{np.min(cam):+.1f}', f'{np.max(cam):+.1f}', f'{np.mean(np.abs(cam)):.1f}', f'{np.max(ess):.2f}', 'no' if comp else 'SI'])
    tabla_md('gemelo_robustez_2pct.md', ['Saturacion', 'Controlador', 'IAE nominal [deg s]', 'Cambio minimo [%]', 'Cambio maximo [%]', 'Cambio medio abs. [%]', 'e_ss max peor caso [deg]', 'Paro'], filas)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for i, Vsat in enumerate((15.0, 24.0)):
        k = [x for x in datos if x[0] == Vsat]
        bp = ax[i].boxplot([datos[x][0] for x in k], patch_artist=True, widths=0.55, medianprops=dict(color=COL['ref']), whiskerprops=dict(color=COL['texto']), capprops=dict(color=COL['texto']),
                           flierprops=dict(markeredgecolor=COL['texto'], markersize=3))
        for b, x in zip(bp['boxes'], k):
            b.set_facecolor(datos[x][1]); b.set_edgecolor(COL['texto']); b.set_alpha(0.85)
        ax[i].set_xticks(range(1, len(k) + 1)); ax[i].set_xticklabels([x[1].replace(' (', '\n(').replace(' con ', '\ncon ') for x in k], fontsize=8)
        ax[i].set_title(f'±2 % en Jp, Dp, Ksp y empuje (81 casos, promedio de 3 corridas), {Vsat:.0f} V', fontsize=9.5)
    ax[0].set_ylabel('Cambio del IAE [%]')
    guardar(fig, 'gemelo_rob_2pct.png')
    for f in filas:
        print(' | '.join(f))
    return filas


def plantas_prueba(p, n, escala, semilla):
    r = np.random.default_rng(semilla)
    return [g.muestrear(p, dict(activa=True, escala=escala), r) for _ in range(n)]


def robustez_plantas(n=40):
    p, E, cfg = contexto()
    Ts = cfg['Ts']; esc = E['seguimiento_suave']
    filas = []; datos = {}
    for escala, semilla, etiqueta in ((1.0, 777, 'dentro del rango de entrenamiento'), (1.3, 778, 'rango 30 % mas ancho')):
        P = plantas_prueba(p, n, escala, semilla)
        for Vsat in (15.0, 24.0):
            for nom, c, col in lista_controladores(p, Vsat, Ts):
                M = [correr(c, q, esc, Ts, semilla=i)[3] for i, q in enumerate(P)]
                iae = np.array([m['IAE'] for m in M]); ok = np.array([m['completo'] for m in M]); ess = np.array([m['essmax'] for m in M])
                datos[(escala, Vsat, nom)] = (iae, ok, col)
                filas.append([etiqueta, f'{Vsat:.0f} V', nom, f'{np.median(iae[ok]) if ok.any() else float("nan"):.1f}', f'{np.percentile(iae[ok], 90) if ok.any() else float("nan"):.1f}',
                              f'{np.max(iae[ok]) if ok.any() else float("nan"):.1f}', f'{np.median(ess[ok]) if ok.any() else float("nan"):.2f}', f'{int(np.sum(~ok))} de {n}'])
    tabla_md('gemelo_robustez_plantas.md', ['Plantas de prueba', 'Saturacion', 'Controlador', 'IAE mediana [deg s]', 'IAE p90', 'IAE max', 'e_ss max mediana [deg]', 'Paros'], filas)
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.4), sharey='col')
    for r, (escala, etiqueta) in enumerate(((1.0, 'dentro del rango de entrenamiento'), (1.3, 'con rangos 30 % mas anchos'))):
        for i, Vsat in enumerate((15.0, 24.0)):
            k = [x for x in datos if x[1] == Vsat and x[0] == escala]
            tope = max(np.nanmax(datos[x][0][datos[x][1]]) for x in k if datos[x][1].any())
            for j, x in enumerate(k):
                iae, ok, col = datos[x]
                xs = j + 1 + np.random.default_rng(j).uniform(-0.2, 0.2, len(iae))
                ax[r, i].scatter(xs[ok], iae[ok], s=15, color=col, alpha=0.85, edgecolors='none')
                ax[r, i].scatter(xs[~ok], np.full(int(np.sum(~ok)), tope * 1.07), s=30, marker='x', color=COL['medido'])
            ax[r, i].set_xticks(range(1, len(k) + 1))
            ax[r, i].set_xticklabels([x[2].replace(' gemelo', '\ngemelo').replace('DQN anterior con aleatorizacion', 'DQN anterior\ncon aleatorizacion').replace(' (Cuadro 3)', '\n(Cuadro 3)') for x in k], fontsize=8)
            ax[r, i].set_title(f'{n} plantas no vistas {etiqueta}, {Vsat:.0f} V', fontsize=9.5)
        ax[r, 0].set_ylabel('IAE en seguimiento suave [deg s]')
    ax[1, 0].set_xlabel('x amarilla: paro por pasar de 50°')
    guardar(fig, 'gemelo_rob_plantas.png')
    for f in filas:
        print(' | '.join(f))
    return filas


def figura_mapa():
    p, E, cfg = contexto()
    u = np.linspace(-15, 15, 301)
    tau = np.array([g.par_estatico(x, p) for x in u])
    fig, ax = plt.subplots(2, 2, figsize=(11.5, 7.6))
    ax[0, 0].plot(u, 1e3 * tau, color=COL['dqn'], lw=2.2, label='gemelo (empuje ∝ ω², IBERO)')
    p1 = dict(p); p1['rho'] = 1.0
    ax[0, 0].plot(u, [1e3 * g.par_estatico(x, p1) for x in u], color=COL['extra'], lw=1.2, ls=':', label='gemelo a nivel del mar')
    ax[0, 0].plot(u, 1e3 * 2.52e-4 * 19 * p['Dt'] * (1 + p['rinv']) * u, color=COL['rei'], lw=1.2, ls='--', label='Quanser lineal (Kpp, K = 19 rad/s/V)')
    ax[0, 0].plot(u, 1e3 * 0.0011 * u, color=COL['medido'], lw=1.2, ls='-.', label='Cuadro 3 (Kp = 0.0011 N m/V)')
    ax[0, 0].axhline(1e3 * p['Ksp'], color=COL['ref'], lw=0.8, ls=':'); ax[0, 0].axhline(-1e3 * p['Ksp'], color=COL['ref'], lw=0.8, ls=':')
    ax[0, 0].set_xlabel('u [V]'); ax[0, 0].set_ylabel('par de los rotores [mN m]'); ax[0, 0].set_title('Mapa estatico de par (lineas punteadas: par maximo de la gravedad)'); ax[0, 0].legend(fontsize=7.5, loc='upper left')
    s = np.clip(tau / p['Ksp'], -1, 1)
    ax[0, 1].plot(u, np.degrees(np.arcsin(s)), color=COL['dqn'], lw=2.2)
    ax[0, 1].axhspan(-50, 50, color=COL['extra'], alpha=0.07)
    ax[0, 1].set_xlabel('u [V]'); ax[0, 1].set_ylabel('θ de equilibrio [deg]'); ax[0, 1].set_title('Angulo de equilibrio (banda: zona segura de ±50°)'); ax[0, 1].set_xlim(-15, 15)
    Ts = 0.01
    us = np.r_[np.zeros(50), 10 * np.ones(250), np.zeros(200)]
    q = dict(p); q['retardo'] = 0.0
    X = g.simular_abierto(us, q, Ts)
    t = np.arange(len(us) + 1) * Ts
    ax[1, 0].plot(t, X[:, 2], color=COL['dqn'], lw=2, label='gemelo, rotor 0')
    X1 = g.simular_abierto(us, dict(q, rho=1.0), Ts)
    ax[1, 0].plot(t, X1[:, 2], color=COL['extra'], lw=1.2, ls=':', label='gemelo a nivel del mar')
    tq = t[50:300] - 0.5
    ax[1, 0].plot(t[50:300], 190 * (1 - np.exp(-tq / 0.165)), color=COL['rei'], lw=1.2, ls='--', label='Quanser: 19/(0.165 s + 1) × 10 V')
    ax[1, 0].set_xlabel('t [s]'); ax[1, 0].set_ylabel('ω rotor [rad/s]'); ax[1, 0].set_title('Escalon de 10 V en un rotor'); ax[1, 0].legend(fontsize=8)
    Ts = 0.05
    X = g.simular_abierto(np.zeros(1200), dict(p, th0=0.0), Ts, x0=(20 / D, 0, 0, 0))
    t = np.arange(1201) * Ts
    ax[1, 1].plot(t, X[:, 0] * D, color=COL['dqn'], lw=1.6)
    wn = math.sqrt(p['Ksp'] / p['Jp'])
    ax[1, 1].set_xlabel('t [s]'); ax[1, 1].set_ylabel('θ [deg]'); ax[1, 1].set_title(f'Oscilacion libre desde 20°: periodo {2 * math.pi / wn:.1f} s, ζ = {p["Dp"] / (2 * math.sqrt(p["Ksp"] * p["Jp"])):.3f}')
    guardar(fig, 'gemelo_mapa.png')


def figura_entrenamiento():
    fig, ax = plt.subplots(2, 2, figsize=(11.5, 7), sharex=True)
    for j, nombre in enumerate(('gemelo_15V', 'gemelo_24V')):
        for s, col in zip((1, 2, 3), (COL['dqn'], COL['rei'], COL['dr'])):
            f = os.path.join(RES, f'agente_{nombre}_s{s}.mat')
            if not os.path.exists(f):
                continue
            a = loadmat(f, squeeze_me=True, struct_as_record=False)
            ax[0, j].plot(a['curva'].episodio, a['curva'].promedio, color=col, lw=1.6, label=f'semilla {s}')
            T = np.atleast_2d(a['tabla'])
            J = np.where(T[:, 3] > 1e4, np.nan, T[:, 3])
            ax[1, j].semilogy(T[:, 0], J, '-o', color=col, ms=3, lw=1.1)
            k = np.where(T[:, 0] == float(a['pol'].episodio))[0]
            if len(k):
                ax[1, j].semilogy(T[k[0], 0], T[k[0], 3], '*', color=COL['medido'], ms=13)
        ax[0, j].set_title(f'Agente {nombre.replace("_", " ")}: recompensa promedio (25 episodios)', fontsize=10); ax[0, j].legend(fontsize=8)
        ax[1, j].set_title('J_val medio en 11 plantas (estrella: punto elegido; hueco: algun paro)', fontsize=10); ax[1, j].set_xlabel('Episodio')
    ax[0, 0].set_ylabel('Recompensa'); ax[1, 0].set_ylabel('J_val')
    guardar(fig, 'gemelo_entrenamiento.png')


def exportar_verificacion():
    p, E, cfg = contexto()
    Ts = cfg['Ts']
    num = lambda q: {k: float(v) for k, v in q.items() if isinstance(v, (int, float))}
    rng = np.random.default_rng(5)
    u = np.zeros(1600)
    k = 20
    while k < 1500:
        L = int(rng.integers(10, 120))
        u[k:k + L] = rng.uniform(-9, 9) if rng.random() < 0.8 else 0.0
        k += L
    u[1500:] = 0
    abierto = []
    for nom, q in [('nominal', p)] + [(f'planta sorteada {i + 1}', q) for i, q in enumerate(plantas_prueba(p, 2, 1.0, 99))]:
        abierto.append(dict(nombre=nom, p=num(q), u=u.tolist(), X=g.simular_abierto(u, q, Ts).tolist()))
    cerrado = []
    q0 = dict(p, pruido=0.0, sigF=0.0)
    q1 = dict(plantas_prueba(p, 1, 1.0, 98)[0], pruido=0.0, sigF=0.0)
    for Vsat in (15.0, 24.0):
        c = g.controlador_rei(p, Ts, Vsat)
        for nomp, q in (('nominal', q0), ('sorteada', q1)):
            th, uu = g.simular_lazo(c, q, E['seguimiento_suave'], Ts)
            cerrado.append(dict(nombre=f'RE+I {Vsat:.0f} V, planta {nomp}', tipo='rei', escenario='seguimiento_suave', Vsat=Vsat, K=c['K'].tolist(), agente='', p=num(q), th=th.tolist(), u=uu.tolist()))
        arch = f'agente_gemelo_{Vsat:.0f}V.mat'
        if os.path.exists(os.path.join(RES, arch)):
            c = dict(tipo='dqn', pol=g.cargar_pol(os.path.join(RES, arch)), Vsat=Vsat)
            for e in ('seguimiento', 'perturbacion_voltaje'):
                th, uu = g.simular_lazo(c, q0, E[e], Ts)
                for tipo in ('dqn', 'bloque'):
                    cerrado.append(dict(nombre=f'DQN {Vsat:.0f} V ({"simulador" if tipo == "dqn" else "bloque de despliegue"})', tipo=tipo, escenario=e, Vsat=Vsat, K=[], agente=arch, p=num(q0), th=th.tolist(), u=uu.tolist()))
    json.dump(dict(Ts=Ts, abierto=abierto, cerrado=cerrado), open(os.path.join(RES, 'verificacion_gemelo.json'), 'w'))
    print(f'verificacion_gemelo.json: {len(abierto)} casos en lazo abierto y {len(cerrado)} en lazo cerrado')


def figura_verificacion():
    f = os.path.join(RES, 'verificacion_gemelo_matlab.mat')
    v = json.load(open(os.path.join(RES, 'verificacion_gemelo.json')))
    m = loadmat(f, squeeze_me=True)
    c = v['abierto'][0]
    X = np.array(c['X']); Xm = np.atleast_2d(m['vg_X1']); t = np.arange(len(X)) * v['Ts']
    fig, ax = plt.subplots(3, 1, figsize=(10, 7), sharex=True)
    ax[0].plot(t, X[:, 0] * D, color=COL['dqn'], lw=2.4, label='Python'); ax[0].plot(t, Xm[:, 0] * D, color=COL['medido'], lw=1, ls='--', label='MATLAB')
    ax[0].set_ylabel('θ [deg]'); ax[0].legend(fontsize=8)
    ax[0].set_title(f'Gemelo en lazo abierto: diferencia maxima Python contra MATLAB = {np.max(np.abs(X[:, 0] - Xm[:, 0])) * D:.1e} grados')
    ax[1].plot(t, X[:, 2:], lw=2.2); ax[1].plot(t, Xm[:, 2:], color=COL['medido'], lw=1, ls='--'); ax[1].set_ylabel('rotores [rad/s]')
    ax[2].step(t[:-1], c['u'], where='post', color=COL['rei'], lw=1.1); ax[2].set_ylabel('u [V]'); ax[2].set_xlabel('t [s]')
    guardar(fig, 'gemelo_verificacion.png')
    filas = [[n, f'{a:.1e}', f'{b:.1e}'] for n, a, b in zip(np.atleast_1d(m['vg_nombres']), np.atleast_1d(m['vg_dif_theta']), np.atleast_1d(m['vg_dif_u']))]
    tabla_md('gemelo_verificacion.md', ['Caso', 'Diferencia maxima en theta [deg]', 'Diferencia maxima en u [V]'], filas)


def tablas_config():
    p, c = g.cargar_config()
    orden = ['Jp', 'Ksp', 'Dp', 'ka', 'tc', 'Dt', 'Rm', 'kt', 'km', 'Jeq', 'kv', 'kq', 'kf', 'rinv', 'g0', 'g1', 'rho', 'Vd', 'sigF', 'tauF', 'Vmax', 'q', 'retardo', 'pruido', 'th0', 'Ri', 'ki']
    nombres = dict(Jp='Inercia de cabeceo', Ksp='Rigidez por gravedad', Dp='Amortiguamiento viscoso', ka='Amortiguamiento aerodinamico', tc='Friccion de Coulomb del pivote', Dt='Brazo del empuje',
                   Rm='Resistencia del motor', kt='Constante de par', km='Constante contraelectromotriz', Jeq='Inercia de rotor y helice', kv='Arrastre viscoso del rotor', kq='Arrastre cuadratico de la helice',
                   kf='Coeficiente de empuje', rinv='Empuje en reversa / hacia adelante', g0='Factor de empuje del rotor 0', g1='Factor de empuje del rotor 1', rho='Densidad relativa del aire', Vd='Voltaje muerto',
                   sigF='Fluctuacion del empuje', tauF='Correlacion de la fluctuacion', Vmax='Voltaje maximo', q='Resolucion del encoder', retardo='Retardo del lazo', pruido='Ruido del encoder',
                   th0='Desfase del cero del encoder', Ri='Resistencia aparente del sensor de corriente', ki='Constante aparente del sensor de corriente')
    tabla_md('gemelo_parametros.md', ['Parametro', 'Clave', 'Valor', 'Unidad', 'Certeza', 'Fuente'],
             [[nombres[k], f'`{k}`', f'{p[k]:.4g}', c['detalle'][k]['unidad'], c['detalle'][k]['certeza'], c['detalle'][k]['fuente']] for k in orden if k in p])
    filas = []
    for k in orden:
        if k in c['dr']:
            e = c['dr'][k]
            lo, hi = (e['lo'] * p[k], e['hi'] * p[k]) if e['tipo'] == 'rel' else (e['lo'], e['hi'])
            filas.append([nombres[k], f'`{k}`', f'{p[k]:.4g}', f'{lo:.3g} a {hi:.3g}', {'rel': 'uniforme', 'abs': 'uniforme', 'log': 'log-uniforme'}[e['tipo']]])
    tabla_md('gemelo_dr.md', ['Parametro', 'Clave', 'Nominal', 'Rango en el entrenamiento', 'Distribucion'], filas)
    filas = []
    for u in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11):
        a, b2 = g.rotor_ss(u, p), g.rotor_ss(-u, p)
        t = g.par_estatico(u, p); sn = t / p['Ksp']
        filas.append([f'{u}', f'{a:.0f}', f'{1e3 * t:.2f}', f'{math.degrees(math.asin(sn)):.1f}' if abs(sn) <= 1 else 'sin equilibrio', f'{max(g.corriente(u, a, b2, p)[0], 0):.2f}'])
    tabla_md('gemelo_mapa.md', ['u [V]', 'Rotor [rad/s]', 'Par [mN m]', 'Angulo de equilibrio [deg]', 'Corriente por motor [A]'], filas)
    print('Tablas de configuracion escritas; sostener 10/20/30 grados pide %.1f/%.1f/%.1f V' % tuple(g.voltaje_para(x / D, p) for x in (10, 20, 30)))


if __name__ == '__main__':
    modos = dict(seleccionar=lambda: [seleccionar('gemelo_15V'), seleccionar('gemelo_24V')], comparar=comparar, robustez=lambda: [robustez_2pct(), robustez_plantas()],
                 mapa=figura_mapa, entrenamiento=figura_entrenamiento, verificacion=exportar_verificacion, figura_verificacion=figura_verificacion, tablas=tablas_config)
    if len(sys.argv) < 2 or sys.argv[1] not in list(modos) + ['todo']:
        print('Uso: python evaluar_gemelo.py ' + ' | '.join(list(modos) + ['todo']))
        sys.exit(1)
    for m in (['seleccionar', 'tablas', 'mapa', 'entrenamiento', 'comparar', 'robustez', 'verificacion'] if sys.argv[1] == 'todo' else [sys.argv[1]]):
        modos[m]()
