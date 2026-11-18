import os, sys, math
import numpy as np
from scipy.io import savemat
import aero2_2gdl as m

SALIDA = os.path.join(m.RAIZ, 'matlab', 'bloque_2gdl')
D = 180 / math.pi
AJUSTES = dict(signo_guinada=0.0, Vsat=12.0, paro_cabeceo_grados=40.0, paro_guinada_grados=250.0, Ts=0.05, espera=1.0, rampa=1.0, Vdet=12.0,
               umbral_grados=8.0, tdet=4.0, dpert=2.5, refp_max=20.0, kpd=25.0, kdd=8.0, V0det=8.0,
               rearme=1.0, rearme_cab=10.0, rearme_vcab=20.0, rearme_gui=200.0, rearme_vgui=30.0, rearme_t=1.5, rearme_max=20.0, vref_cab=15.0, vref_gui=20.0)
SEC_P = [0.0, 10.0, 10.0, -10.0, -10.0, 15.0, 15.0, 0.0, 0.0]
SEC_Y = [0.0, 0.0, 40.0, 40.0, -40.0, -40.0, 0.0, 0.0, 0.0]
NREG = 10


def lim(x, a):
    return min(max(x, -a), a)


class Bloque:
    def __init__(self, tipo, nucleo, ajustes=None):
        self.tipo = tipo; self.n = nucleo; self.a = dict(AJUSTES, **(ajustes or {}))
        self.ini = False

    def paso(self, cc, cg, modo, ref_manual, t):
        a = self.a; Ts = a['Ts']
        theta = 2 * math.pi / 2880 * cc
        psi_enc = 2 * math.pi / 4096 * cg
        if not self.ini:
            self.ini = True
            self.fase = 0; self.signo = a['signo_guinada']; self.psi_ini = psi_enc; self.v1d = 0.0; self.t_lim = -1.0; self.parado = 0; self.dir = -1.0
            self.modo_ant = 0; self.t_ini = t; self.t_esc = t; self.th_ant = theta; self.ps_ant = psi_enc; self.u = [0.0, 0.0]; self.zp = 0.0; self.zy = 0.0
            self.refp = 0.0; self.refy = 0.0; self.dv = [0.0, 0.0]; self.t_sig = t; self.v = [0.0, 0.0]; self.primero = 1; self.filtro = None
            self.t_ok = 0.0; self.nre = 0; self.rpf = 0.0; self.ryf = 0.0
        if self.parado == 0 and abs(theta) * 180 / math.pi > a['paro_cabeceo_grados']:
            self.parado = 1
        if self.parado == 0 and abs(psi_enc) * 180 / math.pi > a['paro_guinada_grados']:
            self.parado = 2
        if t >= self.t_sig - 1e-6:
            self.t_sig = self.t_sig + Ts
            mo = round(modo)
            wp = (theta - self.th_ant) / Ts
            wy_enc = (psi_enc - self.ps_ant) / Ts
            self.th_ant = theta; self.ps_ant = psi_enc
            if self.parado == 1 or self.parado == 2:
                ok = (a['rearme'] > 0 and mo > 0 and self.nre < a['rearme_max'] and abs(theta) * 180 / math.pi < a['rearme_cab'] and abs(wp) * 180 / math.pi < a['rearme_vcab']
                      and abs(psi_enc) * 180 / math.pi < a['rearme_gui'] and abs(wy_enc) * 180 / math.pi < a['rearme_vgui'])
                self.t_ok = self.t_ok + Ts if ok else 0.0
                if self.t_ok >= a['rearme_t'] - 1e-6:
                    self.parado = 0; self.t_ok = 0.0; self.nre += 1
            if mo <= 0 and self.parado > 0:
                self.parado = 0; self.t_ok = 0.0
            if self.parado > 0 or mo <= 0:
                self.u = [0.0, 0.0]; self.zp = 0.0; self.zy = 0.0; self.dv = [0.0, 0.0]; self.refp = 0.0; self.refy = 0.0; self.modo_ant = 0
                self.v = [0.0, 0.0]
                if self.fase == 1:
                    self.fase = 0; self.t_ini = t; self.v1d = 0.0
            else:
                if self.fase == 0:
                    self.v = [0.0, 0.0]; self.u = [0.0, 0.0]
                    if t - self.t_ini >= a['espera'] - 1e-6:
                        if self.signo == 0:
                            self.fase = 1; self.psi_ini = psi_enc; self.v1d = 0.0; self.t_lim = -1.0; self.dir = -1.0
                        else:
                            self.fase = 2; self.modo_ant = 0
                elif self.fase == 1:
                    self.v1d = lim(self.v1d + self.dir * a['rampa'] * Ts, a['Vdet'])
                    if abs(self.v1d) >= a['Vdet'] and self.t_lim < 0:
                        self.t_lim = t + a['tdet']
                    v0d = lim(-a['kpd'] * theta - a['kdd'] * wp, a['V0det'])
                    d = (psi_enc - self.psi_ini) * 180 / math.pi
                    self.u = [v0d, self.v1d]
                    self.v = [v0d, self.v1d]
                    if abs(d) >= a['umbral_grados']:
                        self.signo = self.dir if d > 0 else -self.dir
                        self.fase = 2; self.modo_ant = 0
                    elif self.t_lim >= 0 and t >= self.t_lim - 1e-6:
                        if self.dir < 0:
                            self.dir = 1.0; self.v1d = 0.0; self.t_lim = -1.0; self.psi_ini = psi_enc
                            self.u = [v0d, 0.0]; self.v = [v0d, 0.0]
                        else:
                            self.parado = 3; self.u = [0.0, 0.0]; self.v = [0.0, 0.0]
                if self.fase == 2 and self.parado == 0:
                    if mo != self.modo_ant:
                        self.t_esc = t; self.modo_ant = mo; self.zp = 0.0; self.zy = 0.0; self.primero = 1; self.filtro = None
                        self.rpf = theta; self.ryf = self.signo * psi_enc
                    tc = t - self.t_esc
                    if mo == 1:
                        k = min(math.floor((tc + 1e-6) / 8), 8)
                        rp = SEC_P[k]; ry = SEC_Y[k]; self.dv = [0.0, 0.0]
                    elif mo == 2:
                        rp = 10.0; ry = 20.0
                        self.dv = [a['dpert'] if (tc + 1e-6 >= 20 and tc + 1e-6 < 23) else 0.0, a['dpert'] if (tc + 1e-6 >= 40 and tc + 1e-6 < 43) else 0.0]
                    else:
                        rp = lim(ref_manual[0], a['refp_max']); ry = ref_manual[1]; self.dv = [0.0, 0.0]
                    rpt = rp * math.pi / 180; ryt = ry * math.pi / 180
                    if a['vref_cab'] > 0:
                        self.rpf = self.rpf + lim(rpt - self.rpf, a['vref_cab'] * math.pi / 180 * Ts)
                    else:
                        self.rpf = rpt
                    if a['vref_gui'] > 0:
                        self.ryf = self.ryf + lim(m.envolver(ryt - self.ryf), a['vref_gui'] * math.pi / 180 * Ts)
                    else:
                        self.ryf = ryt
                    self.refp = self.rpf; self.refy = self.ryf
                    psi = self.signo * psi_enc; wy = self.signo * wy_enc
                    ey = m.envolver(self.refy - psi)
                    if self.tipo == 'dqn':
                        pol = self.n
                        ep = self.refp - theta
                        if self.primero == 0:
                            self.zp = lim(self.zp + ep * Ts, 3 * pol['zn']); self.zy = lim(self.zy * pol.get('fy', 1.0) + ey * Ts, 3 * pol['zyn'])
                        self.primero = 0
                        o = m.observacion(pol, ep, wp, self.refp, ey, wy, self.u[0], self.u[1], self.zp, self.zy)
                        j = m.politica(pol, o)
                        self.u = [lim(self.u[0] + pol['A'][j, 0], a['Vsat']), lim(self.u[1] + pol['A'][j, 1], a['Vsat'])]
                    else:
                        self.u = self.lqr(theta, wp, wy, ey)
                    self.v = [lim(self.u[0] + self.dv[0], a['Vsat']), lim(self.u[1] + self.dv[1], a['Vsat'])]
        if self.parado > 0:
            self.v = [0.0, 0.0]; self.u = [0.0, 0.0]
        s = self.signo if self.signo != 0 else 1.0
        reg = [theta * 180 / math.pi, s * psi_enc * 180 / math.pi, self.refp * 180 / math.pi, self.refy * 180 / math.pi, self.v[0], self.v[1],
               float(round(modo)), float(self.fase), float(self.parado), float(self.signo)]
        return list(self.v), reg

    def lqr(self, theta, wp, wy, ey):
        c = self.n; p = c['p']; Ts = self.a['Ts']; V = self.a['Vsat']; vl = c['vlin']
        al = Ts / (Ts + c['tf'])
        if self.filtro is None:
            self.filtro = [wp, wy]
        f = self.filtro
        f = [f[0] + al * (wp - f[0]), f[1] + al * (wy - f[1])]
        self.filtro = f
        x = np.array([theta - self.refp, f[0], -ey, f[1], self.zp, self.zy])
        tp, ty = -(c['K'] @ x)
        tp += p['Ksp'] * math.sin(self.refp - p['th0'])
        w1 = m.rotor_ss(self.u[1], p)
        v0 = lim(m.voltaje_para_par(tp - p['kp'] * m.reaccion(w1, p), p, p['g0'], vl), V)
        w0 = m.rotor_ss(v0, p)
        v1 = lim(m.voltaje_para_par(ty / max(math.cos(theta), 0.3) - p['ky'] * m.reaccion(w0, p), p, p['g1'], vl, p['rinv1']), V)
        zl = c['zlim']
        self.zp = lim(self.zp + (theta - self.refp) * Ts, zl); self.zy = lim(self.zy - ey * Ts, zl)
        return [v0, v1]


