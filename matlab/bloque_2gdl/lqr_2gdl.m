function [V, u, paro, angulos_grados] = lqr_2gdl(cuentas_cab, cuentas_gui, ref_cab_grados, ref_gui_grados, habilitar, t)
signo_cabeceo = 1;
signo_guinada = 1;
signo_V0 = 1;
signo_V1 = 1;
paro_cabeceo_grados = 40;
paro_guinada_grados = 300;
Vsat = 8;
Ts = 0.050000000000000003;
vlin = 8;
tf = 0.40000000000000002;
zlim = 0.5;
K = [0.021227951507628528 0.029860297152979259 2.3394403564989335e-13 4.3475181692498424e-13 0.0043282287709745151 3.1359682780435314e-14;
    8.7656718772539903e-14 4.2042042208724567e-13 0.018926281341656834 0.028131850783644288 3.296401346170214e-14 0.0027448469224925012];
Ksp = 0.0073636999999999999;
th0 = -0.0058735000000000002;
kp = 0.51058999999999999;
ky = -1.26;
Dt = 0.16800000000000001;
kf = 3.7299999999999999e-06;
rho = 0.76000000000000001;
g0 = 0.81291999999999998;
g1 = 0.81000000000000005;
rinv = 0.69999999999999996;
kt = 0.042000000000000003;
km = 0.042000000000000003;
Rm = 8.4000000000000004;
kv = 8.4289999999999994e-05;
kq = 4.9149999999999997e-07;
Vd = 0.29999999999999999;
pr = [Dt kf rho rinv kt km Rm kv kq Vd];
persistent th_ant ps_ant u_ant zp zy filtro parado t_sig
theta = signo_cabeceo*2*pi/2880*double(cuentas_cab);
psi = signo_guinada*2*pi/4096*double(cuentas_gui);
angulos_grados = [theta; psi]*180/pi;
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
if abs(angulos_grados(1)) > paro_cabeceo_grados || abs(angulos_grados(2)) > paro_guinada_grados
    parado = true;
end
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
u = u_ant;
V = [signo_V0*u(1); signo_V1*u(2)];
paro = double(parado);
end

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
