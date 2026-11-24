function [V, registro] = aero2_lqr_2gdl(cuentas_cab, cuentas_gui, modo, ref_manual, t)
signo_guinada = 1;
Vsat = 12;
paro_cabeceo_grados = 40;
paro_guinada_grados = 250;
Ts = 0.050000000000000003;
espera = 1;
rampa = 1;
Vdet = 12;
umbral_grados = 8;
tdet = 4;
dpert = 2.5;
refp_max = 20;
kpd = 25;
kdd = 8;
V0det = 8;
rearme = 1;
rearme_cab = 10;
rearme_vcab = 20;
rearme_gui = 200;
rearme_vgui = 30;
rearme_t = 1.5;
rearme_max = 20;
vref_cab = 15;
vref_gui = 20;
sec_p = [0 10 10 -10 -10 15 15 0 0];
sec_y = [0 0 40 40 -40 -40 0 0 0];
vlin = 10;
tf = 0.25;
zlim = 0.5;
K = [0.021597440401745743 0.029558642433573295 -3.2368055730147445e-13 -2.9874866711410181e-13 0.0043125502906889747 -3.464742785556187e-14;
    -7.2788846702354927e-14 -2.5979196962582642e-13 0.024707760653117101 0.020269385686025192 -1.9898479645493301e-14 0.0027682032273322189];
Ksp = 0.0040108000000000001;
th0 = -0.035527900000000001;
kp = 0.47308860000000003;
ky = 0;
g0 = 1.1595609;
g1 = 0.68000000000000005;
pr = [0.16800000000000001 3.7299999999999999e-06 0.76000000000000001 0.63744109999999998 0.042000000000000003 0.042000000000000003 8.4000000000000004 8.4289999999999994e-05 4.9149999999999997e-07 0.29999999999999999 0.79000000000000004];
persistent fase signo dir psi_ini v1d t_lim parado modo_ant t_ini t_esc th_ant ps_ant u_ant zp zy refp refy dv t_sig v_ap primero filtro filtro_ok t_ok nre rpf ryf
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
            al = Ts/(Ts + tf);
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
            v_ap = [min(max(u_ant(1) + dv(1), -Vsat), Vsat); min(max(u_ant(2) + dv(2), -Vsat), Vsat)];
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
