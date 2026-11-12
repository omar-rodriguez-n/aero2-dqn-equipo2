r = configurar();
S = senales_identificacion();
Ts_hw = 0.002;
save(fullfile(r.datos, 'senales_identificacion.mat'), 'S', 'Ts_hw');
nombres = {'E1', 'E2', 'E3', 'E4'};
f = figure('Position', [100 100 900 700]);
for i = 1:4
    E = S.(nombres{i});
    [u, t] = muestrear_senal(E.cambios, E.T, 0.01);
    subplot(4, 1, i);
    stairs(t, u, 'LineWidth', 1.2);
    ylabel('u [V]');
    title(sprintf('%s: %s (%.0f s)', nombres{i}, E.descripcion, E.T));
    grid on;
end
xlabel('t [s]');
estilo_figura(f);
guardar_figura(f, fullfile(r.img, 'ident_senales.png'));
fprintf('Duracion total de los experimentos: %.1f min\n', (S.E1.T + S.E2.T + S.E3.T + S.E4.T)/60);
