function [o, ls] = aero2_reset(cfg, pnom)
p = muestrear_planta(pnom, cfg.dr);
N = round(cfg.T/cfg.Ts);
ref = zeros(N + 1, 1);
k = 1;
v = (2*rand - 1)*cfg.refmax;
while k <= N + 1
    L = floor((cfg.retencion(1) + rand*(cfg.retencion(2) - cfg.retencion(1)))/cfg.Ts);
    ref(k:min(k + L - 1, N + 1)) = v;
    k = k + L;
    v = (2*rand - 1)*cfg.refmax;
end
td = zeros(N + 1, 1);
if rand < cfg.pdist
    k0 = randi(N);
    L = floor((1 + 7*rand)/cfg.Ts);
    td(k0:min(k0 + L - 1, N + 1)) = (2*rand - 1)*cfg.tdmax;
end
th0 = (2*rand - 1)*cfg.th0max;
if strncmp(cfg.modo, 'incremental', 11)
    u0 = (2*rand - 1)*cfg.u0frac*p.Vmax;
else
    u0 = 0;
end
ls.p = p;
ls.ref = ref;
ls.td = td;
ls.x = [th0; 0; aero2_par_rotor(u0, p)];
ls.thm = round(th0/p.q)*p.q;
ls.west = 0;
ls.u = u0;
ls.uant = u0;
ls.z = 0;
ls.k = 1;
o = observacion_dqn(cfg, ref(1) - ls.thm, 0, ref(1), u0, 0);
end