class Manual(Bloque):
    def paso(self, cc, cg, modo, ref_manual, t):
        a = self.a
        theta = 2 * math.pi / 2880 * cc
        psi_enc = 2 * math.pi / 4096 * cg
        if not self.ini:
            self.ini = True; self.parado = 0
        if self.parado == 0 and abs(theta) * 180 / math.pi > a['paro_cabeceo_grados']:
            self.parado = 1
        if self.parado == 0 and abs(psi_enc) * 180 / math.pi > a['paro_guinada_grados']:
            self.parado = 2
        on = self.parado == 0 and round(modo) > 0
        v = [lim(ref_manual[0], 10.0), lim(ref_manual[1], 10.0)] if on else [0.0, 0.0]
        reg = [theta * 180 / math.pi, psi_enc * 180 / math.pi, 0.0, 0.0, v[0], v[1], float(round(modo)), 0.0, float(self.parado), 0.0]
        return v, reg


def simular(bloque, p, modo, ref_manual=(0.0, 0.0), T=80.0, sy=1.0, semilla=0, ruido=True, pert=None):
    Ts = bloque.a['Ts']; h = Ts / m.NSUB
    rng = np.random.default_rng(semilla)
    C = m.constantes(p); nd = m.pasos_retardo(p, Ts); kn = m.coef_ruido(p, Ts) if ruido else (0.0, 0.0); n = (0.0, 0.0)
    pr = p['pruido'] if ruido else 0.0
    N = int(round(T / Ts))
    x = (0.0,) * 6; va = vb = (0.0, 0.0)
    X = np.zeros((N + 1, 6)); V = np.zeros((N + 1, 2)); R = np.zeros((N + 1, NREG)); CC = np.zeros((N + 1, 2))
    mo = modo if callable(modo) else (lambda t: modo)
    for k in range(N + 1):
        t = k * Ts
        thm = m.medir(x[0], p['qp'], pr, rng); psm = m.medir(sy * x[2], p['qy'], pr, rng)
        cc = round(thm / p['qp']); cg = round(psm / p['qy'])
        v, reg = bloque.paso(cc, cg, mo(t), ref_manual, t)
        X[k] = x; V[k] = v; R[k] = reg; CC[k] = (cc, cg)
        if k == N:
            break
        n0 = n1 = 0.0
        if kn[1] > 0:
            n, n0, n1 = m.ruido(n, x, C, kn, rng)
        if pert is not None:
            e0, e1 = pert(t, x)
            n0 += e0; n1 += e1
        u = (v[0], v[1])
        x = m.avanzar(x, u, va, vb, n0, n1, C, h, m.NSUB, nd)
        vb = va; va = u
    return dict(t=np.arange(N + 1) * Ts, X=X, V=V, R=R, CC=CC)


