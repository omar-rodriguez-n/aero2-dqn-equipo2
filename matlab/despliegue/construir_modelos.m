function construir_modelos(r)
if nargin < 1
    r = configurar();
end
cod.dqn = fileread(which('ctrl_dqn_bloque.m'));
cod.rei = fileread(which('ctrl_rei_bloque.m'));
cod.rotor = fileread(which('rotor_bloque.m'));
cod.planta = fileread(which('planta_bloque.m'));
cod.ident = fileread(which('ident_seguridad_bloque.m'));
destino = fullfile(r.raiz, 'simulink');
if ~exist(destino, 'dir')
    mkdir(destino);
end
hay_quarc = ~isempty(which('quarc_library'));
construir_control(fullfile(destino, 'aero2_control_sim'), false, false, cod);
construir_control(fullfile(destino, 'aero2_control_quarc'), true, hay_quarc, cod);
construir_identificacion(fullfile(destino, 'aero2_identificacion_quarc'), hay_quarc, cod);
if ~hay_quarc
    warning('QUARC no esta instalado en esta PC: los modelos *_quarc tienen bloques marcadores en lugar de los bloques HIL.');
end
end

function construir_control(archivo, hardware, hay_quarc, cod)
[~, mdl] = fileparts(archivo);
if exist([archivo '.slx'], 'file') == 2
    delete([archivo '.slx']);
end
nuevo_modelo(mdl);
fuente(mdl, 'Referencia', 'ref_ts', 'Ts_c', [30 60 110 90]);
fuente(mdl, 'Perturbacion_V', 'dv_ts', 'Ts_c', [30 300 110 330]);
add_block('simulink/Sources/Constant', [mdl '/Habilitar'], 'Value', 'habilitar', 'Position', [30 140 80 170]);
add_block('simulink/Sources/Constant', [mdl '/Seleccion'], 'Value', 'sel_ctrl', 'Position', [330 20 380 50]);
add_block('simulink/Discrete/Zero-Order Hold', [mdl '/ZOH_ref'], 'SampleTime', 'Ts_c', 'Position', [160 60 200 90]);
add_block('simulink/Discrete/Zero-Order Hold', [mdl '/ZOH_theta'], 'SampleTime', 'Ts_c', 'Position', [160 200 200 230]);
fcn(mdl, 'DQN', [250 80 380 160], cod.dqn, 'pol_blq');
fcn(mdl, 'REI', [250 190 380 260], cod.rei, 'rei_blq');
add_block('simulink/Signal Routing/Multiport Switch', [mdl '/Selector'], 'Inputs', '2', 'Position', [440 60 470 220]);
add_block('simulink/Math Operations/MinMax', [mdl '/Paro'], 'Function', 'max', 'Inputs', '2', 'Position', [440 250 470 290]);
add_block('simulink/Math Operations/Sum', [mdl '/Suma_dv'], 'Inputs', '++', 'Position', [520 130 540 150]);
add_block('simulink/Discontinuities/Saturation', [mdl '/Saturacion'], 'UpperLimit', 'hw.Vsat', 'LowerLimit', '-hw.Vsat', 'Position', [570 125 610 155]);
add_block('simulink/Signal Attributes/Rate Transition', [mdl '/RT_u'], 'Integrity', 'off', 'Deterministic', 'off', 'OutPortSampleTime', 'Ts_hw', 'Position', [640 125 680 155]);
add_block('simulink/Signal Attributes/Rate Transition', [mdl '/RT_paro'], 'Integrity', 'off', 'Deterministic', 'off', 'OutPortSampleTime', 'Ts_hw', 'Position', [640 250 680 280]);
conectar(mdl, 'Referencia/1', 'ZOH_ref/1');
conectar(mdl, 'ZOH_ref/1', 'DQN/2');
conectar(mdl, 'ZOH_ref/1', 'REI/2');
conectar(mdl, 'ZOH_theta/1', 'DQN/1');
conectar(mdl, 'ZOH_theta/1', 'REI/1');
conectar(mdl, 'Habilitar/1', 'DQN/3');
conectar(mdl, 'Habilitar/1', 'REI/3');
conectar(mdl, 'Seleccion/1', 'Selector/1');
conectar(mdl, 'DQN/1', 'Selector/2');
conectar(mdl, 'REI/1', 'Selector/3');
conectar(mdl, 'DQN/4', 'Paro/1');
conectar(mdl, 'REI/3', 'Paro/2');
conectar(mdl, 'Selector/1', 'Suma_dv/1');
conectar(mdl, 'Perturbacion_V/1', 'Suma_dv/2');
conectar(mdl, 'Suma_dv/1', 'Saturacion/1');
conectar(mdl, 'Saturacion/1', 'RT_u/1');
conectar(mdl, 'Paro/1', 'RT_paro/1');
add_block('simulink/Signal Routing/Mux', [mdl '/Mux_log'], 'Inputs', '7', 'Position', [760 330 765 470]);
add_block('simulink/Sinks/To Workspace', [mdl '/Registro'], 'VariableName', 'log_ctrl', 'SaveFormat', 'Structure With Time', 'MaxDataPoints', 'inf', 'Position', [800 385 870 415]);
add_block('simulink/Sinks/Scope', [mdl '/Graficas'], 'NumInputPorts', '3', 'Position', [800 200 840 280]);
add_block('simulink/Signal Routing/Mux', [mdl '/Mux_theta'], 'Inputs', '2', 'Position', [740 205 745 235]);
conectar(mdl, 'ZOH_ref/1', 'Mux_log/1');
conectar(mdl, 'ZOH_theta/1', 'Mux_log/2');
conectar(mdl, 'Saturacion/1', 'Mux_log/3');
conectar(mdl, 'DQN/3', 'Mux_log/4');
conectar(mdl, 'Perturbacion_V/1', 'Mux_log/5');
conectar(mdl, 'DQN/2', 'Mux_log/6');
conectar(mdl, 'Paro/1', 'Mux_log/7');
conectar(mdl, 'Mux_log/1', 'Registro/1');
conectar(mdl, 'ZOH_ref/1', 'Mux_theta/1');
conectar(mdl, 'ZOH_theta/1', 'Mux_theta/2');
conectar(mdl, 'Mux_theta/1', 'Graficas/1');
conectar(mdl, 'Saturacion/1', 'Graficas/2');
conectar(mdl, 'DQN/3', 'Graficas/3');
if hardware
    io_hardware(mdl, hay_quarc, 'RT_u/1', 'RT_paro/1', 'ZOH_theta/1');
