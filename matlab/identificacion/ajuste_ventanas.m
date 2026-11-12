function F = ajuste_ventanas(d, p, Ts, Tv)
n = round(Tv/Ts);
w = gradient(movmean(d.theta, 7), Ts);
y = [];
yh = [];
for k0 = 1:n:numel(d.u) - n
    x = [d.theta(k0); w(k0); aero2_par_rotor(d.u(max(k0-1, 1)), p)];
    for k = k0:k0 + n - 1
        y(end+1, 1) = d.theta(k);
        yh(end+1, 1) = x(1);
        x = aero2_paso(x, d.u(k), 0, p, Ts, 1);
    end
end
F = ajuste_fit(y, yh);
end