def cambios(r):
    d = (np.abs(np.diff(r[:, 2])) > 1e-9) | (np.abs(np.diff(r[:, 3])) > 1e-9)
    return np.where(d & ~np.concatenate([[False], d[:-1]]))[0]


def empujones(t, Jy=0.0238, dw=0.9):
    if 20.0 <= t < 20.6:
        return 0.0, Jy * dw / 0.6
    if 37.0 <= t < 37.6:
        return 0.0, -Jy * dw / 0.6
    return 0.0, 0.0


def mano(t, x, p):
    if 15.0 <= t < 15.5:
        return 0.0, p['Jy0'] * 0.8 / 0.5
    if 26.0 <= t < 32.0:
        return 0.0, -0.3 * (x[2] - 35 * math.pi / 180) - 0.08 * x[3]
    if 42.0 <= t < 42.3:
        return p['Jp'] * 0.5 / 0.3, 0.0
    if 50.0 <= t < 53.0:
        return -0.3 * (x[0] + 10 * math.pi / 180) - 0.08 * x[1], 0.0
    return 0.0, 0.0


def pert_costo(modo, p):
    if modo == 3:
        return lambda t, x: empujones(t, p['Jy0'])
    if modo == 4:
        return lambda t, x: mano(t, x, p)
    return None


