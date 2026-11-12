function C = gemelo_constantes(p)
cs = p.Dt*p.kf*p.rho*(1 + p.rinv)/2;
ca = p.Dt*p.kf*p.rho*(1 - p.rinv)/2;
C = [p.kt/(p.Rm*p.Jeq), (p.kt*p.km/p.Rm + p.kv)/p.Jeq, p.kq*p.rho/p.Jeq, p.Vd, cs*p.g0, ca*p.g0, cs*p.g1, ca*p.g1, 1/p.Jp, p.Dp, p.ka, p.Ksp, p.tc, p.th0];
end
