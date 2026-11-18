function C = gemelo2_constantes(p)
bf = p.Dt*p.kf*p.rho;
cs = bf*(1 + p.rinv)/2;
ca = bf*(1 - p.rinv)/2;
if isfield(p, 'rinv1')
    r1 = p.rinv1;
else
    r1 = p.rinv;
end
cs1 = bf*(1 + r1)/2;
ca1 = bf*(1 - r1)/2;
C = [p.kt/(p.Rm*p.Jeq), (p.kt*p.km/p.Rm + p.kv)/p.Jeq, p.kq*p.rho/p.Jeq, p.Vd, cs*p.g0, ca*p.g0, cs1*p.g1, ca1*p.g1, 1/p.Jp, p.Dp, p.ka, p.Ksp, p.tc, p.th0, ...
    p.Jy0, p.Jc, p.Dy, p.tcy, p.kay, p.kp, p.ky, p.cg, p.Jeq, -10, 10, 0, 0];
if isfield(p, 'ktope')
    C(24:27) = [p.tope_inf, p.tope_sup, p.ktope, p.ctope];
end
end