def costo(pol, p, sy, semilla, T=None, modo=1, signo=None, vsat=None):
    T = T or {1: 82.0, 2: 62.0, 3: 57.0, 4: 65.0}[modo]
    aj = dict(rearme=0.0) if modo != 4 else dict(rearme=0.0, signo_guinada=1.0)
    if vsat:
        aj['Vsat'] = float(vsat)
    if signo is not None:
        aj['signo_guinada'] = float(signo); sy = 1.0
    S = simular(Bloque('dqn', pol, aj), p, 3 if modo == 4 else modo, (0.0, 0.0), T, 1.0 if modo == 4 else sy, semilla=500 + semilla, pert=pert_costo(modo, p))
    R = S['R']; Ts = 0.05
    k = np.where(R[:, 7] == 2)[0]
    if not len(k):
        return 2e4, dict(IAE_p=0.0, IAE_y=0.0, essmax_p=0.0, essmax_y=0.0)
    r = R[k[0]:]
    ep = r[:, 2] - r[:, 0]; ey = (r[:, 3] - r[:, 1] + 180) % 360 - 180
    cam = cambios(r)
    M = round(2 / Ts)
    fines = [f for f in list(cam) + [len(r) - 1] if f > M]
    sp = max(np.mean(np.abs(ep[f - M:f])) for f in fines); sy_ = max(np.mean(np.abs(ey[f - M:f])) for f in fines)
    mt = dict(IAE_p=float(np.sum(np.abs(ep)) * Ts), IAE_y=float(np.sum(np.abs(ey)) * Ts), essmax_p=float(sp), essmax_y=float(sy_))
    J = mt['IAE_p'] + mt['IAE_y'] / 3 + 20 * sp + 10 * sy_ + (1e4 if np.max(R[:, 8]) > 0 else 0.0)
    return J, mt


def matriz(nombre, M):
    M = np.atleast_2d(np.asarray(M, float))
    return f'{nombre} = [' + '\n    '.join(' '.join(f'{x:.17g}' for x in fila) + (';' if i < M.shape[0] - 1 else '') for i, fila in enumerate(M)) + '];\n'


def encabezado(nombre, a):
    return f'''function [V, registro] = {nombre}(cuentas_cab, cuentas_gui, modo, ref_manual, t)
signo_guinada = {a['signo_guinada']:g};
Vsat = {a['Vsat']:g};
paro_cabeceo_grados = {a['paro_cabeceo_grados']:g};
paro_guinada_grados = {a['paro_guinada_grados']:g};
Ts = {a['Ts']:.17g};
espera = {a['espera']:g};
rampa = {a['rampa']:g};
Vdet = {a['Vdet']:g};
umbral_grados = {a['umbral_grados']:g};
tdet = {a['tdet']:g};
dpert = {a['dpert']:g};
refp_max = {a['refp_max']:g};
kpd = {a['kpd']:g};
kdd = {a['kdd']:g};
V0det = {a['V0det']:g};
rearme = {a['rearme']:g};
rearme_cab = {a['rearme_cab']:g};
rearme_vcab = {a['rearme_vcab']:g};
rearme_gui = {a['rearme_gui']:g};
rearme_vgui = {a['rearme_vgui']:g};
rearme_t = {a['rearme_t']:.17g};
rearme_max = {a['rearme_max']:g};
vref_cab = {a['vref_cab']:.17g};
vref_gui = {a['vref_gui']:.17g};
sec_p = [{' '.join(f'{x:g}' for x in SEC_P)}];
sec_y = [{' '.join(f'{x:g}' for x in SEC_Y)}];
'''


