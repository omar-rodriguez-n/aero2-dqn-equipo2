import os, sys, math, itertools, datetime
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.io import loadmat
import aero2_2gdl as m
from evaluar_gemelo import COL, estilo, guardar, tabla_md

D = 180 / math.pi
Ts = 0.05
ROB = ('Jp', 'Ksp', 'Dp', 'Jy0', 'Dy', 'g0', 'g1')


def contexto(config=None):
    d = m.preparar(archivo_cfg=config)
    return d['pnom'], d['cfg']


def controladores(p, cfg, agente=None):
    L = []
    f = agente or os.path.join(m.RES, 'agente_gemelo2.mat')
    if os.path.exists(f):
        pol = m.cargar_pol(f)
        L.append(('DQN', dict(tipo='dqn', pol=pol, Vsat=pol['Vsat']), COL['dqn']))
    L.append(('LQR+I', m.controlador_lqr(p, Ts, float(cfg['Vsat'])), COL['rei']))
    return L


def correr(ctrl, p, esc, semilla=0):
    X, U, Y = m.simular_lazo(ctrl, p, esc, Ts, semilla=semilla, completo=True)
    return X, U, m.metricas(X, U, esc, Ts)


def figura(S, esc, titulo, archivo):
    fig, ax = plt.subplots(4, 1, figsize=(10.5, 9), sharex=True, gridspec_kw=dict(height_ratios=[2, 2, 1, 1]))
    t = np.arange(len(esc['refp'])) * Ts
    ax[0].step(t, esc['refp'] * D, where='post', color=COL['ref'], lw=1.2, ls='--', label='referencia')
    ax[1].step(t, esc['refy'] * D, where='post', color=COL['ref'], lw=1.2, ls='--')
    for nom, X, U, col in S:
        n = len(X)
        ax[0].plot(t[:n], X[:, 0] * D, color=col, lw=1.8, label=nom)
        ax[1].plot(t[:n], X[:, 2] * D, color=col, lw=1.8)
        ax[2].step(t[:n], U[:, 0], where='post', color=col, lw=0.9, alpha=0.9)
        ax[3].step(t[:n], U[:, 1], where='post', color=col, lw=0.9, alpha=0.9)
    if np.any(esc['tdp'] != 0) or np.any(esc['tdy'] != 0):
        for a, td in ((ax[0], esc['tdp']), (ax[1], esc['tdy'])):
            k = np.where(td != 0)[0]
            if len(k):
                a.axvspan(t[k[0]], t[k[-1]], color=COL['medido'], alpha=0.12)
    ax[0].set_ylabel('cabeceo θ [°]'); ax[1].set_ylabel('guiñada ψ [°]'); ax[2].set_ylabel('V0 [V]'); ax[3].set_ylabel('V1 [V]'); ax[3].set_xlabel('t [s]')
    ax[0].set_title(titulo); ax[0].legend(loc='best', fontsize=8, ncol=3)
    guardar(fig, archivo)


def comparar(p, cfg, agente=None, sufijo=''):
    filas = []
    for nombre, titulo in (('seguimiento', 'Escalones en los dos ejes'), ('suave', 'Escalones pequeños'), ('perturbacion', 'Pares de perturbación (franja amarilla)')):
        esc = m.escenario(nombre)
        S = []
        for nom, c, col in controladores(p, cfg, agente):
            X, U, mm = correr(c, p, esc)
            S.append((nom, X, U, col))
            I = np.array([abs(U[k, 0]) for k in range(len(U))])
            filas.append([nombre, nom, f'{mm["IAE_p"]:.1f}', f'{mm["IAE_y"]:.1f}', f'{mm["ess_p"]:.2f}', f'{mm["ess_y"]:.2f}', f'{mm["Mp_p"]:.0f}', f'{mm["Mp_y"]:.0f}',
                          f'{np.sqrt(np.mean(U[:, 0] ** 2)):.1f} / {np.sqrt(np.mean(U[:, 1] ** 2)):.1f}', f'{mm["TV"]:.0f}', 'no' if mm['completo'] else 'SI'])
        figura(S, esc, f'{titulo} (gemelo nominal, ±{cfg["Vsat"]:.0f} V)', f'2gdl_{nombre}{sufijo}.png')
    tabla_md(f'2gdl_metricas{sufijo}.md', ['Escenario', 'Controlador', 'IAE θ [° s]', 'IAE ψ [° s]', 'e_ss θ [°]', 'e_ss ψ [°]', 'Mp θ [%]', 'Mp ψ [%]', 'V RMS V0 / V1 [V]', 'TV [V]', 'Paro'], filas)
    return filas


