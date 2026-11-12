function revisar_corrida(nombre)
r = configurar();
s = load(fullfile(r.datos, [nombre '.mat']), 'c');
c = s.c;
t = c.t - c.t(1);
d = 180/pi;
col = colores_galaxia();
f = figure('Position', [100 100 950 560]);
subplot(2, 1, 1);
plot(t, c.theta*d, 'Color', col.medido, 'LineWidth', 1.3); hold on;
if isfield(c, 'ref')
    stairs(t, c.ref*d, '--', 'Color', col.ref, 'LineWidth', 1.1);
end
ylabel('\theta [deg]'); grid on;
title(strrep(nombre, '_', ' '));
subplot(2, 1, 2);
stairs(t, c.u, 'Color', col.dqn, 'LineWidth', 1.1);
ylabel('u [V]'); xlabel('t [s]'); grid on;
estilo_figura(f);
k = find(c.paro > 0.5, 1);
paro = 'no';
if ~isempty(k)
    paro = sprintf('SI, en t = %.1f s', t(k));
end
fprintf('%s: %.1f s, %d muestras, theta de %.1f a %.1f deg, |u| max %.1f V, paro: %s\n', nombre, t(end), numel(t), min(c.theta)*d, max(c.theta)*d, max(abs(c.u)), paro);
end
