function graficar_registro(D, titulo, G)
t = D(:, 1);
R = D(:, 2:end);
dt = median(diff(t));
w = max(1, round(0.05/dt));
th = R(:, 1);
ps = R(:, 2);
wth = [0; diff(th)]/dt;
wps = [0; diff(ps)]/dt;
wth = filter(ones(w, 1)/w, 1, wth);
wps = filter(ones(w, 1)/w, 1, wps);
morado = [0.62 0.52 1];
azul = [0.33 0.82 1];
gris = [0.85 0.85 0.95];
figure('Name', titulo, 'Color', [0.04 0.05 0.12], 'Position', [80 60 1100 820]);
ejes = zeros(5, 1);
ejes(1) = subplot(5, 1, 1);
stairs(t, R(:, 3), '--', 'Color', gris, 'LineWidth', 1.1); hold on;
plot(t, th, 'Color', morado, 'LineWidth', 1.6);
ylabel('\theta [deg]');
title(titulo, 'Color', 'w');
ejes(2) = subplot(5, 1, 2);
stairs(t, R(:, 4), '--', 'Color', gris, 'LineWidth', 1.1); hold on;
plot(t, ps, 'Color', morado, 'LineWidth', 1.6);
ylabel('\psi [deg]');
ejes(3) = subplot(5, 1, 3);
plot(t, wth, 'Color', morado); hold on;
plot(t, wps, 'Color', azul);
ylabel('velocidad [deg/s]');
legend({'d\theta/dt', 'd\psi/dt'}, 'TextColor', 'w', 'Color', [0.07 0.08 0.18]);
ejes(4) = subplot(5, 1, 4);
stairs(t, R(:, 5), 'Color', morado); hold on;
stairs(t, R(:, 6), 'Color', azul);
ylabel('V [V]');
legend({'V0 frontal', 'V1 trasero'}, 'TextColor', 'w', 'Color', [0.07 0.08 0.18]);
ejes(5) = subplot(5, 1, 5);
stairs(t, R(:, 8), 'Color', morado, 'LineWidth', 1.2); hold on;
stairs(t, R(:, 9), 'Color', [1 0.45 0.78], 'LineWidth', 1.2);
stairs(t, R(:, 10), 'Color', azul, 'LineWidth', 1.2);
ylabel('estado');
xlabel('t [s]');
legend({'fase', 'paro', 'signo'}, 'TextColor', 'w', 'Color', [0.07 0.08 0.18]);
if nargin >= 3 && ~isempty(G)
    axes(ejes(1)); plot(G.t, G.registro(:, 1), 'Color', azul, 'LineWidth', 1.1);
    legend({'referencia', 'Aero real', 'gemelo'}, 'TextColor', 'w', 'Color', [0.07 0.08 0.18]);
    axes(ejes(2)); plot(G.t, G.registro(:, 2), 'Color', azul, 'LineWidth', 1.1);
end
for i = 1:5
    set(ejes(i), 'Color', [0.07 0.08 0.18], 'XColor', gris, 'YColor', gris, 'GridColor', [0.4 0.42 0.62]);
    grid(ejes(i), 'on');
end
linkaxes(ejes, 'x');
end