def robustez(p, cfg, agente=None, n_azar=40):
    esc = m.escenario('seguimiento')
    casos = []
    for k in ROB:
        for s in (-1, 1):
            casos.append({k: 1 + 0.02 * s})
    rng = np.random.default_rng(7)
    for _ in range(n_azar):
        casos.append({k: 1 + 0.02 * (2 * rng.random() - 1) for k in ROB})
    filas = []; datos = {}
    for nom, c, col in controladores(p, cfg, agente):
        J0 = correr(c, p, esc)[2]
        base_iae = J0['IAE_p'] + J0['IAE_y'] / 3
        cam = []; peor = 0.0; paros = 0
        for caso in casos:
            q = dict(p)
            for k, f in caso.items():
                q[k] = p[k] * f
            mm = correr(c, q, esc)[2]
            cam.append(100 * ((mm['IAE_p'] + mm['IAE_y'] / 3) / base_iae - 1))
            peor = max(peor, mm['essmax_p']); paros += not mm['completo']
        cam = np.array(cam); datos[nom] = (cam, col)
        filas.append([nom, f'{J0["IAE_p"]:.1f} / {J0["IAE_y"]:.1f}', f'{cam.min():+.1f}', f'{cam.max():+.1f}', f'{np.mean(np.abs(cam)):.1f}', f'{peor:.2f}', 'SI' if paros else 'no'])
    tabla_md('2gdl_robustez.md', ['Controlador', 'IAE nominal θ / ψ [° s]', 'Cambio mínimo [%]', 'Cambio máximo [%]', 'Cambio medio abs. [%]', 'Peor e_ss θ [°]', 'Paro'], filas)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    nombres = list(datos)
    b = ax.boxplot([datos[n][0] for n in nombres], tick_labels=nombres, patch_artist=True, widths=0.5)
    for caja, n in zip(b['boxes'], nombres):
        caja.set_facecolor(datos[n][1]); caja.set_alpha(0.8); caja.set_edgecolor(COL['ref'])
    for k in ('whiskers', 'caps', 'medians', 'fliers'):
        for e in b[k]:
            e.set_color(COL['ref'])
    ax.set_ylabel('Cambio del IAE combinado [%]'); ax.set_title(f'±2 % en {", ".join(ROB)} ({len(casos)} casos)')
    guardar(fig, '2gdl_robustez.png')
    return filas


def plantas(p, cfg, agente=None, n=30):
    esc = m.escenario('validacion'); rng = np.random.default_rng(99)
    P = [m.muestrear(p, cfg['dr'], rng) for _ in range(n)]
    filas = []; datos = {}
    for nom, c, col in controladores(p, cfg, agente):
        J = []; paros = 0
        for q in P:
            mm = correr(c, q, esc)[2]
            paros += not mm['completo']
            J.append(mm['IAE_p'] + mm['IAE_y'] / 3 if mm['completo'] else np.nan)
        J = np.array(J); datos[nom] = (J, col)
        filas.append([nom, f'{np.nanmedian(J):.1f}', f'{np.nanpercentile(J, 90):.1f}', f'{np.nanmax(J):.1f}', str(paros)])
    tabla_md('2gdl_plantas.md', ['Controlador', 'Mediana', 'Percentil 90', 'Peor caso', 'Paros'], filas)
    return filas


def entrenamiento(nombre='gemelo2', semillas=(1, 2, 3)):
    fig, ax = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    for s, col in zip(semillas, (COL['dqn'], COL['rei'], COL['dr'])):
        f = os.path.join(m.RES, f'agente_{nombre}_s{s}.mat')
        if not os.path.exists(f):
            continue
        a = loadmat(f, squeeze_me=True, struct_as_record=False)
        ax[0].plot(a['curva'].episodio, a['curva'].promedio, color=col, lw=1.5, label=f'semilla {s}')
        T = np.atleast_2d(a['tabla'])
        J = np.where(T[:, 5] > 1e4, np.nan, T[:, 5])
        ax[1].semilogy(T[:, 0], J, '-o', color=col, ms=3, lw=1.0)
        k = np.where(T[:, 0] == float(a['episodio']))[0]
        if len(k):
            ax[1].semilogy(T[k[0], 0], T[k[0], 5], '*', color=COL['medido'], ms=14)
    filas = []
    elegido = loadmat(os.path.join(m.RES, f'agente_{nombre}.mat'), squeeze_me=True) if os.path.exists(os.path.join(m.RES, f'agente_{nombre}.mat')) else None
    for s in semillas:
        f = os.path.join(m.RES, f'agente_{nombre}_s{s}.mat')
        if os.path.exists(f):
            a = loadmat(f, squeeze_me=True)
            usado = elegido is not None and abs(float(elegido['Jval']) - float(a['Jval'])) < 1e-9 and float(elegido['semilla']) == float(a['semilla'])
            filas.append([f'{s}' + (' (entregada)' if usado else ''), f'{float(a["episodio"]):.0f}', f'{float(a["Jval"]):.1f}', f'{float(a["tiempo"]) / 60:.0f} min', f'{float(a["pasos"]) / 1e6:.2f} millones'])
    tabla_md('2gdl_agente.md', ['Semilla', 'Episodio elegido', 'J de validación', 'Tiempo', 'Pasos de experiencia'], filas)
    ax[0].set_ylabel('Recompensa (promedio de 25)'); ax[0].legend(fontsize=8); ax[0].set_title('Entrenamiento del DQN de 2 GDL')
    ax[1].set_ylabel('J de validación'); ax[1].set_xlabel('Episodio'); ax[1].set_title('Examen en la planta nominal y 6 sorteadas (estrella: red elegida)')
    guardar(fig, '2gdl_entrenamiento.png')


