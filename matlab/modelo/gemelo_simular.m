function X = gemelo_simular(u, p, Ts, x0, td)
n = 5;
if nargin < 4 || isempty(x0)
    x0 = [0; 0; 0; 0];
end
if nargin < 5
    td = zeros(size(u));
end
C = gemelo_constantes(p);
nd = gemelo_retardo(p, Ts, n);
h = Ts/n;
N = numel(u);
X = zeros(N + 1, 4);
x = x0(:);
X(1, :) = x';
v1 = u(1);
v2 = u(1);
for k = 1:N
    v = min(max(u(k), -p.Vmax), p.Vmax);
    x = gemelo_avanzar(x, v, v1, v2, td(k), C, h, n, nd);
    v2 = v1;
    v1 = v;
    X(k + 1, :) = x';
end
end
