function pl = gemelo_modelo_lineal(p, th_op)
if nargin < 2
    th_op = 20*pi/180;
end
u = gemelo_voltaje_para(th_op + p.th0, p);
K = gemelo_par_estatico(u, p)/u;
pl.Jp = p.Jp;
pl.Ksp = p.Ksp;
pl.Dp = p.Dp + p.ka*(abs(gemelo_rotor_ss(u, p)) + abs(gemelo_rotor_ss(-u, p)));
pl.Kp = K;
pl.Kn = K;
pl.u_op = u;
end
