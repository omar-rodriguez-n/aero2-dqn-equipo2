function graficar_entrenamiento(curva, tabla, pol, cfg, archivo)
col = colores_galaxia();
f = figure('Position', [100 100 950 620]);
subplot(2, 1, 1);
plot(curva.episodio, curva.recompensa, 'Color', 0.45*col.dqn + 0.55*col.ejes, 'LineWidth', 0.6); hold on;
plot(curva.episodio, curva.promedio, 'Color', col.dqn, 'LineWidth', 2);
ok = ~isnan(curva.evaluacion);
plot(curva.episodio(ok), curva.evaluacion(ok), 'o', 'Color', col.medido, 'MarkerFaceColor', col.medido, 'MarkerSize', 4);
ylabel('Recompensa por episodio'); grid on;
legend('episodio', 'promedio movil (25)', 'evaluacion greedy', 'Location', 'southeast');
title(sprintf('Curva de aprendizaje: %s', strrep(cfg.nombre, '_', ' ')));
subplot(2, 1, 2);
semilogy(tabla(:, 1), tabla(:, 4), '-o', 'Color', col.rei, 'MarkerFaceColor', col.rei, 'MarkerSize', 4); hold on;
i = find(tabla(:, 1) == pol.episodio, 1);
semilogy(tabla(i, 1), tabla(i, 4), 'p', 'Color', col.dr, 'MarkerFaceColor', col.dr, 'MarkerSize', 14);
etiqueta = 'J_{val} = IAE + 20 e_{ss,max}';
if cfg.dr.activa
    etiqueta = 'J_{val} medio en 5 plantas';
end
xlabel('Episodio'); ylabel(etiqueta); grid on;
legend('puntos de control', 'seleccionado', 'Location', 'northeast');
estilo_figura(f);
guardar_figura(f, archivo);
end
