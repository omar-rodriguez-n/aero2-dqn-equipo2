function crear_bloque_2gdl()
carpeta = fileparts(mfilename('fullpath'));
addpath(carpeta);
addpath(fullfile(fileparts(carpeta), 'gemelo2'));
probar_bloque_2gdl();
mdl = 'bloque_2gdl';
cerrar(mdl, carpeta);
new_system(mdl);
bloques = {'Aero2 DQN 2GDL', 'aero2_dqn_2gdl', 'ref_manual'
    'Aero2 LQR+I 2GDL', 'aero2_lqr_2gdl', 'ref_manual'
    'Aero2 voltaje manual', 'aero2_manual_2gdl', 'V_manual'};
for i = 1:size(bloques, 1)
    subsistema(mdl, bloques{i, 1}, fullfile(carpeta, [bloques{i, 2} '.m']), bloques{i, 3}, [80, 60 + 200*(i - 1), 300, 200 + 200*(i - 1)]);
end
save_system(mdl, fullfile(carpeta, mdl));
fprintf('\nBloques creados en %s.slx: copia uno a tu modelo.\n', fullfile(carpeta, mdl));
try
    probar_simulink(mdl, carpeta);
catch err
    fprintf('\nNo se pudo correr la prueba en Simulink: %s\nLos bloques si se crearon; revisa el mensaje antes de usarlos en el Aero.\n', err.message);
end
open_system(mdl);
end

function subsistema(mdl, nombre, archivo, ref, pos)
b = [mdl '/' nombre];
add_block('built-in/Subsystem', b, 'Position', pos);
entradas = {'cuentas_cab', 'cuentas_gui', 'modo', ref};
for i = 1:4
    add_block('built-in/Inport', [b '/' entradas{i}], 'Position', [30, 40 + 60*(i - 1), 60, 54 + 60*(i - 1)]);
end
add_block('built-in/Clock', [b '/Reloj'], 'Position', [30, 290, 60, 310]);
add_block('simulink/User-Defined Functions/MATLAB Function', [b '/Controlador'], 'Position', [170, 30, 360, 320]);
rt = sfroot;
ch = rt.find('-isa', 'Stateflow.EMChart', 'Path', [b '/Controlador']);
ch.Script = fileread(archivo);
salidas = {'V0_V1', 'registro'};
for i = 1:2
    add_block('built-in/Outport', [b '/' salidas{i}], 'Position', [450, 80 + 120*(i - 1), 480, 94 + 120*(i - 1)]);
    add_line(b, sprintf('Controlador/%d', i), [salidas{i} '/1'], 'autorouting', 'on');
end
for i = 1:4
    add_line(b, [entradas{i} '/1'], sprintf('Controlador/%d', i), 'autorouting', 'on');
end
add_line(b, 'Reloj/1', 'Controlador/5', 'autorouting', 'on');
end

function probar_simulink(mdl, carpeta)
d = load(fullfile(carpeta, 'prueba_bloque_2gdl.mat'));
nombres = {'aero2_dqn_2gdl', 'Aero2 DQN 2GDL'; 'aero2_lqr_2gdl', 'Aero2 LQR+I 2GDL'};
h = 0.002;
p2 = 'prueba_bloque_2gdl';
estado = {'FALLA', 'PASA'};
fprintf('\nPrueba de los bloques dentro de Simulink, paso base de %.0f ms\n', 1000*h);
casos = fieldnames(d);
for i = 1:numel(casos)
    if ~strncmp(casos{i}, 'caso', 4)
        continue;
    end
    p = d.(casos{i});
    fila = find(strcmp(nombres(:, 1), p.funcion));
    m = round(p.Ts/h);
    N = size(p.V, 1);
    tb = (0:(N - 1)*m)'*h;
    k = floor((0:(N - 1)*m)'/m) + 1;
    assignin('base', 'pb_cab', [tb, p.cuentas(k, 1)]);
    assignin('base', 'pb_gui', [tb, p.cuentas(k, 2)]);
    cerrar(p2, '');
    new_system(p2);
    set_param(p2, 'SolverType', 'Fixed-step', 'FixedStep', num2str(h), 'StopTime', num2str(tb(end)));
    add_block([mdl '/' nombres{fila, 2}], [p2 '/Controlador'], 'Position', [300, 40, 520, 240]);
    add_block('simulink/Sources/From Workspace', [p2 '/Cab'], 'VariableName', 'pb_cab', 'SampleTime', num2str(h), 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value', 'Position', [60, 40, 160, 70]);
    add_block('simulink/Sources/From Workspace', [p2 '/Gui'], 'VariableName', 'pb_gui', 'SampleTime', num2str(h), 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value', 'Position', [60, 100, 160, 130]);
    add_block('simulink/Sources/Constant', [p2 '/Modo'], 'Value', num2str(p.modo), 'Position', [60, 160, 100, 190]);
    add_block('simulink/Sources/Constant', [p2 '/Ref'], 'Value', mat2str(p.ref_manual(:)'), 'Position', [60, 220, 140, 250]);
    add_line(p2, 'Cab/1', 'Controlador/1', 'autorouting', 'on');
    add_line(p2, 'Gui/1', 'Controlador/2', 'autorouting', 'on');
    add_line(p2, 'Modo/1', 'Controlador/3', 'autorouting', 'on');
    add_line(p2, 'Ref/1', 'Controlador/4', 'autorouting', 'on');
    add_block('simulink/Sinks/To Workspace', [p2 '/RegV'], 'VariableName', 'pb_v', 'SaveFormat', 'Structure With Time', 'MaxDataPoints', 'inf', 'Position', [620, 60, 700, 90]);
    add_block('simulink/Sinks/To Workspace', [p2 '/RegR'], 'VariableName', 'pb_r', 'SaveFormat', 'Structure With Time', 'MaxDataPoints', 'inf', 'Position', [620, 160, 700, 190]);
    add_line(p2, 'Controlador/1', 'RegV/1', 'autorouting', 'on');
    add_line(p2, 'Controlador/2', 'RegR/1', 'autorouting', 'on');
    salida = sim(p2);
    if isa(salida, 'Simulink.SimulationOutput') && any(strcmp(salida.who, 'pb_v'))
        LV = salida.pb_v;
    else
        LV = evalin('base', 'pb_v');
    end
    v = squeeze(LV.signals.values);
    if size(v, 1) == 2 && size(v, 2) ~= 2
        v = v';
    end
    v = v(1:m:end, :);
    n = min(size(v, 1), N);
    dif = max(max(abs(v(1:n, :) - p.V(1:n, :))));
    fprintf('  %s, modo %d, guinada del Aero %+d: %d pasos comparados, diferencia con Python %.1e V -> %s\n', nombres{fila, 2}, p.modo, p.sy, n, dif, estado{(dif < 1e-6 && n > N - 2) + 1});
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
