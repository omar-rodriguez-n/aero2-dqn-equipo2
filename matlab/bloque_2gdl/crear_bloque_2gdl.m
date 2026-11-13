function crear_bloque_2gdl()
carpeta = fileparts(mfilename('fullpath'));
addpath(carpeta);
probar_bloque_2gdl();
mdl = 'bloque_2gdl';
cerrar(mdl, carpeta);
new_system(mdl);
bloques = {'DQN 2 GDL', 'red_dqn_2gdl', {'ref_cab_grados', 'ref_gui_grados'}
    'LQR+I 2 GDL', 'lqr_2gdl', {'ref_cab_grados', 'ref_gui_grados'}
    'Prueba manual 2 GDL', 'prueba_manual_2gdl', {'V0_manual', 'V1_manual'}};
for i = 1:size(bloques, 1)
    subsistema(mdl, bloques{i, 1}, fullfile(carpeta, [bloques{i, 2} '.m']), bloques{i, 3}, [60, 60 + 220*(i - 1), 280, 230 + 220*(i - 1)]);
end
save_system(mdl, fullfile(carpeta, mdl));
fprintf('\nBloques creados en %s.slx: copia el que necesites a tu modelo.\n', fullfile(carpeta, mdl));
try
    probar_simulink(mdl, carpeta);
catch err
    fprintf('\nNo se pudo correr la prueba en Simulink: %s\nLos bloques si se crearon; revisa el mensaje antes de usarlos en el Aero.\n', err.message);
end
open_system(mdl);
end

function subsistema(mdl, nombre, archivo, refs, pos)
b = [mdl '/' nombre];
add_block('built-in/Subsystem', b, 'Position', pos);
entradas = [{'cuentas_cab', 'cuentas_gui'}, refs, {'habilitar'}];
for i = 1:5
    add_block('built-in/Inport', [b '/' entradas{i}], 'Position', [30, 40 + 55*(i - 1), 60, 54 + 55*(i - 1)]);
end
add_block('built-in/Clock', [b '/Reloj'], 'Position', [30, 320, 60, 340]);
add_block('simulink/User-Defined Functions/MATLAB Function', [b '/Controlador'], 'Position', [170, 30, 350, 350]);
rt = sfroot;
ch = rt.find('-isa', 'Stateflow.EMChart', 'Path', [b '/Controlador']);
ch.Script = fileread(archivo);
salidas = {'V0_V1', 'u', 'paro', 'angulos_grados'};
for i = 1:4
    add_block('built-in/Outport', [b '/' salidas{i}], 'Position', [440, 40 + 70*(i - 1), 470, 54 + 70*(i - 1)]);
    add_line(b, sprintf('Controlador/%d', i), [salidas{i} '/1'], 'autorouting', 'on');
end
for i = 1:5
    add_line(b, [entradas{i} '/1'], sprintf('Controlador/%d', i), 'autorouting', 'on');
end
add_line(b, 'Reloj/1', 'Controlador/6', 'autorouting', 'on');
end

function probar_simulink(mdl, carpeta)
d = load(fullfile(carpeta, 'prueba_bloque_2gdl.mat'));
nombres = {'red_dqn_2gdl', 'DQN 2 GDL'; 'lqr_2gdl', 'LQR+I 2 GDL'};
h = 0.002;
p2 = 'prueba_bloque_2gdl';
fprintf('\nPrueba de los bloques dentro de Simulink, paso base de %.0f ms\n', 1000*h);
for i = 1:size(nombres, 1)
    p = d.(nombres{i, 1});
    m = round(p.Ts/h);
    N = size(p.u, 1);
    tb = (0:N*m - 1)'*h;
    k = floor((0:N*m - 1)'/m) + 1;
    fuentes = {'pb_cab', p.cuentas(k, 1); 'pb_gui', p.cuentas(k, 2); 'pb_refc', p.ref_grados(k, 1); 'pb_refg', p.ref_grados(k, 2)};
    cerrar(p2, '');
    new_system(p2);
    set_param(p2, 'SolverType', 'Fixed-step', 'FixedStep', num2str(h), 'StopTime', num2str(tb(end)));
    add_block([mdl '/' nombres{i, 2}], [p2 '/Controlador'], 'Position', [300, 40, 500, 260]);
    for j = 1:4
        assignin('base', fuentes{j, 1}, [tb, fuentes{j, 2}]);
        add_block('simulink/Sources/From Workspace', sprintf('%s/F%d', p2, j), 'VariableName', fuentes{j, 1}, 'SampleTime', num2str(h), 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value', 'Position', [60, 20 + 50*j, 160, 45 + 50*j]);
        add_line(p2, sprintf('F%d/1', j), sprintf('Controlador/%d', j), 'autorouting', 'on');
    end
    add_block('simulink/Sources/Constant', [p2 '/Habilitar'], 'Value', '1', 'Position', [60, 280, 100, 300]);
    add_line(p2, 'Habilitar/1', 'Controlador/5', 'autorouting', 'on');
    add_block('simulink/Sinks/To Workspace', [p2 '/Registro'], 'VariableName', 'pb_u', 'SaveFormat', 'Structure With Time', 'MaxDataPoints', 'inf', 'Position', [600, 95, 680, 125]);
    for j = [1 3 4]
        add_block('simulink/Sinks/Terminator', sprintf('%s/T%d', p2, j), 'Position', [600, 20 + 45*j, 620, 40 + 45*j]);
        add_line(p2, sprintf('Controlador/%d', j), sprintf('T%d/1', j), 'autorouting', 'on');
    end
    add_line(p2, 'Controlador/2', 'Registro/1', 'autorouting', 'on');
    salida = sim(p2);
    if isa(salida, 'Simulink.SimulationOutput') && any(strcmp(salida.who, 'pb_u'))
        L = salida.pb_u;
    else
        L = evalin('base', 'pb_u');
    end
    u = L.signals.values(1:m:end, :);
    n = min(size(u, 1), N);
    dif = max(max(abs(u(1:n, :) - p.u(1:n, :))));
    estado = {'FALLA', 'PASA'};
    fprintf('  %s: %d pasos de control comparados, diferencia maxima con el gemelo %.1e V -> %s\n', nombres{i, 2}, n, dif, estado{(dif < 1e-6 && n > N - 2) + 1});
    close_system(p2, 0);
end
end

function cerrar(mdl, carpeta)
if bdIsLoaded(mdl)
    close_system(mdl, 0);
end
if ~isempty(carpeta) && exist(fullfile(carpeta, [mdl '.slx']), 'file') == 2
    delete(fullfile(carpeta, [mdl '.slx']));
end
end
