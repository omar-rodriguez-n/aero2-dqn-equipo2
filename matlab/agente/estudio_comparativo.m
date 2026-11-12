r = configurar();
if ~exist('usar_python', 'var')
    usar_python = false;
end
variantes = {'propuesto', 'rec_cuadratica', 'rec_absoluta', 'absoluto_gauss', 'absoluto_integral_gauss', 'absoluto', 'absoluto_integral'};
etiquetas = {'Incremental + gaussiana (propuesto)', 'Incremental + cuadratica', 'Incremental + absoluta', '21 niveles + gaussiana', '21 niveles con integral + gaussiana', '21 niveles + absoluta', '21 niveles con integral + absoluta'};
semillas = 1:2;
Ts = 0.05;
pnom = parametros_aero2('auto');
E = escenarios(Ts);
col = colores_galaxia();
paleta = {col.dqn, col.medido, col.extra, col.dr, col.rei, col.extra2, col.extra3};
filas = {};
Ss = {};
curvas = {};
for iv = 1:numel(variantes)
    mejorJ = inf;
    faltan = arrayfun(@(s) agente_desactualizado(fullfile(r.resultados, sprintf('agente_%s_s%d.mat', variantes{iv}, s)), pnom), semillas);
    if any(faltan)
        if usar_python
            entrenar_python(variantes{iv}, semillas(faltan));
        else
            for s = semillas(faltan)
                entrenar_agente(variantes{iv}, s);
            end
        end
    end
    for s = semillas
        archivo = fullfile(r.resultados, sprintf('agente_%s_s%d.mat', variantes{iv}, s));
        d = load(archivo, 'pol', 'curva', 'tiempo');
        S = simular_lazo(crear_controlador('dqn', d.pol, pnom), pnom, E(1), Ts);
        m = metricas(S, Ts);
        mp = metricas(simular_lazo(crear_controlador('dqn', d.pol, pnom), pnom, E(3), Ts), Ts);
        filas(end+1, :) = {etiquetas{iv}, sprintf('%d', s), sprintf('%d', d.pol.episodio), sprintf('%.1f', m.IAE), sprintf('%.2f', m.ess), sprintf('%.2f', m.essmax), ...
            sprintf('%.1f', m.Mp), sprintf('%.0f', m.TV), sprintf('%.2f', mp.ess), sprintf('%.1f', d.tiempo/60)};
        J = m.IAE + 20*m.essmax;
        if J < mejorJ
            mejorJ = J;
            Ss{iv} = S;
            curvas{iv} = d.curva;
        end
    end
end
enc = {'Variante', 'Semilla', 'Episodio elegido', 'IAE [deg s]', 'e_ss prom [deg]', 'e_ss max [deg]', 'Mp [%]', 'TV [V]', 'e_ss con pert. V [deg]', 'Entrenamiento [min]'};
escribir_tabla_md(fullfile(r.tablas, 'estudio_comparativo.md'), enc, filas);
grupos = {[1 2 3], [1 4 5], 1:numel(variantes)};
titulos = {'Efecto de la recompensa con acciones incrementales (mejor semilla)', 'Efecto de las acciones con la recompensa gaussiana (mejor semilla)', 'Todas las variantes (mejor semilla)'};
archivos = {'estudio_recompensa.png', 'estudio_acciones.png', 'estudio_respuestas.png'};
for ig = 1:numel(grupos)
    g = grupos{ig};
    graficar_respuestas(Ss(g), etiquetas(g), paleta(g), titulos{ig}, fullfile(r.img, archivos{ig}));
end
f = figure('Position', [100 100 1000 450]);
for iv = 1:numel(variantes)
    plot(curvas{iv}.episodio, curvas{iv}.promedio, 'Color', paleta{iv}, 'LineWidth', 1.6); hold on;
end
xlabel('Episodio'); ylabel('Recompensa promedio (25 episodios)'); grid on;
legend(etiquetas, 'Location', 'southeast');
title('Curvas de aprendizaje (las escalas de recompensa difieren entre funciones de recompensa)');
estilo_figura(f);
guardar_figura(f, fullfile(r.img, 'estudio_curvas.png'));
mostrar_tabla(enc, filas);
