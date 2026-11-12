function S = gemelo_lazo(c, p, esc, Ts, thlim)
if nargin < 5
    thlim = 60*pi/180;
end
n = 5;
N = numel(esc.ref) - 1;
C = gemelo_constantes(p);
nd = gemelo_retardo(p, Ts, n);
h = Ts/n;
u = esc.u0;
x = [esc.x0; 0; gemelo_rotor_ss(u, p); gemelo_rotor_ss(-u, p)];
thm = round(esc.x0/p.q)*p.q;
west = 0;
v1 = u;
v2 = u;
kr = exp(-Ts/max(p.tauF, 1e-3));
sr = p.sigF*sqrt(1 - kr^2);
nr = [0 0];
S.t = esc.t;
S.ref = esc.ref;
S.th = zeros(N + 1, 1);
S.w = zeros(N + 1, 1);
S.west = zeros(N + 1, 1);
S.u = zeros(N + 1, 1);
S.a = zeros(N + 1, 1);
S.wr = zeros(N + 1, 2);
S.th(1) = x(1);
S.u(1) = u;
S.wr(1, :) = x(3:4)';
m = N + 1;
for k = 1:N
    [u, c, a] = paso_controlador(c, thm, west, esc.ref(k), u);
    v = min(max(u + esc.dv(k), -c.Vsat), c.Vsat);
    tn = 0;
    if sr > 0
        nr = kr*nr + sr*randn(1, 2);
        tn = nr(1)*(C(5)*x(3)*abs(x(3)) + C(6)*x(3)^2) - nr(2)*(C(7)*x(4)*abs(x(4)) + C(8)*x(4)^2);
    end
    x = gemelo_avanzar(x, v, v1, v2, esc.td(k) + tn, C, h, n, nd);
    v2 = v1;
    v1 = v;
    thn = round(x(1)/p.q)*p.q;
    if p.pruido > 0 && rand < p.pruido
        thn = thn + p.q*sign(rand - 0.5);
    end
    west = (thn - thm)/Ts;
    thm = thn;
    if strcmp(c.tipo, 'dqn') && any(strcmp(c.pol.modo, {'absoluto_integral', 'incremental_integral'}))
        c.z = min(max(c.z + (esc.ref(k + 1) - thm)*Ts, -3*c.pol.zn), 3*c.pol.zn);
    end
    S.th(k + 1) = x(1);
    S.w(k + 1) = x(2);
    S.west(k + 1) = west;
    S.u(k + 1) = u;
    S.a(k + 1) = a;
    S.wr(k + 1, :) = x(3:4)';
    if abs(x(1)) > thlim
        m = k + 1;
        break
    end
end
campos = {'t', 'ref', 'th', 'w', 'west', 'u', 'a'};
for i = 1:numel(campos)
    S.(campos{i}) = S.(campos{i})(1:m);
end
S.wr = S.wr(1:m, :);
S.refc = esc.ref;
S.pert = esc.td(1:m) ~= 0 | esc.dv(1:m) ~= 0;
end