CUERPO_INICIO = '''persistent fase signo dir psi_ini v1d t_lim parado modo_ant t_ini t_esc th_ant ps_ant u_ant zp zy refp refy dv t_sig v_ap primero filtro filtro_ok t_ok nre rpf ryf
theta = 2*pi/2880*double(cuentas_cab);
psi_enc = 2*pi/4096*double(cuentas_gui);
if isempty(fase)
    fase = 0;
    signo = signo_guinada;
    dir = -1;
    psi_ini = psi_enc;
    v1d = 0;
    t_lim = -1;
    parado = 0;
    modo_ant = 0;
    t_ini = t;
    t_esc = t;
    th_ant = theta;
    ps_ant = psi_enc;
    u_ant = [0; 0];
    zp = 0;
    zy = 0;
    refp = 0;
    refy = 0;
    dv = [0; 0];
    t_sig = t;
    v_ap = [0; 0];
    primero = 1;
    filtro = [0; 0];
    filtro_ok = 0;
    t_ok = 0;
    nre = 0;
    rpf = 0;
    ryf = 0;
end
if parado == 0 && abs(theta)*180/pi > paro_cabeceo_grados
    parado = 1;
end
if parado == 0 && abs(psi_enc)*180/pi > paro_guinada_grados
    parado = 2;
end
if t >= t_sig - 1e-6
    t_sig = t_sig + Ts;
    mo = round(modo);
    wp = (theta - th_ant)/Ts;
    wy_enc = (psi_enc - ps_ant)/Ts;
    th_ant = theta;
    ps_ant = psi_enc;
    if parado == 1 || parado == 2
        if rearme > 0 && mo > 0 && nre < rearme_max && abs(theta)*180/pi < rearme_cab && abs(wp)*180/pi < rearme_vcab && abs(psi_enc)*180/pi < rearme_gui && abs(wy_enc)*180/pi < rearme_vgui
            t_ok = t_ok + Ts;
        else
            t_ok = 0;
        end
        if t_ok >= rearme_t - 1e-6
            parado = 0;
            t_ok = 0;
            nre = nre + 1;
        end
    end
    if mo <= 0 && parado > 0
        parado = 0;
        t_ok = 0;
    end
    if parado > 0 || mo <= 0
        u_ant = [0; 0];
        zp = 0;
        zy = 0;
        dv = [0; 0];
        refp = 0;
        refy = 0;
        modo_ant = 0;
        v_ap = [0; 0];
        if fase == 1
            fase = 0;
            t_ini = t;
            v1d = 0;
        end
    else
        if fase == 0
            v_ap = [0; 0];
            u_ant = [0; 0];
            if t - t_ini >= espera - 1e-6
                if signo == 0
                    fase = 1;
                    psi_ini = psi_enc;
                    v1d = 0;
                    t_lim = -1;
                    dir = -1;
                else
                    fase = 2;
                    modo_ant = 0;
                end
            end
        elseif fase == 1
            v1d = min(max(v1d + dir*rampa*Ts, -Vdet), Vdet);
            if abs(v1d) >= Vdet && t_lim < 0
                t_lim = t + tdet;
            end
            v0d = min(max(-kpd*theta - kdd*wp, -V0det), V0det);
            d = (psi_enc - psi_ini)*180/pi;
            u_ant = [v0d; v1d];
            v_ap = [v0d; v1d];
            if abs(d) >= umbral_grados
                if d > 0
                    signo = dir;
                else
                    signo = -dir;
                end
                fase = 2;
                modo_ant = 0;
            elseif t_lim >= 0 && t >= t_lim - 1e-6
                if dir < 0
                    dir = 1;
                    v1d = 0;
                    t_lim = -1;
                    psi_ini = psi_enc;
                    u_ant = [v0d; 0];
                    v_ap = [v0d; 0];
                else
                    parado = 3;
                    u_ant = [0; 0];
                    v_ap = [0; 0];
                end
            end
        end
        if fase == 2 && parado == 0
            if mo ~= modo_ant
                t_esc = t;
                modo_ant = mo;
                zp = 0;
                zy = 0;
                primero = 1;
                filtro_ok = 0;
                rpf = theta;
                ryf = signo*psi_enc;
            end
            tc = t - t_esc;
            if mo == 1
                k = min(floor((tc + 1e-6)/8), 8) + 1;
                rp = sec_p(k);
                ry = sec_y(k);
                dv = [0; 0];
            elseif mo == 2
                rp = 10;
                ry = 20;
                dv = [0; 0];
                if tc + 1e-6 >= 20 && tc + 1e-6 < 23
                    dv(1) = dpert;
                end
                if tc + 1e-6 >= 40 && tc + 1e-6 < 43
                    dv(2) = dpert;
                end
            else
                rp = min(max(ref_manual(1), -refp_max), refp_max);
                ry = ref_manual(2);
                dv = [0; 0];
            end
            rpt = rp*pi/180;
            ryt = ry*pi/180;
            if vref_cab > 0
                rpf = rpf + min(max(rpt - rpf, -vref_cab*pi/180*Ts), vref_cab*pi/180*Ts);
            else
                rpf = rpt;
            end
            if vref_gui > 0
                ryf = ryf + min(max(mod(ryt - ryf + pi, 2*pi) - pi, -vref_gui*pi/180*Ts), vref_gui*pi/180*Ts);
            else
                ryf = ryt;
            end
            refp = rpf;
            refy = ryf;
            psi = signo*psi_enc;
            wy = signo*wy_enc;
            ey = mod(refy - psi + pi, 2*pi) - pi;
'''

