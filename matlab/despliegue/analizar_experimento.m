r = configurar();
Ts = 0.05;
pnom = parametros_aero2('auto');
col = colores_galaxia();
lista = dir(fullfile(r.datos, 'EXP_*.mat'));
if isempty(lista)
    error('No hay corridas EXP_*.mat en %s', r.datos);
end
mapa = {'dqn', 'propuesto'; 'dqndr', 'propuesto_dr'};
filas = {};
for i = 1:numel(lista)
    s = load(fullfile(r.datos, lista(i).name), 'c');
    c = s.c;
    partes = strsplit(strrep(lista(i).name, '.mat', ''), '_');
    tipo = partes{end-1};
    escenario = strjoin(partes(2:end-2), '_');
    t = c.t - c.t(1);
    esc.nombre = escenario;
    esc.t = t;
    esc.ref = c.ref;
    esc.td = zeros(size(t));
    esc.dv = c.dv;
    esc.x0 = c.theta(1);
    esc.u0 = 0;
    if strcmp(tipo, 'rei')
        ctrl = crear_controlador('rei', disenar_rei(pnom, Ts), pnom);
        etiqueta = 'RE+I';
    else
        a = load(fullfile(r.resultados, ['agente_' mapa{strcmp(mapa(:, 1), tipo), 2} '.mat']), 'pol');
        ctrl = crear_controlador('dqn', a.pol, pnom);
        etiqueta = upper(tipo);
    end
    Ssim = simular_lazo(ctrl, pnom, esc, Ts);
    Sreal.t = t;
    Sreal.th = c.theta;
    Sreal.u = c.u;
    Sreal.refc = c.ref;
    Sreal.pert = c.dv ~= 0;
    Sreal.w = c.west;
    mr = metricas(Sreal, Ts);
    ms = metricas(Ssim, Ts);
    filas(end+1, :) = {strrep(escenario, '_', ' '), etiqueta, sprintf('%.1f / %.1f', mr.IAE, ms.IAE), sprintf('%.2f / %.2f', mr.ess, ms.ess), ...
        sprintf('%.1f / %.1f', mr.Mp, ms.Mp), sprintf('%.2f / %.2f', mr.dmax, ms.dmax), sprintf('%.0f / %.0f', mr.TV, ms.TV), sprintf('%d', any(c.paro > 0))};
    f = figure('Position', [100 100 1000 720]);
    subplot(3, 1, 1);
    stairs(t, c.ref*180/pi, '--', 'Color', col.ref); hold on;
    plot(t, c.theta*180/pi, 'Color', col.medido, 'LineWidth', 1.5);
    plot(Ssim.t, Ssim.th*180/pi, 'Color', col.dqn, 'LineWidth', 1.2);
    ylabel('\theta [deg]'); grid on;
    legend('\theta_{ref}', 'planta real', 'simulacion', 'Location', 'best');
    title(sprintf('%s con %s: planta real contra simulacion', strrep(escenario, '_', ' '), etiqueta));
    subplot(3, 1, 2);
    plot(t, c.west*180/pi, 'Color', col.medido, 'LineWidth', 1.1); hold on;
    plot(Ssim.t, Ssim.west*180/pi, 'Color', col.dqn, 'LineWidth', 1.0);
    ylabel('d\theta/dt estimada [deg/s]'); grid on;
    subplot(3, 1, 3);
    stairs(t, c.u, 'Color', col.medido, 'LineWidth', 1.1); hold on;
    stairs(Ssim.t, Ssim.u, 'Color', col.dqn, 'LineWidth', 1.0);
    ylabel('u [V]'); xlabel('t [s]'); grid on;
    estilo_figura(f);
    guardar_figura(f, fullfile(r.img, ['exp_' strrep(lista(i).name, '.mat', '') '.png']));
end
escribir_tabla_md(fullfile(r.tablas, 'experimentos.md'), {'Escenario', 'Controlador', 'IAE real / sim', 'e_ss real / sim [deg]', 'Mp real / sim [%]', 'Desv. pert. real / sim [deg]', 'TV real / sim [V]', 'Paro'}, filas);
disp(filas);