NOMBRES = dict(Jp='Inercia de cabeceo [kg m²]', Ksp='Rigidez de cabeceo [N m/rad]', Dp='Amortiguamiento de cabeceo [N m s/rad]', ka='Amortiguamiento aerodinámico [N m s²/rad²]',
               tc='Fricción seca de cabeceo [N m]', th0='Ángulo de equilibrio [rad]', Dt='Brazo de los rotores [m]', Jy0='Inercia de guiñada en θ = 0 [kg m²]',
               Jc='Inercia de los rotores en el brazo [kg m²]', Dy='Amortiguamiento de guiñada [N m s/rad]', tcy='Fricción seca de guiñada [N m]', kay='Amortiguamiento aerodinámico de guiñada',
               kp='Reacción del rotor trasero sobre el cabeceo [–]', ky='Reacción del rotor frontal sobre la guiñada [–]', cg='Coeficiente giroscópico [kg m²]',
               g0='Factor de empuje del rotor frontal [–]', g1='Factor de empuje del rotor trasero [–]', rinv='Empuje en reversa / empuje adelante [–]', rho='Densidad del aire relativa (altitud) [–]',
               Vd='Zona muerta [V]', retardo='Retardo [s]', Rm='Resistencia del motor [Ω]', Jeq='Inercia del rotor [kg m²]', kv='Fricción viscosa del rotor', kq='Arrastre de la hélice',
               pruido='Probabilidad de ruido del encoder [–]', sigF='Fluctuación del empuje [–]')


def tablas_config(config=None):
    import json
    c = json.load(open(config or m.CONFIG, encoding='utf-8'))
    filas = []
    for k in ('Jp', 'Ksp', 'Dp', 'tc', 'Dt', 'Jy0', 'Jc', 'Dy', 'tcy', 'kp', 'ky', 'cg', 'g0', 'g1', 'rinv', 'rho', 'Vd', 'retardo'):
        det = c['detalle'].get(k, c['detalle'].get('rotor') if k in ('rinv', 'Vd') else {})
        filas.append([NOMBRES.get(k, k), f'`{k}`', f'{c["nominal"][k]:.4g}', det.get('fuente', 'Gemelo de 1 GDL (mediciones de otro Aero 2)'), det.get('certeza', 'media')])
    tabla_md('2gdl_parametros.md', ['Parámetro', 'Símbolo', 'Valor', 'Fuente', 'Certeza'], filas)
    filas = []
    for k, e in c['dr'].items():
        nom = c['nominal'][k]
        if e['tipo'] == 'rel':
            r = f'{e["lo"]:.2f} a {e["hi"]:.2f} × nominal'
        elif e['tipo'] == 'log':
            r = f'{e["lo"]:.3g} a {e["hi"]:.3g} (logarítmico)'
        else:
            r = f'{e["lo"]:.3g} a {e["hi"]:.3g}'
        filas.append([NOMBRES.get(k, k), f'`{k}`', f'{nom:.4g}', r])
    tabla_md('2gdl_dr.md', ['Parámetro', 'Símbolo', 'Nominal', 'Rango sorteado'], filas)


def todo(agente=None, config=None):
    p, cfg = contexto(config)
    tablas_config(config)
    entrenamiento()
    for f in comparar(p, cfg, agente):
        print(' | '.join(f))
    for f in robustez(p, cfg, agente):
        print(' | '.join(f))
    for f in plantas(p, cfg, agente):
        print(' | '.join(f))


if __name__ == '__main__':
    modo = sys.argv[1] if len(sys.argv) > 1 else 'todo'
    if modo == 'todo':
        todo(*(sys.argv[2:4]))
    elif modo == 'entrenamiento':
        entrenamiento()
    elif modo == 'tablas':
        tablas_config()