CUERPO_FIN = '''            v_ap = [min(max(u_ant(1) + dv(1), -Vsat), Vsat); min(max(u_ant(2) + dv(2), -Vsat), Vsat)];
        end
    end
end
if parado > 0
    v_ap = [0; 0];
    u_ant = [0; 0];
end
s = signo;
if s == 0
    s = 1;
end
V = v_ap;
registro = [theta*180/pi; s*psi_enc*180/pi; refp*180/pi; refy*180/pi; v_ap(1); v_ap(2); round(modo); fase; parado; signo];
end
'''


def codigo_dqn(nombre, pol, a):
    nucleo = f'''{matriz('            A', pol['A'])}{matriz('            W1', pol['W1'])}{matriz('            b1', pol['b1'].reshape(-1, 1))}{matriz('            W2', pol['W2'])}{matriz('            b2', pol['b2'].reshape(-1, 1))}{matriz('            W3', pol['W3'])}{matriz('            b3', pol['b3'].reshape(-1, 1))}            ep = refp - theta;
            if primero == 0
                zp = min(max(zp + ep*Ts, -3*zn), 3*zn);
                zy = min(max(zy*fy + ey*Ts, -3*zyn), 3*zyn);
            end
            primero = 0;
            o = [ep/thn; wp/wn; refp/thn; ey/psn; wy/rn; u_ant(1)/Vmax; u_ant(2)/Vmax; zp/zn; zy/zyn];
            h1 = max(W1*o + b1, 0);
            h2 = max(W2*h1 + b2, 0);
            q = W3*h2 + b3;
            [~, j] = max(q);
            u_ant = [min(max(u_ant(1) + A(j, 1), -Vsat), Vsat); min(max(u_ant(2) + A(j, 2), -Vsat), Vsat)];
'''
    cons = '\n'.join(f'{k} = {pol[k]:.17g};' for k in ('thn', 'wn', 'psn', 'rn', 'zn', 'zyn', 'Vmax')) + f"\nfy = {pol.get('fy', 1.0):.17g};\n"
    return encabezado(nombre, a) + cons + CUERPO_INICIO + nucleo + CUERPO_FIN


