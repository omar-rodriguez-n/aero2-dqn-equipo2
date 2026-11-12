r = configurar();
Ts_c = 0.05;
Ts_hw = 0.002;
hw.canal_pitch = 2;
hw.cuentas = 2880;
hw.signo = 1;
hw.mezcla = [1; -1];
hw.Vsat = 15;
hw.th_paro = 50*pi/180;
if ~exist('modelo_despliegue', 'var')
    modelo_despliegue = 'auto';
end
if exist('Vsat_despliegue', 'var')
    hw.Vsat = Vsat_despliegue;
end
pl = parametros_aero2(modelo_despliegue);
if strcmp(pl.fuente, 'gemelo')
    pe = gemelo_modelo_lineal(pl);
    planta = struct('Jp', pl.Jp, 'Dp', pe.Dp, 'Ksp', pl.Ksp, 'Kp', pe.Kp, 'Kn', pe.Kn, 'dzp', pl.Vd, 'dzn', pl.Vd, ...
        'cp', 0, 'cn', 0, 'tc', pl.tc, 'Vmax', pl.Vmax, 'q', pl.q, 'tm', 0.17);
else
    planta = struct('Jp', pl.Jp, 'Dp', pl.Dp, 'Ksp', pl.Ksp, 'Kp', pl.Kp, 'Kn', pl.Kn, 'dzp', pl.dzp, 'dzn', pl.dzn, ...
        'cp', pl.cp, 'cn', pl.cn, 'tc', pl.tc, 'Vmax', pl.Vmax, 'q', pl.q, 'tm', max(pl.tm, 1e-3));
end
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
pol_blq = bloque_dqn(s.pol, Ts_c, hw.Vsat, hw.th_paro);
if isfield(s.pol, 'Vsat') && s.pol.Vsat ~= hw.Vsat
    fprintf('Aviso: el agente %s se entreno con saturacion de %.0f V y el hardware esta en %.0f V. Para igualarlos: Vsat_despliegue = %.0f; preparar_despliegue\n', agente_desplegar, s.pol.Vsat, hw.Vsat, s.pol.Vsat);
end
rd = disenar_rei(pl, Ts_c);
rei_blq = struct('K', rd.K, 'Ts', Ts_c, 'Vsat', hw.Vsat, 'th_paro', hw.th_paro);
habilitar = 1;
preparar_corrida('seguimiento', 'dqn');
senal_ident = [0 0];
construir_modelos(r);
fprintf('Modelos listos. Para una corrida: preparar_corrida(escenario, ''dqn''|''rei''), correr el modelo y guardar_corrida(''EXP_<escenario>_<ctrl>_01'', ''log_ctrl'').\n');
fprintf('Agente: %s. Modelo para el RE+I: %s (K = [%.1f %.1f %.1f]). Saturacion en hardware: %.0f V.\n', agente_desplegar, pl.fuente, rd.K, hw.Vsat);
fprintf('Sube la saturacion (Vsat_despliegue = 24; preparar_despliegue) solo despues de validar signos y paro con 15 V.\n');