else
    fuente(mdl, 'Perturbacion_par', 'td_ts', 'Ts_hw', [720 560 800 590]);
    fcn(mdl, 'Rotor', [720 120 820 160], cod.rotor, 'planta');
    add_block('simulink/Continuous/Transfer Fcn', [mdl '/Dinamica_rotor'], 'Numerator', '1', 'Denominator', '[planta.tm 1]', 'Position', [850 120 930 160]);
    fcn(mdl, 'Planta', [960 500 1080 600], cod.planta, 'planta');
    add_block('simulink/Continuous/Integrator', [mdl '/Int_omega'], 'Position', [1110 530 1140 560]);
    add_block('simulink/Continuous/Integrator', [mdl '/Int_theta'], 'Position', [1170 530 1200 560]);
    add_block('simulink/Discontinuities/Quantizer', [mdl '/Encoder'], 'QuantizationInterval', 'planta.q', 'Position', [1230 530 1270 560]);
    add_block('simulink/Sinks/Terminator', [mdl '/Term_paro'], 'Position', [720 255 740 275]);
    conectar(mdl, 'RT_u/1', 'Rotor/1');
    conectar(mdl, 'Rotor/1', 'Dinamica_rotor/1');
    conectar(mdl, 'Dinamica_rotor/1', 'Planta/3');
    conectar(mdl, 'Perturbacion_par/1', 'Planta/4');
    conectar(mdl, 'Planta/1', 'Int_omega/1');
    conectar(mdl, 'Int_omega/1', 'Int_theta/1');
    conectar(mdl, 'Int_omega/1', 'Planta/2');
    conectar(mdl, 'Int_theta/1', 'Planta/1');
    conectar(mdl, 'Int_theta/1', 'Encoder/1');
    conectar(mdl, 'Encoder/1', 'ZOH_theta/1');
    conectar(mdl, 'RT_paro/1', 'Term_paro/1');