def codigo_lqr(nombre, c, a):
    p = c['p']
    nums = '\n'.join(f'{k} = {float(p[k]):.17g};' for k in ('Ksp', 'th0', 'kp', 'ky', 'g0', 'g1')) + '\n'
    pr = f"pr = [{' '.join(f'{float(p[k]):.17g}' for k in ('Dt', 'kf', 'rho', 'rinv', 'kt', 'km', 'Rm', 'kv', 'kq', 'Vd', 'rinv1'))}];\n"
    cons = f"vlin = {c['vlin']:.17g};\ntf = {c['tf']:.17g};\nzlim = {c['zlim']:.17g};\n" + matriz('K', c['K']) + nums + pr
    nucleo = '''            al = Ts/(Ts + tf);
            if filtro_ok == 0
                filtro = [wp; wy];
                filtro_ok = 1;
            end
            filtro = [filtro(1) + al*(wp - filtro(1)); filtro(2) + al*(wy - filtro(2))];
            x = [theta - refp; filtro(1); -ey; filtro(2); zp; zy];
            tau = -K*x;
            tp = tau(1) + Ksp*sin(refp - th0);
            w1 = rotor_ss(u_ant(2), pr);
            v0 = min(max(voltaje_para_par(tp - kp*reaccion(w1, pr), g0, vlin, pr(4), pr), -Vsat), Vsat);
            w0 = rotor_ss(v0, pr);
            v1 = min(max(voltaje_para_par(tau(2)/max(cos(theta), 0.3) - ky*reaccion(w0, pr), g1, vlin, pr(11), pr), -Vsat), Vsat);
            zp = min(max(zp + (theta - refp)*Ts, -zlim), zlim);
            zy = min(max(zy - ey*Ts, -zlim), zlim);
            u_ant = [v0; v1];
'''
    aux = '''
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

function f = empuje(w, g, rinv, pr)
k = pr(1)*pr(2)*pr(3)*g;
if w >= 0
    f = k*w*w;
else
    f = -k*rinv*w*w;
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

function v = voltaje_para_par(tau, g, vlin, rinv, pr)
k = pr(1)*pr(2)*pr(3)*g;
if vlin > 0
    if tau >= 0
        tl = empuje(rotor_ss(vlin, pr), g, rinv, pr);
    else
        tl = -empuje(rotor_ss(-vlin, pr), g, rinv, pr);
    end
    if abs(tau) < abs(tl)
        v = vlin*tau/abs(tl);
        return;
    end
end
if tau >= 0
    w = sqrt(tau/k);
else
    w = -sqrt(-tau/(k*rinv));
end
v = voltaje_de_rotor(w, pr);
end
'''
    return encabezado(nombre, a) + cons + CUERPO_INICIO + nucleo + CUERPO_FIN + aux


def codigo_manual(nombre, a):
    return f'''function [V, registro] = {nombre}(cuentas_cab, cuentas_gui, modo, ref_manual, t)
paro_cabeceo_grados = {a['paro_cabeceo_grados']:g};
paro_guinada_grados = {a['paro_guinada_grados']:g};
persistent parado
if isempty(parado)
    parado = 0;
end
theta = 2*pi/2880*double(cuentas_cab) + 0*t;
psi_enc = 2*pi/4096*double(cuentas_gui);
if parado == 0 && abs(theta)*180/pi > paro_cabeceo_grados
    parado = 1;
end
if parado == 0 && abs(psi_enc)*180/pi > paro_guinada_grados
    parado = 2;
end
if parado == 0 && round(modo) > 0
    V = [min(max(ref_manual(1), -10), 10); min(max(ref_manual(2), -10), 10)];
else
    V = [0; 0];
end
registro = [theta*180/pi; psi_enc*180/pi; 0; 0; V(1); V(2); round(modo); 0; parado; 0];
end
'''


def nucleos(agente=None, config=None):
    d = m.preparar(archivo_cfg=config)
    pnom = d['pnom']
    pol = m.cargar_pol(agente or os.path.join(m.RES, 'agente_gemelo2.mat'))
    lqr = m.controlador_lqr(pnom, 0.05, AJUSTES['Vsat'])
    return pnom, pol, lqr


def bloques(pol, lqr, ajustes=None):
    return dict(dqn=Bloque('dqn', pol, ajustes), lqr=Bloque('lqr', lqr, ajustes))


CASOS = [('aero2_dqn_2gdl', 'dqn', 1, (0.0, 0.0), 82.0, -1.0), ('aero2_dqn_2gdl', 'dqn', 2, (0.0, 0.0), 62.0, 1.0),
         ('aero2_dqn_2gdl', 'dqn', 3, (6.0, -30.0), 40.0, 1.0), ('aero2_lqr_2gdl', 'lqr', 1, (0.0, 0.0), 82.0, 1.0),
         ('aero2_lqr_2gdl', 'lqr', 2, (0.0, 0.0), 62.0, -1.0)]


def cuentas_rearme(N=200):
    CC = np.zeros((N, 2))
    k = np.arange(N)
    CC[:, 0] = np.where((k >= 60) & (k < 80), 400.0, np.where(k >= 80, 20.0, 0.0))
    CC[:, 1] = np.where(k >= 30, -100.0, 0.0)
    return CC


