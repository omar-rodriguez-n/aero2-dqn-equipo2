r = configurar();
Ts = 0.05;
pnom = parametros_aero2('auto');
[C, nombres, colores] = cargar_controladores(r, pnom, Ts);
E = escenarios(Ts);
palt = pnom;
palt.dzp = max(pnom.dzp, 1.0);
palt.dzn = max(pnom.dzn, 1.0);
palt.Kn = 0.85*pnom.Kn;
palt.cp = max(pnom.cp, 0.3);
palt.cn = max(pnom.cn, 0.3);
palt.tm = max(pnom.tm, 0.15);
palt.tc = max(pnom.tc, 2e-4);
plantas = {pnom, palt};
etiquetas = {'modelo de entrenamiento', 'modelo con no linealidades no modeladas'};
filas = {};
for ip = 1:2
    for ie = 1:3
        Ss = cell(1, numel(C));
        for ic = 1:numel(C)
            Ss{ic} = simular_lazo(C{ic}, plantas{ip}, E(ie), Ts);
            m = metricas(Ss{ic}, Ts);
            filas(end+1, :) = {etiquetas{ip}, strrep(E(ie).nombre, '_', ' '), nombres{ic}, sprintf('%.1f', m.IAE), sprintf('%.2f', m.ess), sprintf('%.2f', m.essmax), sprintf('%.1f', m.Mp), sprintf('%.2f', m.ts), sprintf('%.2f', m.dmax), sprintf('%.0f', m.TV)};
        end
        sufijo = '';
        if ip == 2
            sufijo = '_alterno';
        end
        graficar_respuestas(Ss, nombres, colores, sprintf('%s (%s)', E(ie).descripcion, etiquetas{ip}), fullfile(r.img, ['sim_' E(ie).nombre sufijo '.png']));
    end
end
enc = {'Planta', 'Escenario', 'Controlador', 'IAE [deg s]', 'e_ss prom [deg]', 'e_ss max [deg]', 'Mp [%]', 't_s prom [s]', 'Desv. max pert. [deg]', 'TV [V]'};
escribir_tabla_md(fullfile(r.tablas, 'sim_metricas.md'), enc, filas);
mostrar_tabla(enc, filas);
