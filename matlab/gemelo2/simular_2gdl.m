function S = simular_2gdl(controlador, modo, ref_manual, T, sy, p, graficar)
if nargin < 1 || isempty(controlador)
    controlador = 'aero2_dqn_2gdl';
end
if nargin < 2 || isempty(modo)
    modo = 1;
end
if nargin < 3 || isempty(ref_manual)
    ref_manual = [0 0];
end
if nargin < 4 || isempty(T)
    T = 82;
end
if nargin < 5 || isempty(sy)
    sy = 1;
end
if nargin < 6 || isempty(p)
    p = gemelo2_config();
    p.pruido = 0;
    p.sigF = 0;
end
if nargin < 7
    graficar = nargout == 0;
end
Ts = 0.05;
n = 5;
h = Ts/n;
f = str2func(controlador);
clear(controlador);
C = gemelo2_constantes(p);
nd = min(max(round(p.retardo/h), 0), 2*n);
N = round(T/Ts);
x = zeros(6, 1);
va = [0; 0];
vb = [0; 0];
X = zeros(N + 1, 6);
V = zeros(N + 1, 2);
R = zeros(N + 1, 10);
for k = 0:N
    t = k*Ts;
    cc = round(x(1)/p.qp);
    cg = round(sy*x(3)/p.qy);
    [v, reg] = f(cc, cg, modo, ref_manual, t);
    X(k + 1, :) = x';
    V(k + 1, :) = v';
    R(k + 1, :) = reg';
    if k == N
        break;
    end
    for j = 0:n - 1
        if j >= nd
            u = v;
        elseif j + n >= nd
            u = va;
        else
            u = vb;
        end
        x = gemelo2_rk4(x, u(1), u(2), 0, 0, C, h);
    end
    vb = va;
    va = v;
end
clear(controlador);
S.t = (0:N)'*Ts;
S.X = X;
S.V = V;
S.registro = R;
if graficar
    graficar_registro([S.t, R], sprintf('%s en el gemelo, modo %d', strrep(controlador, '_', ' '), modo));
end
end