end
save_system(mdl, archivo);
close_system(mdl);
end

function construir_identificacion(archivo, hay_quarc, cod)
[~, mdl] = fileparts(archivo);
if exist([archivo '.slx'], 'file') == 2
    delete([archivo '.slx']);
end
nuevo_modelo(mdl);
fuente(mdl, 'Senal', 'senal_ident', 'Ts_hw', [30 100 110 130]);
fcn(mdl, 'Seguridad', [250 90 370 170], cod.ident, 'hw');
add_block('simulink/Signal Routing/Mux', [mdl '/Mux_log'], 'Inputs', '3', 'Position', [500 300 505 380]);
add_block('simulink/Sinks/To Workspace', [mdl '/Registro'], 'VariableName', 'log_ident', 'SaveFormat', 'Structure With Time', 'MaxDataPoints', 'inf', 'Decimation', '5', 'Position', [540 325 610 355]);
add_block('simulink/Sinks/Scope', [mdl '/Graficas'], 'NumInputPorts', '2', 'Position', [540 200 580 260]);
conectar(mdl, 'Senal/1', 'Seguridad/2');
conectar(mdl, 'Seguridad/1', 'Mux_log/2');
conectar(mdl, 'Seguridad/2', 'Mux_log/3');
conectar(mdl, 'Mux_log/1', 'Registro/1');
conectar(mdl, 'Seguridad/1', 'Graficas/2');
io_hardware(mdl, hay_quarc, 'Seguridad/1', 'Seguridad/2', {'Seguridad/1', 'Mux_log/1', 'Graficas/1'});
save_system(mdl, archivo);
close_system(mdl);
end

function io_hardware(mdl, hay_quarc, puerto_u, puerto_paro, destinos_theta)
if ischar(destinos_theta)
    destinos_theta = {destinos_theta};
end
add_block('simulink/Math Operations/Gain', [mdl '/Cuentas_a_rad'], 'Gain', 'hw.signo*2*pi/hw.cuentas', 'OutDataTypeStr', 'double', 'Position', [140 420 200 450]);
add_block('simulink/Math Operations/Gain', [mdl '/Mezclador'], 'Gain', 'hw.mezcla', 'Multiplication', 'Element-wise(K.*u)', 'Position', [880 420 940 450]);
add_block('simulink/Logic and Bit Operations/Logical Operator', [mdl '/Habilita_motores'], 'Operator', 'NOT', 'Position', [880 490 920 520]);
add_block('simulink/Signal Routing/Mux', [mdl '/Mux_enable'], 'Inputs', '2', 'Position', [950 485 955 525]);
if hay_quarc
    bi = bloque_quarc('HIL Initialize');
    add_block(bi, [mdl '/HIL_Initialize'], 'Position', [30 600 110 650]);
    poner([mdl '/HIL_Initialize'], {'board_type'}, 'quanser_aero2_usb');
    ajustes = {'analog_output_maximums', '24'; 'analog_output_minimums', '-24'; 'initial_analog_outputs', '0'; 'final_analog_outputs', '0'; ...
        'digital_output_channels', '[0:1]'; 'initial_digital_outputs', '1'; 'final_digital_outputs', '0'; 'encoder_channels', '[0:3]'};
    for i = 1:size(ajustes, 1)
        poner([mdl '/HIL_Initialize'], ajustes(i, 1), ajustes{i, 2});
    end
    add_block(bloque_quarc('HIL Read Analog'), [mdl '/Corriente'], 'Position', [40 520 110 550]);
    poner([mdl '/Corriente'], {'channels', 'analog_channels'}, '[0 1]');
    add_block('simulink/Sinks/Scope', [mdl '/Corriente_motores'], 'Position', [160 520 200 550]);
    conectar(mdl, 'Corriente/1', 'Corriente_motores/1');
    add_block(bloque_quarc('HIL Read Encoder'), [mdl '/Encoder_pitch'], 'Position', [40 420 110 450]);
    poner([mdl '/Encoder_pitch'], {'channels', 'encoder_channels'}, 'hw.canal_pitch');
    add_block(bloque_quarc('HIL Write Analog'), [mdl '/Motores'], 'Position', [990 420 1060 450]);
    poner([mdl '/Motores'], {'channels', 'analog_channels'}, '[0 1]');
    add_block(bloque_quarc('HIL Write Digital'), [mdl '/Habilitacion'], 'Position', [990 490 1060 520]);
    poner([mdl '/Habilitacion'], {'channels', 'digital_channels'}, '[0 1]');
