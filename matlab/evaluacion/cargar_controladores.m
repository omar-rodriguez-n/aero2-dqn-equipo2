function [C, nombres, colores] = cargar_controladores(r, pnom, Ts)
col = colores_galaxia();
C = {};
nombres = {};
colores = {};
lista = {'propuesto', 'DQN nominal', col.dqn; 'propuesto_dr', 'DQN con aleatorizacion', col.dr};
for i = 1:size(lista, 1)
    archivo = fullfile(r.resultados, ['agente_' lista{i, 1} '.mat']);
    if exist(archivo, 'file') == 2
        s = load(archivo, 'pol');
        C{end+1} = crear_controlador('dqn', s.pol, pnom);
        nombres{end+1} = lista{i, 2};
        colores{end+1} = lista{i, 3};
    end
end
C{end+1} = crear_controlador('rei', disenar_rei(pnom, Ts), pnom);
nombres{end+1} = 'RE+I (reubicacion de polos)';
colores{end+1} = col.rei;
end
