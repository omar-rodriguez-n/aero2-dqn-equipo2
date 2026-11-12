r = configurar();
if ~exist('carpeta_datos', 'var')
    carpeta_datos = r.datos;
end
pre = '';
salida_modelo = 'modelo_identificado.mat';
if strcmp(carpeta_datos, r.sinteticos)
    pre = 'ensayo_';
    salida_modelo = 'modelo_ensayo.mat';
end
fprintf('Identificando con los datos de %s\n', carpeta_datos);
Ts = 0.01;
pnom = parametros_aero2('nominal');
Jp = 0.0232;
col = colores_galaxia();

D1 = cargar_experimentos(carpeta_datos, 'E1', Ts);
seg = {};
for i = 1:numel(D1)
    d = D1{i};
    w = gradient(movmean(d.theta, 7), Ts);
    apag = find(d.u(1:end-1) ~= 0 & d.u(2:end) == 0) + 1;
    for j = 1:numel(apag)
        k0 = apag(j) + round(0.5/Ts);
        k1 = find(d.u(k0:end) ~= 0, 1) + k0 - 2;
        if isempty(k1)
            k1 = numel(d.u);
        end
        if (k1 - k0)*Ts > 10
            seg{end+1} = struct('th', d.theta(k0:k1), 'x0', [d.theta(k0); w(k0)], 't', (0:k1-k0)'*Ts);
        end
    end
end
costo1 = @(z) costo_libre(z, seg, Ts);
z1 = fminsearch(costo1, log([pnom.Ksp/Jp, pnom.Dp/Jp, 1e-3]), optimset('MaxFunEvals', 600, 'TolX', 1e-5, 'Display', 'off'));
a0 = exp(z1(1));
a1 = exp(z1(2));
cc = exp(z1(3));
f = figure('Position', [100 100 900 300*numel(seg)]);
for i = 1:numel(seg)
    pl = p_normalizado(a0, a1, cc, 0, 0, 0, 0, 0, 0, 0, pnom);
    th = aero2_simular(zeros(size(seg{i}.th)), pl, Ts, seg{i}.x0);
    subplot(numel(seg), 1, i);
    plot(seg{i}.t, seg{i}.th*180/pi, 'Color', col.medido, 'LineWidth', 1.4); hold on;
    plot(seg{i}.t, th*180/pi, '--', 'Color', col.dqn, 'LineWidth', 1.4);
    ylabel('\theta [deg]'); grid on;
    legend('medido', 'modelo', 'Location', 'northeast');
    title(sprintf('E1 segmento %d  FIT = %.1f %%', i, ajuste_fit(seg{i}.th, th)));
end
xlabel('t [s]');
estilo_figura(f);
guardar_figura(f, fullfile(r.img, [pre 'ident_E1_oscilacion.png']));

D2 = cargar_experimentos(carpeta_datos, 'E2', Ts);
Tn = 2*pi/sqrt(max(a0 - (a1/2)^2, 1e-6));
U = [];
G = [];
for i = 1:numel(D2)
    d = D2{i};
    cambios = [1; find(diff(d.u) ~= 0) + 1; numel(d.u) + 1];
    for j = 1:numel(cambios) - 1
        k0 = cambios(j);
        k1 = cambios(j+1) - 1;
        L = k1 - k0 + 1;
        if L*Ts < 6
            continue
        end
        nper = max(1, min(2, floor((L*Ts - 1)/Tn)));
        nv = min(round(nper*Tn/Ts), L - round(1/Ts));
        U(end+1, 1) = d.u(k0);
        G(end+1, 1) = a0*sin(mean(d.theta(k1-nv+1:k1)));
    end
end
mp = U >= 0;
mn = U <= 0;
[kp, cp, dzp] = ajustar_rama(U(mp), G(mp), pnom.Vmax);
[kn, cn, dzn] = ajustar_rama(-U(mn), -G(mn), pnom.Vmax);
pl = p_normalizado(a0, a1, cc, kp, kn, cp, cn, dzp, dzn, 0, pnom);
uu = linspace(-pnom.Vmax, pnom.Vmax, 400)';
f = figure('Position', [100 100 800 450]);
plot(U, G*Jp*1e3, 'o', 'Color', col.medido, 'MarkerFaceColor', col.medido); hold on;
plot(uu, aero2_par_rotor(uu, pl)*Jp*1e3, 'Color', col.dqn, 'LineWidth', 2);
plot(uu, pnom.Kp*uu*1e3, '--', 'Color', col.ref, 'LineWidth', 1.2);
xlabel('u [V]'); ylabel('\tau_r [mN m]'); grid on;
legend('medido (J_p a_0 sin\theta_{ss})', 'mapa identificado', 'Cuadro 3: K_p u', 'Location', 'northwest');
title(sprintf('E2: zona muerta [%.2f, %.2f] V   K_+ = %.2e   K_- = %.2e N m/V', dzp, dzn, kp*Jp, kn*Jp));
estilo_figura(f);
guardar_figura(f, fullfile(r.img, [pre 'ident_E2_mapa.png']));

D3 = cargar_experimentos(carpeta_datos, 'E3', Ts);
ven = {};
for i = 1:numel(D3)
    d = D3{i};
    w = gradient(movmean(d.theta, 7), Ts);
    cam = find(diff(d.u) ~= 0) + 1;
    for j = 1:numel(cam)
        k0 = cam(j);
        k1 = min(k0 + round(2/Ts), numel(d.u));
        ven{end+1} = struct('u', d.u(k0:k1), 'th', d.theta(k0:k1), 'x0', [d.theta(k0); w(k0)], 'uprev', d.u(k0-1));
    end
end
costo3 = @(tm) costo_rotor(tm, ven, pl, Ts);
tm = fminbnd(costo3, 0.005, 0.5, optimset('TolX', 1e-4));
pl.tm = tm;

D4 = cargar_experimentos(carpeta_datos, 'E4', Ts);
d = D4{1};
th_id = aero2_simular(d.u, pl, Ts, [d.theta(1); 0]);
pn1 = pnom;
pn1.Jp = 1; pn1.Dp = pnom.Dp/pnom.Jp; pn1.Ksp = pnom.Ksp/pnom.Jp; pn1.Kp = pnom.Kp/pnom.Jp; pn1.Kn = pnom.Kn/pnom.Jp;
th_nom = aero2_simular(d.u, pn1, Ts, [d.theta(1); 0]);
fit_id = ajuste_fit(d.theta, th_id);
fit_nom = ajuste_fit(d.theta, th_nom);
fit5_id = ajuste_ventanas(d, pl, Ts, 5);
fit5_nom = ajuste_ventanas(d, pn1, Ts, 5);
f = figure('Position', [100 100 1000 550]);
subplot(2, 1, 1);
plot(d.t, d.theta*180/pi, 'Color', col.medido, 'LineWidth', 1.4); hold on;
plot(d.t, th_id*180/pi, 'Color', col.dqn, 'LineWidth', 1.2);
plot(d.t, th_nom*180/pi, '--', 'Color', col.ref, 'LineWidth', 1.0);
ylabel('\theta [deg]'); grid on;
legend('planta real', sprintf('modelo identificado (FIT %.1f %%)', fit_id), sprintf('modelo Cuadro 3 (FIT %.1f %%)', fit_nom), 'Location', 'best');
title('E4: validacion cruzada en lazo abierto');
subplot(2, 1, 2);
stairs(d.t, d.u, 'Color', col.rei, 'LineWidth', 1.2);
ylabel('u [V]'); xlabel('t [s]'); grid on;
estilo_figura(f);
guardar_figura(f, fullfile(r.img, [pre 'ident_E4_validacion.png']));

pid.Jp = Jp;
pid.Ksp = a0*Jp;
pid.Dp = a1*Jp;
pid.tc = cc*Jp;
pid.Kp = kp*Jp;
pid.Kn = kn*Jp;
pid.cp = cp;
pid.cn = cn;
pid.dzp = dzp;
pid.dzn = dzn;
pid.tm = tm;
ajuste.fit_E4_identificado = fit_id;
ajuste.fit_E4_nominal = fit_nom;
ajuste.fit5s_E4_identificado = fit5_id;
ajuste.fit5s_E4_nominal = fit5_nom;
ajuste.puntos_estaticos = [U G*Jp];
ajuste.carpeta = carpeta_datos;
save(fullfile(r.resultados, salida_modelo), 'pid', 'ajuste');

filas = {
    'J_p [kg m^2]', sprintf('%.4f', pnom.Jp), sprintf('%.4f (manual del Aero 2)', pid.Jp), '-'
    'D_p [N m s/rad]', sprintf('%.4f', pnom.Dp), sprintf('%.4f', pid.Dp), sprintf('%+.1f %%', 100*(pid.Dp/pnom.Dp - 1))
    'K_sp [N m/rad]', sprintf('%.4f', pnom.Ksp), sprintf('%.4f', pid.Ksp), sprintf('%+.1f %%', 100*(pid.Ksp/pnom.Ksp - 1))
    'K_p sentido + [N m/V]', sprintf('%.5f', pnom.Kp), sprintf('%.5f', pid.Kp), sprintf('%+.1f %%', 100*(pid.Kp/pnom.Kp - 1))
    'K_p sentido - [N m/V]', sprintf('%.5f', pnom.Kp), sprintf('%.5f', pid.Kn), sprintf('%+.1f %%', 100*(pid.Kn/pnom.Kp - 1))
    'Zona muerta +/- [V]', '0 / 0', sprintf('%.2f / %.2f', dzp, dzn), '-'
    'Curvatura +/- [-]', '0 / 0', sprintf('%.2f / %.2f', cp, cn), '-'
    'Constante del rotor tau_m [s]', '0', sprintf('%.3f', tm), '-'
    'Friccion de Coulomb tau_c [N m]', '0', sprintf('%.2e', pid.tc), '-'
    'FIT libre E4 [%]', sprintf('%.1f', fit_nom), sprintf('%.1f', fit_id), '-'
    'FIT ventanas 5 s E4 [%]', sprintf('%.1f', fit5_nom), sprintf('%.1f', fit5_id), '-'
    };
escribir_tabla_md(fullfile(r.tablas, [pre 'identificacion.md']), {'Parametro', 'Cuadro 3', 'Identificado', 'Diferencia'}, filas);
for i = 1:size(filas, 1)
    fprintf('%-34s %-14s %-22s %s\n', filas{i, :});
end