def reproducir(b, CC, modo, rm, Ts=0.05, h=0.002):
    mm = round(Ts / h); N = len(CC)
    V = np.zeros((N, 2)); R = np.zeros((N, NREG))
    for j in range((N - 1) * mm + 1):
        k = j // mm
        v, reg = b.paso(CC[k, 0], CC[k, 1], modo, rm, j * h)
        if j % mm == 0:
            V[k] = v; R[k] = reg
    return V, R


def exportar(agente=None, config=None):
    os.makedirs(SALIDA, exist_ok=True)
    pnom, pol, lqr = nucleos(agente, config)
    open(os.path.join(SALIDA, 'aero2_dqn_2gdl.m'), 'w', encoding='utf-8').write(codigo_dqn('aero2_dqn_2gdl', pol, AJUSTES))
    open(os.path.join(SALIDA, 'aero2_lqr_2gdl.m'), 'w', encoding='utf-8').write(codigo_lqr('aero2_lqr_2gdl', lqr, AJUSTES))
    open(os.path.join(SALIDA, 'aero2_manual_2gdl.m'), 'w', encoding='utf-8').write(codigo_manual('aero2_manual_2gdl', AJUSTES))
    datos = {}
    for i, (nombre, tipo, modo, rm, T, sy) in enumerate(CASOS):
        b = bloques(pol, lqr)[tipo]
        S = simular(b, pnom, modo, rm, T, sy, semilla=10 + i)
        datos[f'caso{i + 1}'] = dict(funcion=nombre, modo=float(modo), ref_manual=np.array(rm, float), sy=sy, cuentas=S['CC'], V=S['V'], registro=S['R'], Ts=0.05)
        R = S['R']
        print(f'{nombre} modo {modo} (guinada del Aero {"invertida" if sy < 0 else "normal"}): signo detectado {R[-1, 9]:+.0f}, paro {np.max(R[:, 8]):.0f} (al final {R[-1, 8]:.0f}), |V| max {np.max(np.abs(S["V"])):.1f} V')
    for j, (nombre, tipo) in enumerate((('aero2_dqn_2gdl', 'dqn'), ('aero2_lqr_2gdl', 'lqr'))):
        CC = cuentas_rearme()
        V, R = reproducir(bloques(pol, lqr)[tipo], CC, 3, (5.0, 30.0))
        datos[f'caso{len(CASOS) + j + 1}'] = dict(funcion=nombre, modo=3.0, ref_manual=np.array([5.0, 30.0]), sy=1.0, cuentas=CC, V=V, registro=R, Ts=0.05)
        print(f'{nombre} rearme sintetico: paro maximo {np.max(R[:, 8]):.0f}, al final {R[-1, 8]:.0f}, fase final {R[-1, 7]:.0f}, |V| final {np.max(np.abs(V[-1])):.2f} V')
    datos['episodio'] = pol['episodio']
    savemat(os.path.join(SALIDA, 'prueba_bloque_2gdl.mat'), datos, oned_as='column')
    verificacion(pnom, pol, lqr)


def verificacion(pnom, pol, lqr):
    p = dict(pnom, pruido=0.0, sigF=0.0)
    datos = {}
    casos = [('aero2_dqn_2gdl', 'dqn', 1, (0.0, 0.0), 82.0, 1.0), ('aero2_dqn_2gdl', 'dqn', 1, (0.0, 0.0), 82.0, -1.0), ('aero2_dqn_2gdl', 'dqn', 2, (0.0, 0.0), 62.0, 1.0),
             ('aero2_lqr_2gdl', 'lqr', 1, (0.0, 0.0), 82.0, -1.0)]
    for i, (nombre, tipo, modo, rm, T, sy) in enumerate(casos):
        b = bloques(pol, lqr)[tipo]
        S = simular(b, p, modo, rm, T, sy, ruido=False)
        datos[f'caso{i + 1}'] = dict(funcion=nombre, modo=float(modo), ref_manual=np.array(rm, float), sy=sy, T=T, X=S['X'], V=S['V'], registro=S['R'])
    savemat(os.path.join(m.RAIZ, 'matlab', 'gemelo2', 'verificacion_2gdl.mat'), datos, oned_as='column')


if __name__ == '__main__':
    exportar(sys.argv[1] if len(sys.argv) > 1 else None, sys.argv[2] if len(sys.argv) > 2 else None)
