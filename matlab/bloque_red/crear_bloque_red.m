function crear_bloque_red()
carpeta = fileparts(mfilename('fullpath'));
addpath(carpeta);
probar_red();
mdl = 'bloque_red_dqn';
cerrar(mdl, carpeta);
new_system(mdl);
bloques = {'Red DQN 15 V', 'red_dqn_15V', 'ref_grados'
    'Red DQN 24 V', 'red_dqn_24V', 'ref_grados'
    'Prueba manual de signos', 'prueba_manual', 'u_manual'};
for i = 1:size(bloques, 1)
    subsistema(mdl, bloques{i, 1}, fullfile(carpeta, [bloques{i, 2} '.m']), bloques{i, 3}, [60, 60 + 170*(i - 1), 260, 180 + 170*(i - 1)]);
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

function subsistema(mdl, nombre, archivo, entrada2, pos)
b = [mdl '/' nombre];
add_block('built-in/Subsystem', b, 'Position', pos);
entradas = {'cuentas', entrada2, 'habilitar'};
for i = 1:3
    add_block('built-in/Inport', [b '/' entradas{i}], 'Position', [30, 40 + 60*(i - 1), 60, 54 + 60*(i - 1)]);
end
add_block('built-in/Clock', [b '/Reloj'], 'Position', [30, 220, 60, 240]);
add_block('simulink/User-Defined Functions/MATLAB Function', [b '/Red'], 'Position', [160, 30, 330, 250]);
rt = sfroot;
ch = rt.find('-isa', 'Stateflow.EMChart', 'Path', [b '/Red']);
ch.Script = fileread(archivo);
salidas = {'V0_V1', 'u', 'paro', 'theta_grados'};
for i = 1:4
    add_block('built-in/Outport', [b '/' salidas{i}], 'Position', [420, 40 + 55*(i - 1), 450, 54 + 55*(i - 1)]);
    add_line(b, sprintf('Red/%d', i), [salidas{i} '/1'], 'autorouting', 'on');
end
for i = 1:3
    add_line(b, [entradas{i} '/1'], sprintf('Red/%d', i), 'autorouting', 'on');
end
add_line(b, 'Reloj/1', 'Red/4', 'autorouting', 'on');
end

function probar_simulink(mdl, carpeta)
d = load(fullfile(carpeta, 'prueba_bloque_red.mat'));
nombres = {'red_dqn_15V', 'Red DQN 15 V'; 'red_dqn_24V', 'Red DQN 24 V'};
h = 0.002;
p2 = 'prueba_bloque_red';
fprintf('\nPrueba de los bloques dentro de Simulink, paso base de %.0f ms\n', 1000*h);
for i = 1:size(nombres, 1)
    p = d.(nombres{i, 1});
    m = round(p.Ts/h);
    N = numel(p.u);
    tb = (0:N*m - 1)'*h;
    k = floor((0:N*m - 1)'/m) + 1;
    assignin('base', 'pb_cuentas', [tb, p.cuentas(k)]);
    assignin('base', 'pb_ref', [tb, p.ref_grados(k)]);
    cerrar(p2, '');
    new_system(p2);
    set_param(p2, 'SolverType', 'Fixed-step', 'FixedStep', num2str(h), 'StopTime', num2str(tb(end)));
    add_block([mdl '/' nombres{i, 2}], [p2 '/Red'], 'Position', [260, 60, 460, 200]);
    add_block('simulink/Sources/From Workspace', [p2 '/Cuentas'], 'VariableName', 'pb_cuentas', 'SampleTime', num2str(h), 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value', 'Position', [60, 60, 160, 90]);
    add_block('simulink/Sources/From Workspace', [p2 '/Referencia'], 'VariableName', 'pb_ref', 'SampleTime', num2str(h), 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value', 'Position', [60, 115, 160, 145]);
    add_block('simulink/Sources/Constant', [p2 '/Habilitar'], 'Value', '1', 'Position', [60, 170, 100, 200]);
    add_block('simulink/Sinks/To Workspace', [p2 '/Registro'], 'VariableName', 'pb_u', 'SaveFormat', 'Structure With Time', 'MaxDataPoints', 'inf', 'Position', [540, 95, 620, 125]);
    for j = [1 3 4]
        add_block('simulink/Sinks/Terminator', sprintf('%s/T%d', p2, j), 'Position', [540, 20 + 45*j, 560, 40 + 45*j]);
        add_line(p2, sprintf('Red/%d', j), sprintf('T%d/1', j), 'autorouting', 'on');
    end
    add_line(p2, 'Cuentas/1', 'Red/1', 'autorouting', 'on');
    add_line(p2, 'Referencia/1', 'Red/2', 'autorouting', 'on');
    add_line(p2, 'Habilitar/1', 'Red/3', 'autorouting', 'on');
    add_line(p2, 'Red/2', 'Registro/1', 'autorouting', 'on');
    salida = sim(p2);
    if isa(salida, 'Simulink.SimulationOutput') && any(strcmp(salida.who, 'pb_u'))
        L = salida.pb_u;
    else
        L = evalin('base', 'pb_u');
    end
    u = L.signals.values(1:m:end);
    n = min(numel(u), N);
    dif = max(abs(u(1:n) - p.u(1:n)));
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
