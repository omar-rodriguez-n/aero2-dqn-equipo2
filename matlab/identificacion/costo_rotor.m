function J = costo_rotor(tm, ven, p, Ts)
p.tm = tm;
J = 0;
for i = 1:numel(ven)
    v = ven{i};
    x = [v.x0; aero2_par_rotor(v.uprev, p)];
    e = 0;
    for k = 1:numel(v.u)
        e = e + (x(1) - v.th(k))^2;
        x = aero2_paso(x, v.u(k), 0, p, Ts, 1);
    end
    J = J + e;
end
end
