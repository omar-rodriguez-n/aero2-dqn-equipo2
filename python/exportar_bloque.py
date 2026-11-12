import os, sys, math
import numpy as np
from scipy.io import savemat
import aero2_dqn as base
import aero2_gemelo as g

SALIDA = os.path.join(g.RAIZ, 'matlab', 'bloque_red')
D = 180 / math.pi


def matriz(nombre, M):
    M = np.atleast_2d(np.asarray(M, float))
    return f'{nombre} = [' + '\n    '.join(' '.join(f'{x:.17g}' for x in fila) + (';' if i < M.shape[0] - 1 else '') for i, fila in enumerate(M)) + '];\n'


def codigo(nombre, pol, Vsat):
    if pol['modo'] != 'incremental_integral':
        raise SystemExit(f'{nombre}: el bloque espera un agente con integral del error')
    return f'''function [V, u, paro, theta_grados] = {nombre}(cuentas, ref_grados, habilitar, t)
signo_encoder = 1;
mezcla = [1; -1];
Vsat = {Vsat:g};
paro_grados = 50;
Ts = {pol['Ts']:.17g};
thn = {pol['thn']:.17g};
wn = {pol['wn']:.17g};
zn = {pol['zn']:.17g};
Vmax = {pol['Vmax']:.17g};
persistent th_ant u_ant z parado t_sig iniciado
theta = signo_encoder*2*pi/2880*double(cuentas);
theta_grados = theta*180/pi;
if isempty(th_ant)
    th_ant = theta;
    u_ant = 0;
    z = 0;
    parado = false;
    t_sig = t;
    iniciado = false;
end
if abs(theta_grados) > paro_grados
    parado = true;
end
if t >= t_sig - 1e-6
    t_sig = t_sig + Ts;
    ref = ref_grados*pi/180;
    if iniciado
        z = min(max(z + (ref - theta)*Ts, -3*zn), 3*zn);
    end
    iniciado = true;
    west = (theta - th_ant)/Ts;
    th_ant = theta;
    if ~parado && habilitar >= 0.5
{matriz('        A', pol['A'].reshape(-1, 1))}{matriz('        W1', pol['W1'])}{matriz('        b1', pol['b1'].reshape(-1, 1))}{matriz('        W2', pol['W2'])}{matriz('        b2', pol['b2'].reshape(-1, 1))}{matriz('        W3', pol['W3'])}{matriz('        b3', pol['b3'].reshape(-1, 1))}        o = [(ref - theta)/thn; west/wn; ref/thn; u_ant/Vmax; z/zn];
        h1 = max(W1*o + b1, 0);
        h2 = max(W2*h1 + b2, 0);
        q = W3*h2 + b3;
        [~, a] = max(q);
        u_ant = min(max(u_ant + A(a), -Vsat), Vsat);
    end
end
if parado || habilitar < 0.5
    u_ant = 0;
    z = 0;
end
u = u_ant;
V = mezcla*u;
paro = double(parado);
end
'''


def vectores(pol, Vsat, p, esc, Ts=0.05):
    ctrl = dict(tipo='dqn', pol=pol, Vsat=Vsat)
    rng = np.random.default_rng(3)
    C = g.constantes(p); nd = g.pasos_retardo(p, Ts); kn = g.coef_ruido(p, Ts)
    x = (0.0, 0.0, 0.0, 0.0); thm = 0.0; west = 0.0; u = 0.0; z = 0.0; v1 = v2 = 0.0; n = (0.0, 0.0)
    N = len(esc['ref']) - 1
    cu = np.zeros(N); us = np.zeros(N)
    for k in range(N):
        cu[k] = round(thm / p['q'])
        u, z = base.paso_control(ctrl, thm, west, esc['ref'][k], u, z, Ts)
        us[k] = u
        n, tn = g.ruido_empuje(n, x, C, kn, rng)
        x = g.avanzar(x, u, v1, v2, tn, C, Ts / g.NSUB, g.NSUB, nd)
        v2 = v1; v1 = u
        thn = round(x[0] / p['q']) * p['q']
        west = (thn - thm) / Ts; thm = thn
        if base.con_integral(pol['modo']):
            z = min(max(z + (esc['ref'][k + 1] - thm) * Ts, -3 * pol['zn']), 3 * pol['zn'])
    return cu, np.round(esc['ref'][:N] * D, 9), us


if __name__ == '__main__':
    os.makedirs(SALIDA, exist_ok=True)
    d = g.cargar_entrenamiento('gemelo_15V')
    p = dict(d['pnom'], pruido=0.0); esc = d['escenarios']['seguimiento']
    datos = {}
    for V in (15, 24):
        f = os.path.join(g.RAIZ, 'resultados', f'agente_gemelo_{V}V.mat')
        pol = g.cargar_pol(f)
        nombre = f'red_dqn_{V}V'
        open(os.path.join(SALIDA, nombre + '.m'), 'w', encoding='utf-8').write(codigo(nombre, pol, float(V)))
        cu, ref, us = vectores(pol, float(V), p, esc)
        datos[nombre] = dict(cuentas=cu.reshape(-1, 1), ref_grados=ref.reshape(-1, 1), u=us.reshape(-1, 1), Ts=0.05, episodio=pol['episodio'])
        print(f'{nombre}.m escrito ({os.path.getsize(os.path.join(SALIDA, nombre + ".m")) // 1024} kB); prueba de {len(us)} pasos, |u| max {np.max(np.abs(us)):.1f} V')
    savemat(os.path.join(SALIDA, 'prueba_bloque_red.mat'), datos, oned_as='column')
