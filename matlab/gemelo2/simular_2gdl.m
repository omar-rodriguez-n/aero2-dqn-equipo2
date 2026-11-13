function S = simular_2gdl(controlador, nombre_escenario, p, graficar)
if nargin < 2 || isempty(nombre_escenario)
    nombre_escenario = 'seguimiento';
end
if nargin < 3 || isempty(p)
    p = gemelo2_config();
end
if nargin < 4
    graficar = nargout == 0;
end
Ts = 0.05;
n = 5;
h = Ts/n;
e = gemelo2_escenario(nombre_escenario, Ts);
f = str2func(controlador);
clear(controlador);
C = gemelo2_constantes(p);
nd = min(max(round(p.retardo/h), 0), 2*n);
N = numel(e.refp) - 1;
x = zeros(6, 1);
u = [0; 0]; va = u; vb = u;
X = zeros(N + 1, 6); U = zeros(N + 1, 2); P = zeros(N + 1, 1);
for k = 1:N
    cc = round(x(1)/p.qp);
    cg = round(x(3)/p.qy);
    if k == 1
        cc = 0; cg = 0;
    end
    [V, u, paro] = f(cc, cg, e.refp(k)*180/pi, e.refy(k)*180/pi, 1, (k - 1)*Ts);
    U(k, :) = u'; P(k) = paro;
    for j = 0:n - 1
        if j >= nd
            v = u;
        elseif j + n >= nd
            v = va;
        else
            v = vb;
        end
        x = gemelo2_rk4(x, v(1), v(2), e.tdp(k), e.tdy(k), C, h);
    end
    vb = va; va = u;
    X(k + 1, :) = x';
end
U(N + 1, :) = U(N, :);
clear(controlador);
S.t = e.t; S.theta = X(:, 1); S.psi = X(:, 3); S.u = U; S.X = X; S.paro = P; S.esc = e;
if graficar
    figure('Name', sprintf('%s: %s en el gemelo de 2 GDL', controlador, nombre_escenario));
    subplot(4, 1, 1); stairs(e.t, e.refp*180/pi, '--k'); hold on; plot(e.t, S.theta*180/pi, 'LineWidth', 1.5); ylabel('\theta [deg]'); grid on;
    title(sprintf('%s, escenario %s', strrep(controlador, '_', ' '), nombre_escenario));
    subplot(4, 1, 2); stairs(e.t, e.refy*180/pi, '--k'); hold on; plot(e.t, S.psi*180/pi, 'LineWidth', 1.5); ylabel('\psi [deg]'); grid on;
    subplot(4, 1, 3); stairs(e.t, S.u(:, 1)); ylabel('V0 [V]'); grid on;
    subplot(4, 1, 4); stairs(e.t, S.u(:, 2)); ylabel('V1 [V]'); xlabel('t [s]'); grid on;
end
end
