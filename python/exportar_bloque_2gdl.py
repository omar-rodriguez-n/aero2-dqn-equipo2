import os, sys, math
import numpy as np
from scipy.io import savemat
import aero2_2gdl as m

SALIDA = os.path.join(m.RAIZ, 'matlab', 'bloque_2gdl')
D = 180 / math.pi


def matriz(nombre, M):
    M = np.atleast_2d(np.asarray(M, float))
    return f'{nombre} = [' + '\n    '.join(' '.join(f'{x:.17g}' for x in fila) + (';' if i < M.shape[0] - 1 else '') for i, fila in enumerate(M)) + '];\n'


ENTRADAS = '''signo_cabeceo = 1;
signo_guinada = 1;
signo_V0 = 1;
signo_V1 = 1;
paro_cabeceo_grados = 40;
paro_guinada_grados = 300;'''

LECTURA = '''theta = signo_cabeceo*2*pi/2880*double(cuentas_cab);
psi = signo_guinada*2*pi/4096*double(cuentas_gui);
angulos_grados = [theta; psi]*180/pi;'''

PARO = '''if abs(angulos_grados(1)) > paro_cabeceo_grados || abs(angulos_grados(2)) > paro_guinada_grados
    parado = true;
end'''

SALIDAS = '''u = u_ant;
V = [signo_V0*u(1); signo_V1*u(2)];
paro = double(parado);
end'''


def codigo_dqn(nombre, pol):
    return f'''function [V, u, paro, angulos_grados] = {nombre}(cuentas_cab, cuentas_gui, ref_cab_grados, ref_gui_grados, habilitar, t)
{ENTRADAS}
Vsat = {pol['Vsat']:.17g};
Ts = {pol['Ts']:.17g};
thn = {pol['thn']:.17g};
wn = {pol['wn']:.17g};
psn = {pol['psn']:.17g};
rn = {pol['rn']:.17g};
zn = {pol['zn']:.17g};
zyn = {pol['zyn']:.17g};
Vmax = {pol['Vmax']:.17g};
persistent th_ant ps_ant u_ant zp zy parado t_sig iniciado
{LECTURA}
if isempty(th_ant)
    th_ant = theta;
    ps_ant = psi;
    u_ant = [0; 0];
    zp = 0;
    zy = 0;
    parado = false;
    t_sig = t;
    iniciado = false;
end
{PARO}
if t >= t_sig - 1e-6
    t_sig = t_sig + Ts;
    refp = ref_cab_grados*pi/180;
    refy = ref_gui_grados*pi/180;
    ep = refp - theta;
    ey = mod(refy - psi + pi, 2*pi) - pi;
    if iniciado
        zp = min(max(zp + ep*Ts, -3*zn), 3*zn);
        zy = min(max(zy + ey*Ts, -3*zyn), 3*zyn);
    end
    iniciado = true;
    wp = (theta - th_ant)/Ts;
    wy = (psi - ps_ant)/Ts;
    th_ant = theta;
    ps_ant = psi;
    if ~parado && habilitar >= 0.5
{matriz('        A', pol['A'])}{matriz('        W1', pol['W1'])}{matriz('        b1', pol['b1'].reshape(-1, 1))}{matriz('        W2', pol['W2'])}{matriz('        b2', pol['b2'].reshape(-1, 1))}{matriz('        W3', pol['W3'])}{matriz('        b3', pol['b3'].reshape(-1, 1))}        o = [ep/thn; wp/wn; refp/thn; ey/psn; wy/rn; u_ant(1)/Vmax; u_ant(2)/Vmax; zp/zn; zy/zyn];
        h1 = max(W1*o + b1, 0);
        h2 = max(W2*h1 + b2, 0);
        q = W3*h2 + b3;
        [~, a] = max(q);
        u_ant = min(max(u_ant + A(a, :)', -Vsat), Vsat);
    end
end
if parado || habilitar < 0.5
    u_ant = [0; 0];
    zp = 0;
    zy = 0;
end
{SALIDAS}
'''


