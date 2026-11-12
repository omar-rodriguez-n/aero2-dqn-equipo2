function [o, r, fin, ls] = aero2_step(a, ls, cfg)
p = ls.p;
if strncmp(cfg.modo, 'incremental', 11)
    un = min(max(ls.u + a, -p.Vmax), p.Vmax);
else
    un = a;
end
du = un - ls.u;
ls.u = un;
if p.retardo > 0
    ua = ls.uant;
else
    ua = un;
end
ls.uant = un;
ls.x = aero2_paso(ls.x, ua, ls.td(ls.k), p, cfg.Ts);
ls.k = ls.k + 1;
thn = round(ls.x(1)/p.q)*p.q;
ls.west = (thn - ls.thm)/cfg.Ts;
ls.thm = thn;
e = ls.ref(ls.k) - ls.thm;
if any(strcmp(cfg.modo, {'absoluto_integral', 'incremental_integral'}))
    ls.z = min(max(ls.z + e*cfg.Ts, -3*cfg.zn), 3*cfg.zn);
end
r = recompensa_dqn(e, ls.west, du, ls.u, cfg, cfg.Vmax);
fin = abs(ls.x(1)) > cfg.thlim;
if fin
    r = r - cfg.pterm;
end
o = observacion_dqn(cfg, e, ls.west, ls.ref(ls.k), ls.u, ls.z);
end
