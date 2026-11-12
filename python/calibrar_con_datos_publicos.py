import os, sys, json, math
import numpy as np
from scipy.io import loadmat
from scipy.optimize import least_squares
from scipy.signal import savgol_filter
import aero2_gemelo as g
import recalibrar_gemelo as rc

D = 180 / math.pi
TS = 0.01
ORIGEN = 'github.com/Lmarzi/QuanserAereo-Control-Lab-Project (Politecnico di Milano, Aero 2 real, 500 Hz)'


def cargar(carpeta, nombre, filas):
    d = loadmat(os.path.join(carpeta, nombre + '.mat'))['data']
    n = d.shape[1] // 5 * 5
    return {k: (d[f - 1, :n:5] if k in ('t', 'v') else d[f - 1, :n].reshape(-1, 5).mean(1)) for k, f in filas.items()}


def tramos(v):
    c = np.r_[0, np.where(np.diff(v) != 0)[0] + 1, len(v)]
    return list(zip(c[:-1], c[1:]))


def rotor(v, z, p):
    q = dict(p, kv=z[0], kq=z[1], Vd=z[2], Jeq=z[3], rho=1.0)
    C = g.constantes(q)
    a1, a2, a3, Vd = C[0], C[1], C[2], C[3]
    w = np.zeros(len(v)); x = 0.0
    f = lambda x, e: a1 * e - a2 * x - a3 * x * abs(x)
    for k in range(len(v) - 1):
        e = v[k] - min(max(v[k], -Vd), Vd)
        k1 = f(x, e); k2 = f(x + 0.5 * TS * k1, e); k3 = f(x + 0.5 * TS * k2, e); k4 = f(x + TS * k3, e)
        x += TS / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        w[k + 1] = x
    return w