def codigo_lqr(nombre, ctrl):
    p = ctrl['p']
    nums = '\n'.join(f'{k} = {float(p[k]):.17g};' for k in ('Ksp', 'th0', 'kp', 'ky', 'Dt', 'kf', 'rho', 'g0', 'g1', 'rinv', 'kt', 'km', 'Rm', 'kv', 'kq', 'Vd'))
    return f'''function [V, u, paro, angulos_grados] = {nombre}(cuentas_cab, cuentas_gui, ref_cab_grados, ref_gui_grados, habilitar, t)
{ENTRADAS}
Vsat = {ctrl['Vsat']:.17g};
Ts = 0.050000000000000003;
vlin = {ctrl['vlin']:.17g};
tf = {ctrl['tf']:.17g};
zlim = {ctrl['zlim']:.17g};
{matriz('K', ctrl['K'])}{nums}
pr = [Dt kf rho rinv kt km Rm kv kq Vd];
persistent th_ant ps_ant u_ant zp zy filtro parado t_sig
{LECTURA}
if isempty(th_ant)
    th_ant = theta;
    ps_ant = psi;
    u_ant = [0; 0];
    zp = 0;
    zy = 0;
    filtro = [];
    parado = false;
    t_sig = t;
end
{PARO}
if t >= t_sig - 1e-6
    t_sig = t_sig + Ts;
    refp = ref_cab_grados*pi/180;
    refy = ref_gui_grados*pi/180;
    wp = (theta - th_ant)/Ts;
    wy = (psi - ps_ant)/Ts;
    th_ant = theta;
    ps_ant = psi;
    if isempty(filtro)
        filtro = [wp; wy];
    end
    al = Ts/(Ts + tf);
    filtro = filtro + al*([wp; wy] - filtro);
    ey = mod(refy - psi + pi, 2*pi) - pi;
    if ~parado && habilitar >= 0.5
        x = [theta - refp; filtro(1); -ey; filtro(2); zp; zy];
        tau = -K*x;
        tp = tau(1) + Ksp*sin(refp - th0);
        w1 = rotor_ss(u_ant(2), pr);
        v0 = voltaje_para_par(tp - kp*reaccion(w1, pr), g0, vlin, pr);
        v0 = min(max(v0, -Vsat), Vsat);
        w0 = rotor_ss(v0, pr);
        v1 = voltaje_para_par(tau(2)/max(cos(theta), 0.3) - ky*reaccion(w0, pr), g1, vlin, pr);
        v1 = min(max(v1, -Vsat), Vsat);
        u_ant = [v0; v1];
        zp = min(max(zp + (theta - refp)*Ts, -zlim), zlim);
        zy = min(max(zy - ey*Ts, -zlim), zlim);
    end
end
if parado || habilitar < 0.5
    u_ant = [0; 0];
    zp = 0;
    zy = 0;
end
{SALIDAS}

function w = rotor_ss(v, pr)
e = v - min(max(v, -pr(10)), pr(10));
a1 = pr(5)/pr(7);
a2 = pr(5)*pr(6)/pr(7) + pr(8);
a3 = pr(9)*pr(3);
w = sign(e)*(-a2 + sqrt(a2*a2 + 4*a3*a1*abs(e)))/(2*a3);
end

function q = reaccion(w, pr)
q = pr(9)*pr(3)*w*abs(w);
end

function f = empuje(w, g, pr)
k = pr(1)*pr(2)*pr(3)*g;
if w >= 0
    f = k*w*w;
else
    f = -k*pr(4)*w*w;
end
end

function v = voltaje_de_rotor(w, pr)
a1 = pr(5)/pr(7);
a2 = pr(5)*pr(6)/pr(7) + pr(8);
a3 = pr(9)*pr(3);
e = (a2*w + a3*w*abs(w))/a1;
if abs(e) > 1e-12
    v = e + sign(e)*pr(10);
else
    v = 0;
end
end

function v = voltaje_para_par(tau, g, vlin, pr)
k = pr(1)*pr(2)*pr(3)*g;
if vlin > 0
    if tau >= 0
        tl = empuje(rotor_ss(vlin, pr), g, pr);
    else
        tl = -empuje(rotor_ss(-vlin, pr), g, pr);
    end
    if abs(tau) < abs(tl)
        v = vlin*tau/abs(tl);
        return;
    end
end
if tau >= 0
    w = sqrt(tau/k);
else
    w = -sqrt(-tau/(k*pr(4)));
end
v = voltaje_de_rotor(w, pr);
end
'''


def codigo_manual(nombre):
    return f'''function [V, u, paro, angulos_grados] = {nombre}(cuentas_cab, cuentas_gui, V0_manual, V1_manual, habilitar, t)
{ENTRADAS}
Vsat = 10;
persistent parado u_ant
if isempty(parado)
    parado = false;
end
{LECTURA}
angulos_grados = angulos_grados + 0*t;
{PARO}
if parado || habilitar < 0.5
    u_ant = [0; 0];
else
    u_ant = [min(max(V0_manual, -Vsat), Vsat); min(max(V1_manual, -Vsat), Vsat)];
end
{SALIDAS}
'''


def vectores(ctrl, p, esc, Ts=0.05):
    rng = np.random.default_rng(3)
    C = m.constantes(p); nd = m.pasos_retardo(p, Ts); kn = m.coef_ruido(p, Ts); h = Ts / m.NSUB
    x = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0); thm = psm = wp = wy = zp = zy = 0.0; u = (0.0, 0.0); va = vb = u; n = (0.0, 0.0)
    ctrl['filtro'] = None
    N = len(esc['refp']) - 1
    cu = np.zeros((N, 2)); us = np.zeros((N, 2))
    for k in range(N):
        cu[k] = (round(thm / p['qp']), round(psm / p['qy']))
        if abs(thm) > 39 / D or abs(psm) > 299 / D:
            cu, us = cu[:k], us[:k]
            break
        u, zp, zy = m.paso_control(ctrl, thm, wp, psm, wy, esc['refp'][k], esc['refy'][k], u, zp, zy, Ts)
        us[k] = u
        n, n0, n1 = m.ruido(n, x, C, kn, rng)
        x = m.avanzar(x, u, va, vb, n0, n1, C, h, m.NSUB, nd)
        vb = va; va = u
        thn = round(x[0] / p['qp']) * p['qp']; psn = round(x[2] / p['qy']) * p['qy']
        wp = (thn - thm) / Ts; wy = (psn - psm) / Ts; thm = thn; psm = psn
        if ctrl['tipo'] == 'dqn':
            pol = ctrl['pol']
            zp = min(max(zp + (esc['refp'][k + 1] - thm) * Ts, -3 * pol['zn']), 3 * pol['zn'])
            zy = min(max(zy + m.envolver(esc['refy'][k + 1] - psm) * Ts, -3 * pol['zyn']), 3 * pol['zyn'])
    n = len(us)
    return cu, np.stack([np.round(esc['refp'][:n] * D, 9), np.round(esc['refy'][:n] * D, 9)], 1), us


