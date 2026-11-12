r = configurar();
Ts_c = 0.05;
Ts_hw = 0.002;
hw.canal_pitch = 2;
hw.cuentas = 2880;
hw.signo = 1;
hw.mezcla = [1; -1];
hw.Vsat = 15;
hw.th_paro = 50*pi/180;
pl = parametros_aero2('auto');
planta = struct('Jp', pl.Jp, 'Dp', pl.Dp, 'Ksp', pl.Ksp, 'Kp', pl.Kp, 'Kn', pl.Kn, 'dzp', pl.dzp, 'dzn', pl.dzn, ...
    'cp', pl.cp, 'cn', pl.cn, 'tc', pl.tc, 'Vmax', pl.Vmax, 'q', pl.q, 'tm', max(pl.tm, 1e-3));
if ~exist('agente_desplegar', 'var')
    agente_desplegar = 'propuesto';
end
archivo_agente = fullfile(r.resultados, ['agente_' agente_desplegar '.mat']);
if exist(archivo_agente, 'file') == 2
    s = load(archivo_agente, 'pol');
else
    warning('No existe %s: el bloque DQN queda con pesos en cero (u = 0). Sirve para identificar y probar el RE+I.', archivo_agente);
    cfg0 = config_entrenamiento('propuesto');
    s.pol = struct('W1', zeros(64, 4), 'b1', zeros(64, 1), 'W2', zeros(64), 'b2', zeros(64, 1), 'W3', zeros(9, 64), 'b3', [0; 0; 0; 0; 1; 0; 0; 0; 0], ...
        'A', cfg0.dU(:), 'thn', cfg0.thn, 'wn', cfg0.wn, 'Vmax', pl.Vmax);
end
pol_blq = struct('W1', s.pol.W1, 'b1', s.pol.b1, 'W2', s.pol.W2, 'b2', s.pol.b2, 'W3', s.pol.W3, 'b3', s.pol.b3, ...
    'A', s.pol.A(:), 'thn', s.pol.thn, 'wn', s.pol.wn, 'Vmax', s.pol.Vmax, 'Ts', Ts_c, 'Vsat', hw.Vsat, 'th_paro', hw.th_paro);
rd = disenar_rei(pl, Ts_c);
rei_blq = struct('K', rd.K, 'Ts', Ts_c, 'Vsat', hw.Vsat, 'th_paro', hw.th_paro);
habilitar = 1;
preparar_corrida('seguimiento', 'dqn');
senal_ident = [0 0];
construir_modelos(r);
fprintf('Modelos listos. Para una corrida: preparar_corrida(escenario, ''dqn''|''rei''), correr el modelo y guardar_corrida(''EXP_<escenario>_<ctrl>_01'', ''log_ctrl'').\n');
fprintf('Saturacion inicial en hardware: %.0f V. Subirla en hw.Vsat solo despues de validar signos y paro.\n', hw.Vsat);
