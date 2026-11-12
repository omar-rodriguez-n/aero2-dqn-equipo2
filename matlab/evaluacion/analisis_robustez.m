r = configurar();
Ts = 0.05;
pnom = parametros_aero2('auto');
[C, nombres, colores] = cargar_controladores(r, pnom, Ts);
E = escenarios(Ts);
esc = E(1);
col = colores_galaxia();
claves = {'Jp', 'Dp', 'Ksp', 'Kp', 'Vmax'};
rng(2026);
nc = numel(C);
nmc = 200;
esquinas = dec2bin(0:2^numel(claves) - 1) - '0';
esquinas = 2*esquinas - 1;
muestras = [esquinas; 2*rand(nmc, numel(claves)) - 1];
nm = size(muestras, 1);
IAE = zeros(nm, nc);
ESS = zeros(nm, nc);
MP = zeros(nm, nc);
f1 = figure('Position', [100 100 1000 300*nc]);
for ic = 1:nc
    S0 = simular_lazo(C{ic}, pnom, esc, Ts);
    m0(ic) = metricas(S0, Ts);
    subplot(nc, 1, ic);
    stairs(esc.t, esc.ref*180/pi, '--', 'Color', col.ref); hold on;
    for j = 1:nm
        p = variar_parametros(pnom, claves, 0.02*muestras(j, :));
        S = simular_lazo(C{ic}, p, esc, Ts);
        m = metricas(S, Ts);
        IAE(j, ic) = m.IAE;
        ESS(j, ic) = m.essmax;
        MP(j, ic) = m.Mp;
        if j <= size(esquinas, 1)
            plot(S.t, S.th*180/pi, 'Color', colores{ic}, 'LineWidth', 0.6);
        end
    end
    ylabel('\theta [deg]'); grid on;
    title(sprintf('%s: 32 esquinas del hipercubo \\pm2%%', nombres{ic}));
end
xlabel('t [s]');
estilo_figura(f1);
guardar_figura(f1, fullfile(r.img, 'rob_trayectorias.png'));

f2 = figure('Position', [100 100 1000 420]);
metr = {IAE, ESS};
etq = {'IAE [deg s]', 'e_{ss,max} [deg]'};
for k = 1:2
    subplot(1, 2, k);
    for ic = 1:nc
        v = metr{k}(:, ic);
        plot(ic + 0.25*(rand(nm, 1) - 0.5), v, '.', 'Color', colores{ic}, 'MarkerSize', 7); hold on;
        plot(ic + [-0.3 0.3], [1 1]*mean(v), '-', 'Color', col.ref, 'LineWidth', 2);
    end
    set(gca, 'XTick', 1:nc, 'XTickLabel', nombres, 'XLim', [0.5 nc + 0.5]);
    ylabel(etq{k}); grid on;
    title(sprintf('%s con variaciones de \\pm2%% (%d casos)', etq{k}, nm));
end
estilo_figura(f2);
guardar_figura(f2, fullfile(r.img, 'rob_2pct.png'));

filas = {};
for ic = 1:nc
    filas(end+1, :) = {nombres{ic}, sprintf('%.1f', m0(ic).IAE), sprintf('%.1f', mean(IAE(:, ic))), sprintf('%.1f - %.1f', min(IAE(:, ic)), max(IAE(:, ic))), ...
        sprintf('%+.1f', 100*(max(IAE(:, ic))/m0(ic).IAE - 1)), sprintf('%.2f', m0(ic).essmax), sprintf('%.2f', max(ESS(:, ic))), sprintf('%.1f', max(MP(:, ic)))};
end
escribir_tabla_md(fullfile(r.tablas, 'robustez_2pct.md'), {'Controlador', 'IAE nominal', 'IAE medio', 'IAE min - max', 'Peor cambio IAE [%]', 'e_ss,max nominal [deg]', 'e_ss,max peor [deg]', 'Mp peor [%]'}, filas);

