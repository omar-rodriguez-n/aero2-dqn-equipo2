function [pol, tabla] = seleccionar_mejor_agente(carpeta, agenteFinal, cfg, pnom)
lista = dir(fullfile(carpeta, 'Agent*.mat'));
esc = escenarios(cfg.Ts);
val = esc(strcmp({esc.nombre}, 'validacion'));
plantas = {pnom};
if cfg.dr.activa
    estado = rng;
    rng(2024);
    for k = 1:4
        plantas{end+1} = muestrear_planta(pnom, cfg.dr);
    end
    rng(estado);
end
tabla = zeros(numel(lista) + 1, 4);
mejor = inf;
for i = 1:numel(lista) + 1
    if i <= numel(lista)
        s = load(fullfile(carpeta, lista(i).name), 'saved_agent');
        candidato = extraer_pesos(s.saved_agent, cfg);
        ep = sscanf(lista(i).name, 'Agent%d.mat');
    else
        candidato = extraer_pesos(agenteFinal, cfg);
        ep = cfg.episodios;
    end
    Jk = zeros(numel(plantas), 1);
    for k = 1:numel(plantas)
        m = metricas(simular_lazo(crear_controlador('dqn', candidato, pnom), plantas{k}, val, cfg.Ts), cfg.Ts);
        Jk(k) = m.IAE + 20*m.essmax + 1e6*(~m.completo);
        if k == 1
            m1 = m;
        end
    end
    J = mean(Jk);
    tabla(i, :) = [ep, m1.IAE, m1.essmax, J];
    if J < mejor
        mejor = J;
        pol = candidato;
        pol.episodio = ep;
    end
end
tabla = sortrows(tabla, 1);
end