def trayectoria(ctrl, p, esc, Ts=0.05):
    C = m.constantes(p); nd = m.pasos_retardo(p, Ts); h = Ts / m.NSUB
    x = (0.0,) * 6; thm = psm = wp = wy = zp = zy = 0.0; u = (0.0, 0.0); va = vb = u
    ctrl['filtro'] = None
    N = len(esc['refp']) - 1
    X = np.zeros((N + 1, 6)); U = np.zeros((N + 1, 2))
    for k in range(N):
        u, zp, zy = m.paso_control(ctrl, thm, wp, psm, wy, esc['refp'][k], esc['refy'][k], u, zp, zy, Ts)
        U[k] = u
        x = m.avanzar(x, u, va, vb, esc['tdp'][k], esc['tdy'][k], C, h, m.NSUB, nd)
        vb = va; va = u
        X[k + 1] = x
        thn = round(x[0] / p['qp']) * p['qp']; psn = round(x[2] / p['qy']) * p['qy']
        wp = (thn - thm) / Ts; wy = (psn - psm) / Ts; thm = thn; psm = psn
        if ctrl['tipo'] == 'dqn':
            pol = ctrl['pol']
            zp = min(max(zp + (esc['refp'][k + 1] - thm) * Ts, -3 * pol['zn']), 3 * pol['zn'])
            zy = min(max(zy + m.envolver(esc['refy'][k + 1] - psm) * Ts, -3 * pol['zyn']), 3 * pol['zyn'])
    U[N] = U[N - 1]
    return X, U


def verificacion(pol, pnom, Vs):
    p = dict(pnom, pruido=0.0, sigF=0.0)
    datos = {}
    for nombre, c in (('red_dqn_2gdl', dict(tipo='dqn', pol=pol, Vsat=pol['Vsat'])), ('lqr_2gdl', m.controlador_lqr(pnom, 0.05, Vs))):
        for e in ('seguimiento', 'perturbacion'):
            X, U = trayectoria(c, p, m.escenario(e))
            datos[f'{nombre}_{e}'] = dict(X=X, U=U)
    savemat(os.path.join(m.RAIZ, 'matlab', 'gemelo2', 'verificacion_2gdl.mat'), datos, oned_as='column')


def exportar(agente=None, config=None):
    os.makedirs(SALIDA, exist_ok=True)
    d = m.preparar(archivo_cfg=config)
    pnom = d['pnom']; Vs = float(d['cfg']['Vsat'])
    p = dict(pnom, pruido=0.0)
    esc = m.escenario('seguimiento')
    datos = {}
    pol = m.cargar_pol(agente or os.path.join(m.RES, 'agente_gemelo2.mat'))
    ctrl = dict(tipo='dqn', pol=pol, Vsat=pol['Vsat'])
    lqr = m.controlador_lqr(pnom, 0.05, Vs)
    for nombre, texto, c in (('red_dqn_2gdl', codigo_dqn('red_dqn_2gdl', pol), ctrl), ('lqr_2gdl', codigo_lqr('lqr_2gdl', lqr), lqr)):
        open(os.path.join(SALIDA, nombre + '.m'), 'w', encoding='utf-8').write(texto)
        cu, ref, us = vectores(c, p, esc)
        datos[nombre] = dict(cuentas=cu, ref_grados=ref, u=us, Ts=0.05)
        print(f'{nombre}.m escrito ({os.path.getsize(os.path.join(SALIDA, nombre + ".m")) // 1024} kB); prueba de {len(us)} pasos, |u| max {np.max(np.abs(us)):.1f} V')
    open(os.path.join(SALIDA, 'prueba_manual_2gdl.m'), 'w', encoding='utf-8').write(codigo_manual('prueba_manual_2gdl'))
    datos['episodio'] = pol['episodio']
    verificacion(pol, pnom, Vs)
    savemat(os.path.join(SALIDA, 'prueba_bloque_2gdl.mat'), datos, oned_as='column')


if __name__ == '__main__':
    exportar(sys.argv[1] if len(sys.argv) > 1 else None, sys.argv[2] if len(sys.argv) > 2 else None)
