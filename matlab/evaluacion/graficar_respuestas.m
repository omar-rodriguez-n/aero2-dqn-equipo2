function graficar_respuestas(Ss, nombres, colores, titulo, archivo)
col = colores_galaxia();
d = 180/pi;
f = figure('Position', [100 100 1000 720 + 100*(numel(Ss) > 3)]);
subplot(3, 1, 1);
stairs(Ss{1}.t, Ss{1}.refc(1:numel(Ss{1}.t))*d, '--', 'Color', col.ref, 'LineWidth', 1.1); hold on;
for i = 1:numel(Ss)
    plot(Ss{i}.t, Ss{i}.th*d, 'Color', colores{i}, 'LineWidth', 1.5);
end
ylabel('\theta [deg]'); grid on;
if numel(Ss) > 3
    legend([{'\theta_{ref}'}, nombres], 'Location', 'southoutside', 'Orientation', 'horizontal', 'NumColumns', 3);
else
    legend([{'\theta_{ref}'}, nombres], 'Location', 'best');
end
title(titulo);
subplot(3, 1, 2);
for i = 1:numel(Ss)
    plot(Ss{i}.t, Ss{i}.w*d, 'Color', colores{i}, 'LineWidth', 1.2); hold on;
end
ylabel('d\theta/dt [deg/s]'); grid on;
subplot(3, 1, 3);
for i = 1:numel(Ss)
    stairs(Ss{i}.t, Ss{i}.u, 'Color', colores{i}, 'LineWidth', 1.1); hold on;
end
ylabel('u [V]'); xlabel('t [s]'); grid on;
estilo_figura(f);
guardar_figura(f, archivo);
end