sens = zeros(numel(claves), 2, nc);
for ic = 1:nc
    for k = 1:numel(claves)
        for s = [-1 1]
            v = zeros(1, numel(claves));
            v(k) = 0.02*s;
            m = metricas(simular_lazo(C{ic}, variar_parametros(pnom, claves, v), esc, Ts), Ts);
            sens(k, (s + 3)/2, ic) = 100*(m.IAE/m0(ic).IAE - 1);
        end
    end
end
f3 = figure('Position', [100 100 1000 380]);
for ic = 1:nc
    subplot(1, nc, ic);
    b = bar(sens(:, :, ic));
    set(b(1), 'FaceColor', 0.5*colores{ic} + 0.5*col.ejes);
    set(b(2), 'FaceColor', colores{ic});
    set(gca, 'XTickLabel', claves);
    ylabel('\Delta IAE [%]'); grid on;
    title(nombres{ic});
    legend('-2 %', '+2 %', 'Location', 'best');
end
estilo_figura(f3);
guardar_figura(f3, fullfile(r.img, 'rob_sensibilidad.png'));

niveles = [0.02 0.05 0.10 0.20 0.30];
nb = 60;
resumen = zeros(numel(niveles), 4, nc);
for il = 1:numel(niveles)
    U = 2*rand(nb, numel(claves)) - 1;
    for ic = 1:nc
        v = zeros(nb, 3);
        for j = 1:nb
            m = metricas(simular_lazo(C{ic}, variar_parametros(pnom, claves, niveles(il)*U(j, :)), esc, Ts), Ts);
            v(j, :) = [m.IAE, m.essmax, m.completo];
        end
        resumen(il, :, ic) = [mean(v(:, 1)), max(v(:, 1)), max(v(:, 2)), 100*mean(v(:, 3))];
    end
end
f4 = figure('Position', [100 100 1000 420]);
subplot(1, 2, 1);
for ic = 1:nc
    plot(100*niveles, squeeze(resumen(:, 1, ic)), '-o', 'Color', colores{ic}, 'MarkerFaceColor', colores{ic}, 'LineWidth', 1.6); hold on;
    plot(100*niveles, squeeze(resumen(:, 2, ic)), '--', 'Color', colores{ic}, 'LineWidth', 1.0);
end
xlabel('Variacion maxima de parametros [%]'); ylabel('IAE [deg s] (media y peor caso)'); grid on;
legend(reshape([nombres; strcat(nombres, ' (peor)')], 1, []), 'Location', 'northwest');
subplot(1, 2, 2);
for ic = 1:nc
    plot(100*niveles, squeeze(resumen(:, 3, ic)), '-o', 'Color', colores{ic}, 'MarkerFaceColor', colores{ic}, 'LineWidth', 1.6); hold on;
end
xlabel('Variacion maxima de parametros [%]'); ylabel('Peor e_{ss,max} [deg]'); grid on;
estilo_figura(f4);
guardar_figura(f4, fullfile(r.img, 'rob_barrido.png'));
filas = {};
for ic = 1:nc
    for il = 1:numel(niveles)
        filas(end+1, :) = {nombres{ic}, sprintf('%.0f', 100*niveles(il)), sprintf('%.1f', resumen(il, 1, ic)), sprintf('%.1f', resumen(il, 2, ic)), sprintf('%.2f', resumen(il, 3, ic)), sprintf('%.0f', resumen(il, 4, ic))};
    end
end
escribir_tabla_md(fullfile(r.tablas, 'robustez_barrido.md'), {'Controlador', 'Variacion [%]', 'IAE medio', 'IAE peor', 'e_ss,max peor [deg]', 'Episodios completos [%]'}, filas);
save(fullfile(r.resultados, 'robustez.mat'), 'IAE', 'ESS', 'MP', 'muestras', 'sens', 'resumen', 'niveles', 'nombres');

