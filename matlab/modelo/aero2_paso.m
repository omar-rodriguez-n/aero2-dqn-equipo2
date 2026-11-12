function x = aero2_paso(x, u, td, p, Ts, n)
if nargin < 6
    n = 5;
end
h = Ts/n;
ts = aero2_par_rotor(u, p);
if p.tm > 1e-4
    a = exp(-h/p.tm);
    am = exp(-h/(2*p.tm));
    tr = x(3);
else
    a = 0;
    am = 0;
    tr = ts;
end
s = x(1:2);
for i = 1:n
    tmid = ts + (tr - ts)*am;
    tfin = ts + (tr - ts)*a;
    k1 = dinamica(s, tr, td, p);
    k2 = dinamica(s + 0.5*h*k1, tmid, td, p);
    k3 = dinamica(s + 0.5*h*k2, tmid, td, p);
    k4 = dinamica(s + h*k3, tfin, td, p);
    s = s + h/6*(k1 + 2*k2 + 2*k3 + k4);
    tr = tfin;
end
x = [s; tr];
end

function d = dinamica(z, trq, td, p)
d = [z(2); (trq - p.Dp*z(2) - p.Ksp*sin(z(1)) - p.tc*tanh(z(2)/0.02) + td)/p.Jp];
end
