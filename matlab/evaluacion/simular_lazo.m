function S = simular_lazo(c, p, esc, Ts, thlim)
if nargin < 5
    thlim = 60*pi/180;
end
if isfield(p, 'tipo') && strcmp(p.tipo, 'gemelo')
    S = gemelo_lazo(c, p, esc, Ts, thlim);
    return
end
N = numel(esc.ref) - 1;
x = [esc.x0; 0; aero2_par_rotor(esc.u0, p)];
thm = round(esc.x0/p.q)*p.q;
west = 0;
u = esc.u0;
uant = u;
S.t = esc.t;
S.ref = esc.ref;
S.th = zeros(N + 1, 1);
S.w = zeros(N + 1, 1);
S.west = zeros(N + 1, 1);
S.u = zeros(N + 1, 1);
S.a = zeros(N + 1, 1);
S.th(1) = x(1);
S.u(1) = u;
n = N + 1;
for k = 1:N
    [u, c, a] = paso_controlador(c, thm, west, esc.ref(k), u);
    if p.retardo > 0
        ua = uant;
    else
        ua = u;
    end
    uant = u;
    x = aero2_paso(x, ua + esc.dv(k), esc.td(k), p, Ts);
    thn = round(x(1)/p.q)*p.q;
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
    if abs(x(1)) > thlim
        n = k + 1;
        break
    end
end
campos = {'t', 'ref', 'th', 'w', 'west', 'u', 'a'};
for i = 1:numel(campos)
    S.(campos{i}) = S.(campos{i})(1:n);
end
S.refc = esc.ref;
S.pert = esc.td(1:n) ~= 0 | esc.dv(1:n) ~= 0;
end