else
    add_block('simulink/Sources/Ground', [mdl '/Encoder_pitch'], 'Position', [40 420 110 450]);
    add_block('simulink/Sinks/Terminator', [mdl '/Motores'], 'Position', [990 420 1060 450]);
    add_block('simulink/Sinks/Terminator', [mdl '/Habilitacion'], 'Position', [990 490 1060 520]);
end
conectar(mdl, 'Encoder_pitch/1', 'Cuentas_a_rad/1');
for i = 1:numel(destinos_theta)
    conectar(mdl, 'Cuentas_a_rad/1', destinos_theta{i});
end
conectar(mdl, puerto_u, 'Mezclador/1');
conectar(mdl, 'Mezclador/1', 'Motores/1');
conectar(mdl, puerto_paro, 'Habilita_motores/1');
conectar(mdl, 'Habilita_motores/1', 'Mux_enable/1');
conectar(mdl, 'Habilita_motores/1', 'Mux_enable/2');
conectar(mdl, 'Mux_enable/1', 'Habilitacion/1');
try
    set_param(mdl, 'SystemTargetFile', 'quarc_win64.tlc');
catch
end
end

function nuevo_modelo(mdl)
if bdIsLoaded(mdl)
    close_system(mdl, 0);
end
new_system(mdl);
set_param(mdl, 'SolverType', 'Fixed-step', 'Solver', 'ode4', 'FixedStep', 'Ts_hw', 'StopTime', 'T_exp');
try
    set_param(mdl, 'EnableMultiTasking', 'off');
catch
    set_param(mdl, 'SolverMode', 'SingleTasking');
end
try
    set_param(mdl, 'ExtModeTrigDuration', 400000);
catch
end
end

function fuente(mdl, nombre, variable, ts, pos)
add_block('simulink/Sources/From Workspace', [mdl '/' nombre], 'VariableName', variable, 'SampleTime', ts, 'Interpolate', 'off', ...
    'OutputAfterFinalValue', 'Holding final value', 'Position', pos);
end

function fcn(mdl, nombre, pos, codigo, parametro)
b = [mdl '/' nombre];
add_block('simulink/User-Defined Functions/MATLAB Function', b, 'Position', pos);
rt = sfroot;
ch = rt.find('-isa', 'Stateflow.EMChart', 'Path', b);
ch.Script = codigo;
d = ch.find('-isa', 'Stateflow.Data', 'Name', parametro);
d.Scope = 'Parameter';
end

function conectar(mdl, a, b)
add_line(mdl, a, b, 'autorouting', 'on');
end

function ruta = bloque_quarc(nombre)
load_system('quarc_library');
encontrados = find_system('quarc_library', 'LookUnderMasks', 'all', 'FollowLinks', 'on', 'Name', nombre);
if isempty(encontrados)
    error('No se encontro el bloque %s en quarc_library', nombre);
end
ruta = encontrados{1};
end

function poner(b, candidatos, valor)
dp = fieldnames(get_param(b, 'DialogParameters'));
for i = 1:numel(candidatos)
    j = find(strcmpi(dp, candidatos{i}), 1);
    if ~isempty(j)
        try
            set_param(b, dp{j}, valor);
            return
        catch
        end
    end
end
warning('Configura a mano %s: %s = %s', b, strjoin(candidatos, '/'), valor);
end