def calibrar(carpeta, escribir=True):
    p, c = g.cargar_config()
    p = dict(p, rho=1.0, th0=0.0)
    R = cargar(carpeta, 'VoltageSpeedSteps', dict(t=1, v=2, i=4, w=10))
    s = least_squares(lambda z: (rotor(R['v'], z, p) - R['w']) / 10, [5e-5, 6e-7, 0.5, 5e-5], bounds=([0, 1e-8, 0, 1e-5], [5e-4, 5e-6, 2.5, 3e-4]), x_scale=[1e-5, 1e-7, 0.1, 1e-5])
    p.update(kv=float(s.x[0]), kq=float(s.x[1]), Vd=float(s.x[2]), Jeq=float(s.x[3]))
    ws = rotor(R['v'], s.x, p)
    E = np.array([(R['v'][a], R['w'][b - 100:b].mean(), R['i'][b - 100:b].mean()) for a, b in tramos(R['v']) if b - a > 300 and R['v'][a] != 0])
    m = np.abs(E[:, 0]) >= 4
    ef = E[m, 0] - np.clip(E[m, 0], -p['Vd'], p['Vd'])
    Ri, ki = np.linalg.lstsq(np.c_[E[m, 2], E[m, 1]], ef, rcond=None)[0]
    print(f'Rotor ({len(R["t"]) * TS:.0f} s, {len(E)} escalones de -24 a 24 V): kv = {p["kv"]:.3e}, kq = {p["kq"]:.3e}, Vd = {p["Vd"]:.2f} V, Jeq = {p["Jeq"]:.3e}; FIT {rc.fit(R["w"], ws):.1f} %')
    print(f'  velocidad a 5/10/15/24 V: {g.rotor_ss(5, p):.0f}/{g.rotor_ss(10, p):.0f}/{g.rotor_ss(15, p):.0f}/{g.rotor_ss(24, p):.0f} rad/s (medido {E[E[:, 0] == 5, 1][0]:.0f}/{E[E[:, 0] == 10, 1][0]:.0f}/{E[E[:, 0] == 15, 1][0]:.0f}/{E[E[:, 0] == 24, 1][0]:.0f})')
    print(f'  asimetria de velocidad entre sentidos a 15 V: {abs(E[E[:, 0] == -15, 1][0]) / E[E[:, 0] == 15, 1][0]:.3f}')
    print(f'Sensor de corriente: i = (V - Vd - {ki:.4f} w)/{Ri:.2f}; a 15/18/24 V: {E[E[:, 0] == 15, 2][0]:.2f}/{E[E[:, 0] == 18, 2][0]:.2f}/{E[E[:, 0] == 24, 2][0]:.2f} A')
    P = cargar(carpeta, 'PITCH_DYNAMIC', dict(t=1, v=3, th=6, w=11))
    k0 = int(np.argmax(P['t'] >= 60))
    P = {k: x[k0:] for k, x in P.items()}
    P['th'] = P['th'] - np.median(P['th'][:3000])
    run = dict(nombre='PITCH_DYNAMIC', t=P['t'] - P['t'][0], th=P['th'], u=P['v'])
    V = rc.ventanas_libres([run])
    p, L = rc.ajustar_libre(V, p)
    p['th0'] = 0.0
    print(f'Oscilacion libre ({int(L["sel"].sum())} ventanas): Ksp = {p["Ksp"]:.5f}, Dp = {p["Dp"]:.5f}, tc = {p["tc"]:.2e}; periodo {2 * math.pi / math.sqrt(p["Ksp"] / p["Jp"]):.2f} s, zeta {p["Dp"] / (2 * math.sqrt(p["Ksp"] * p["Jp"])):.3f}; RMS {np.median(L["rms"][L["sel"]]) * D:.2f} deg')
    S = np.array([(P['v'][a], np.mean(P['th'][b - 2000:b]), np.mean(P['w'][b - 2000:b])) for a, b in tramos(P['v']) if P['v'][a] >= 2 and b - a > 3000])
    w2 = np.array([g.rotor_ss(v, p) ** 2 for v in S[:, 0]])
    p['kf'] = float(np.sum(p['Ksp'] * np.sin(S[:, 1]) * w2) / np.sum(w2 * w2) / p['Dt'])
    print(f'Empuje ({len(S)} niveles de {S[0, 0]:.0f} a {S[-1, 0]:.0f} V en un rotor): kf = {p["kf"]:.3e} N s^2/rad^2')
    for v, th, w in S:
        print(f'  {v:4.0f} V: medido {th * D:5.1f} deg, gemelo {math.degrees(math.asin(min(1, p["Dt"] * p["kf"] * g.rotor_ss(v, p) ** 2 / p["Ksp"]))):5.1f} deg; rotor {w:5.1f} / {g.rotor_ss(v, p):5.1f} rad/s')
    ths, wsm = rc.suavizar(P['th'])
    W = []
    for (a, b), (a2, b2) in zip(tramos(P['v'])[:-1], tramos(P['v'])[1:]):
        if P['v'][a] == 0 and P['v'][a2] >= 3 and b2 - a2 > 1200:
            k = a2 - 30
            W.append(dict(y=P['th'][k:k + 1201], u=P['v'][k:k + 1200], x0=(ths[k], wsm[k], 0.0, 0.0)))
    Y = np.array([x['y'] for x in W]); U = np.array([x['u'] for x in W]); X0 = np.array([x['x0'] for x in W])
    sim = lambda z: g.simular_lote(rc.retrasar(U, z[1]), X0, dict(p, ka=z[0]), TS, U1=np.zeros_like(U))
    s = least_squares(lambda z: (sim(z) - Y).ravel(), [5e-6, 0.01], bounds=([0, 0], [1e-4, 0.08]), x_scale=[5e-6, 0.01])
    p['ka'] = float(s.x[0])
    print(f'Arranques ({len(W)} ventanas de 12 s): ka = {p["ka"]:.2e}, retardo aparente {1e3 * s.x[1]:.0f} ms; RMS {np.sqrt(np.mean((sim(s.x) - Y) ** 2)) * D:.2f} deg')
    Sv = g.simular_lote(P['v'][None, :], np.array([[P['th'][0], 0, 0, 0]]), p, TS, U1=np.zeros((1, len(P['v']))))[0][:len(P['th'])]
    fit_dyn = rc.fit(P['th'], Sv)
    Q = cargar(carpeta, 'Equilibria_no_weights', dict(t=1, v=2, th=6, w=10))
    k0 = int(np.argmax(Q['v'] > 0)) - 100; k1 = int(np.where(Q['v'] > 0)[0][-1])
    Q = {k: x[k0:k1] for k, x in Q.items()}
    off = np.mean(Q['th'][:80])
    Sq = g.simular_lote(Q['v'][None, :], np.array([[Q['th'][0], 0, 0, 0]]), dict(p, th0=off), TS, U1=np.zeros((1, len(Q['v']))))[0][:len(Q['th'])]
    fit_eq = rc.fit(Q['th'], Sq)
    print(f'Validacion en lazo abierto: PITCH_DYNAMIC ({len(P["t"]) * TS:.0f} s) FIT {fit_dyn:.1f} %; Equilibria_no_weights (no usado en el ajuste, hasta 15 V y 48 deg) FIT {fit_eq:.1f} %')
    try:
        import evaluar_gemelo as ev
        plt = ev.plt; C = ev.COL
        fig, ax = plt.subplots(2, 2, figsize=(12, 7.6))
        ax[0, 0].plot(E[:, 0], E[:, 1], 'o', color=C['medido'], ms=4, label='Aero 2 real (Milan)')
        vv = np.linspace(-24, 24, 200)
        ax[0, 0].plot(vv, [g.rotor_ss(x, p) for x in vv], color=C['dqn'], lw=1.8, label='gemelo')
        ax[0, 0].plot(vv, 19 * vv, color=C['rei'], lw=1, ls='--', label='Quanser: 19 rad/s/V')
        ax[0, 0].set_ylim(-320, 320); ax[0, 0].set_xlabel('voltaje [V]'); ax[0, 0].set_ylabel('velocidad del rotor [rad/s]'); ax[0, 0].set_title('Rotor: velocidad en estado estable'); ax[0, 0].legend(fontsize=8)
        k = slice(int(99.5 / TS), int(103 / TS))
        ax[0, 1].plot(R['t'][k], R['w'][k], color=C['medido'], lw=2, label='medido (escalon de 10 V)'); ax[0, 1].plot(R['t'][k], ws[k], color=C['dqn'], lw=1.4, ls='--', label='gemelo')
        ax[0, 1].set_xlabel('t [s]'); ax[0, 1].set_ylabel('velocidad [rad/s]'); ax[0, 1].set_title(f'Rotor: transitorio (FIT de toda la corrida {rc.fit(R["w"], ws):.1f} %)'); ax[0, 1].legend(fontsize=8)
        ax[1, 0].plot(S[:, 0], S[:, 1] * D, 'o', color=C['medido'], ms=5, label='medido, PITCH_DYNAMIC')
        vv = np.linspace(0, 15, 100)
        ax[1, 0].plot(vv, [math.degrees(math.asin(min(1, p['Dt'] * p['kf'] * g.rotor_ss(x, p) ** 2 / p['Ksp']))) for x in vv], color=C['dqn'], lw=1.8, label='gemelo (empuje = kf ω²)')
        ax[1, 0].set_xlabel('voltaje en el rotor frontal [V]'); ax[1, 0].set_ylabel('θ de equilibrio [deg]'); ax[1, 0].set_title('Cabeceo en equilibrio con un solo rotor'); ax[1, 0].legend(fontsize=8)
        k = slice(int(1040 / TS), int(1290 / TS))
        ax[1, 1].plot(P['t'][k] - P['t'][0], P['th'][k] * D, color=C['medido'], lw=1.8, label='medido'); ax[1, 1].plot(P['t'][k] - P['t'][0], Sv[k] * D, color=C['dqn'], lw=1.2, ls='--', label='gemelo en lazo abierto')
        ax[1, 1].set_xlabel('t [s]'); ax[1, 1].set_ylabel('θ [deg]'); ax[1, 1].set_title(f'Escalon de 8 V y oscilacion libre (FIT de los {len(P["t"]) * TS:.0f} s: {fit_dyn:.1f} %)'); ax[1, 1].legend(fontsize=8)
        ev.guardar(fig, 'gemelo_datos_reales.png')
        fig, ax = plt.subplots(2, 1, figsize=(11, 5.6), sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1]))
        ax[0].plot(Q['t'] - Q['t'][0], Q['th'] * D, color=C['medido'], lw=1.6, label='Aero 2 real'); ax[0].plot(Q['t'] - Q['t'][0], Sq * D, color=C['dqn'], lw=1.1, label=f'gemelo en lazo abierto (FIT {fit_eq:.1f} %)')
        ax[0].set_ylabel('θ [deg]'); ax[0].legend(fontsize=8); ax[0].set_title('Validacion con una corrida que no se uso para ajustar: escalera de 1 a 15 V en el rotor frontal')
        ax[1].step(Q['t'] - Q['t'][0], Q['v'], where='post', color=C['rei'], lw=1); ax[1].set_ylabel('V0 [V]'); ax[1].set_xlabel('t [s]')
        ev.guardar(fig, 'gemelo_validacion_real.png')
        ev.tabla_md('gemelo_datos_reales.md', ['Voltaje [V]', 'Rotor medido [rad/s]', 'Rotor gemelo [rad/s]', 'Corriente medida [A]', 'Cabeceo medido [deg]', 'Cabeceo gemelo [deg]'],
                    [[f'{v:.0f}', f'{E[E[:, 0] == v, 1][0]:.1f}', f'{g.rotor_ss(v, p):.1f}', f'{E[E[:, 0] == v, 2][0]:.2f}',
                      f'{S[S[:, 0] == v, 1][0] * D:.1f}' if (S[:, 0] == v).any() else '-', f'{math.degrees(math.asin(min(1, p["Dt"] * p["kf"] * g.rotor_ss(v, p) ** 2 / p["Ksp"]))):.1f}'] for v in (3, 5, 7, 9, 11, 15, 18, 24)])
    except Exception as e:
        print('Figuras omitidas:', e)
    if escribir:
        n = c['nominal']
        for k in ('kv', 'kq', 'Vd', 'Jeq', 'Ksp', 'Dp', 'tc', 'kf', 'ka'):
            n[k] = float(f'{p[k]:.4g}')
            c['detalle'][k]['certeza'] = 'media-alta'
            c['detalle'][k]['fuente'] = f'Ajustado a mediciones de un Aero 2 real: {ORIGEN}. Otro equipo, a nivel del mar; falta confirmarlo en el nuestro'
        n['Ri'] = float(f'{Ri:.3g}'); n['ki'] = float(f'{ki:.3g}')
        c['detalle']['Ri'] = dict(unidad='ohm', certeza='media-alta', fuente=f'Resistencia aparente del sensor de corriente del amplificador: i = (V - Vd - ki w)/Ri, ajustada a {ORIGEN}')
        c['detalle']['ki'] = dict(unidad='V s/rad', certeza='media-alta', fuente='Constante aparente del sensor de corriente; solo se usa para estimar la corriente que muestra QUARC')
        c['fuentes']['datos_reales'] = ORIGEN + ': VoltageSpeedSteps, PITCH_DYNAMIC (ajuste) y Equilibria_no_weights (validacion)'
        c['validacion'] = dict(rotor_fit=round(float(rc.fit(R['w'], ws)), 1), cabeceo_fit_ajuste=round(float(fit_dyn), 1), cabeceo_fit_validacion=round(float(fit_eq), 1))
        c['estado'] = 'ajustado a datos publicos de otro Aero 2 real (Politecnico di Milano); falta calibrarlo con datos de nuestro equipo'
        json.dump(c, open(g.CONFIG, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print('Configuracion actualizada:', g.CONFIG)
    return p


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Uso: python calibrar_con_datos_publicos.py carpeta_Datasets [--sin-escribir]\nDatos: git clone https://github.com/Lmarzi/QuanserAereo-Control-Lab-Project')
        sys.exit(1)
    calibrar(sys.argv[1], '--sin-escribir' not in sys.argv)
