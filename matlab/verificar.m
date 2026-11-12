r = configurar();
vf_V = cell(0, 3);
vf_est = {'FALLA', 'PASA'};
vf_Ts = 0.05;
vf_p = parametros_aero2('nominal');
vf_E = escenarios(vf_Ts);
vf_seg = vf_E(strcmp({vf_E.nombre}, 'seguimiento'));
fprintf('Verificando el proyecto en %s\n\n', r.raiz);

vf_rd = disenar_rei(vf_p, vf_Ts);
vf_ok = norm(vf_rd.K - [203.32 102.65 -188.20]) < 0.1;
vf_V(end+1, :) = {'1. Ganancias del RE+I', vf_est{vf_ok + 1}, sprintf('K = [%.2f %.2f %.2f]; esperado [203.32 102.65 -188.20]', vf_rd.K)};
fprintf('%s\n', vf_V{end, 1});

vf_S = simular_lazo(crear_controlador('rei', vf_rd, vf_p), vf_p, vf_seg, vf_Ts);
vf_m = metricas(vf_S, vf_Ts);
vf_ok = abs(vf_m.IAE - 85.582) < 0.05 && abs(vf_m.ess - 0.0323) < 0.002;
vf_V(end+1, :) = {'2. Modelo, simulador y metricas', vf_est{vf_ok + 1}, sprintf('IAE RE+I = %.3f (esperado 85.582); e_ss = %.4f (esperado 0.0323)', vf_m.IAE, vf_m.ess)};
fprintf('%s\n', vf_V{end, 1});

vf_s = load(fullfile(r.resultados, 'pol_prototipo.mat'));
vf_pol = vf_s.pol;
vf_pol.modo = char(vf_pol.modo);
vf_S = simular_lazo(crear_controlador('dqn', vf_pol, vf_p), vf_p, vf_seg, vf_Ts);
vf_m = metricas(vf_S, vf_Ts);
vf_ok = abs(vf_m.IAE - 100.247) < 0.5;
vf_V(end+1, :) = {'3. Politica DQN (pesos del prototipo)', vf_est{vf_ok + 1}, sprintf('IAE = %.3f (esperado 100.247); e_ss = %.3f (esperado 0.180)', vf_m.IAE, vf_m.ess)};
fprintf('%s\n', vf_V{end, 1});

pol_blq = struct('W1', vf_pol.W1, 'b1', vf_pol.b1, 'W2', vf_pol.W2, 'b2', vf_pol.b2, 'W3', vf_pol.W3, 'b3', vf_pol.b3, ...
    'A', vf_pol.A(:), 'thn', vf_pol.thn, 'wn', vf_pol.wn, 'Vmax', 24, 'Ts', vf_Ts, 'Vsat', 24, 'th_paro', 50*pi/180);
clear ctrl_dqn_bloque
vf_x = [0; 0; 0];
vf_thm = 0;
vf_ub = zeros(numel(vf_seg.ref), 1);
for vf_k = 1:numel(vf_seg.ref) - 1
    vf_ub(vf_k + 1) = ctrl_dqn_bloque(vf_thm, vf_seg.ref(vf_k), 1, pol_blq);
    vf_x = aero2_paso(vf_x, vf_ub(vf_k + 1), 0, vf_p, vf_Ts);
    vf_thm = round(vf_x(1)/vf_p.q)*vf_p.q;
end
clear ctrl_dqn_bloque
[~, ~, ~, vf_paro1] = ctrl_dqn_bloque(0, 0, 1, pol_blq);
[vf_u2, ~, ~, vf_paro2] = ctrl_dqn_bloque(0.9, 0, 1, pol_blq);
[vf_u3, ~, ~, vf_paro3] = ctrl_dqn_bloque(0.1, 0, 1, pol_blq);
clear ctrl_dqn_bloque
vf_d = max(abs(vf_ub - vf_S.u));
vf_ok = vf_d < 1e-9 && vf_paro1 == 0 && vf_paro2 == 1 && vf_paro3 == 1 && vf_u2 == 0 && vf_u3 == 0;
vf_V(end+1, :) = {'4. Bloque de QUARC = simulador y paro', vf_est{vf_ok + 1}, sprintf('max |u_bloque - u_sim| = %.1e V; paro a 51.6 grados enclavado = %d', vf_d, vf_paro2 == 1 && vf_paro3 == 1)};
fprintf('%s\n', vf_V{end, 1});

fprintf('5. Ensayo de identificacion con datos sinteticos (unos minutos)...\n');
generar_datos_sinteticos;
carpeta_datos = r.sinteticos;
identificar_modelo;
clear carpeta_datos
vf_v = load(fullfile(r.sinteticos, 'verdad.mat'));
vf_v = vf_v.verdad;
vf_e = load(fullfile(r.resultados, 'modelo_ensayo.mat'));
vf_rel = abs([vf_e.pid.Ksp/vf_v.Ksp, vf_e.pid.Dp/vf_v.Dp, vf_e.pid.Kp/vf_v.Kp, vf_e.pid.Kn/vf_v.Kn] - 1);
vf_ok = max(vf_rel) < 0.05 && abs(vf_e.pid.dzp - vf_v.dzp) < 0.15 && abs(vf_e.pid.dzn - vf_v.dzn) < 0.15 && abs(vf_e.pid.tm/vf_v.tm - 1) < 0.15 && vf_e.ajuste.fit_E4_identificado > 90;
vf_V(end+1, :) = {'5. Identificacion (ensayo sintetico)', vf_est{vf_ok + 1}, sprintf('error max K_sp/D_p/K+/K- = %.1f %%; zona muerta %.2f/%.2f V (real 0.70/0.90); tau_m %.3f s (real 0.120); FIT E4 %.1f %%', ...
    100*max(vf_rel), vf_e.pid.dzp, vf_e.pid.dzn, vf_e.pid.tm, vf_e.ajuste.fit_E4_identificado)};
vf_Ts = 0.05;
vf_p = parametros_aero2('nominal');
vf_E = escenarios(vf_Ts);
vf_seg = vf_E(strcmp({vf_E.nombre}, 'seguimiento'));
close all

if isempty(which('rlDQNAgent'))
    vf_V(end+1, :) = {'6. Reinforcement Learning Toolbox', 'OMITIDA', 'No esta instalado en esta PC'};
else
    fprintf('6. Mini entrenamiento de 6 episodios...\n');
    try
        rng(0);
        vf_cfg = config_entrenamiento('propuesto');
        vf_cfg.warm = 64;
        [vf_env, vf_oi, vf_ai, vf_cfg] = crear_entorno(vf_cfg, vf_p);
        vf_ag = crear_agente_dqn(vf_oi, vf_ai, vf_cfg);
        vf_dir = fullfile(tempdir, 'aero2_verificacion');
        if exist(vf_dir, 'dir')
            rmdir(vf_dir, 's');
        end
        vf_opt = rlTrainingOptions('MaxEpisodes', 6, 'MaxStepsPerEpisode', 400, 'StopTrainingCriteria', 'EpisodeCount', 'StopTrainingValue', 6, ...
            'SaveAgentCriteria', 'EvaluationStatistic', 'SaveAgentValue', -Inf, 'SaveAgentDirectory', vf_dir, 'Plots', 'none', 'Verbose', false);
        vf_evl = rlEvaluator('EvaluationFrequency', 3, 'NumEpisodes', 1, 'RandomSeeds', 1000);
        vf_t = tic;
        vf_res = train(vf_ag, vf_env, vf_opt, 'Evaluator', vf_evl);
        vf_t = toc(vf_t);
        [vf_pt, vf_tab] = seleccionar_mejor_agente(vf_dir, vf_ag, vf_cfg, vf_p);
        vf_ok = isequal(size(vf_pt.W1), [64 4]) && isequal(size(vf_pt.W3), [9 64]) && size(vf_tab, 1) >= 2;
        vf_np = sum(vf_res.EpisodeSteps);
        vf_V(end+1, :) = {'6. Entorno, agente, train y seleccion', vf_est{vf_ok + 1}, sprintf('%d pasos en %.0f s (%.1f ms/paso); 600 episodios: ~%.0f min por semilla en MATLAB', ...
            vf_np, vf_t, 1000*vf_t/vf_np, vf_t/vf_np*600*400/60)};
    catch vf_err
        vf_V(end+1, :) = {'6. Entorno, agente, train y seleccion', 'FALLA', vf_err.message};
    end
end
fprintf('%s\n', vf_V{end, 1});

if isempty(which('new_system'))
    vf_V(end+1, :) = {'7. Modelos de Simulink', 'OMITIDA', 'Simulink no esta instalado en esta PC'};
else
    fprintf('7. Construyendo y simulando los modelos de Simulink...\n');
    try
        preparar_despliegue;
        hw.Vsat = 24;
        rei_blq.Vsat = 24;
        pol_blq = struct('W1', vf_pol.W1, 'b1', vf_pol.b1, 'W2', vf_pol.W2, 'b2', vf_pol.b2, 'W3', vf_pol.W3, 'b3', vf_pol.b3, ...
            'A', vf_pol.A(:), 'thn', vf_pol.thn, 'wn', vf_pol.wn, 'Vmax', 24, 'Ts', vf_Ts, 'Vsat', 24, 'th_paro', 50*pi/180);
        load_system(fullfile(r.raiz, 'simulink', 'aero2_control_sim.slx'));
        vf_ref = [85.582, 100.247];
        vf_txt = '';
        vf_ok = true;
        vf_ctl = {'rei', 'dqn'};
        for vf_k = 1:2
            preparar_corrida('seguimiento', vf_ctl{vf_k});
            vf_out = sim('aero2_control_sim');
            if isa(vf_out, 'Simulink.SimulationOutput') && any(strcmp(vf_out.who, 'log_ctrl'))
                vf_L = vf_out.log_ctrl;
            else
                vf_L = log_ctrl;
            end
            vf_SS.t = vf_L.time;
            vf_SS.refc = vf_L.signals.values(:, 1);
            vf_SS.th = vf_L.signals.values(:, 2);
            vf_SS.u = vf_L.signals.values(:, 3);
            vf_mm = metricas(vf_SS, vf_Ts);
            vf_ok = vf_ok && abs(vf_mm.IAE/vf_ref(vf_k) - 1) < 0.06 && ~any(vf_L.signals.values(:, 7));
            vf_txt = [vf_txt sprintf('%s: IAE %.1f (MATLAB %.1f)  ', upper(vf_ctl{vf_k}), vf_mm.IAE, vf_ref(vf_k))];
        end
        if ~vf_ok
            try
                vf_txt = [vf_txt sprintf('| RT_u: Integrity=%s, Deterministic=%s', get_param('aero2_control_sim/RT_u', 'Integrity'), get_param('aero2_control_sim/RT_u', 'Deterministic'))];
            catch
            end
        end
        vf_V(end+1, :) = {'7. Modelos de Simulink (SIL)', vf_est{vf_ok + 1}, vf_txt};
        close_system('aero2_control_sim', 0);
        if isempty(which('quarc_library'))
            vf_V(end+1, :) = {'8. Bloques HIL de QUARC', 'OMITIDA', 'QUARC no esta en esta PC: aero2_control_quarc.slx tiene bloques marcadores; repetir en el CPB05'};
        else
            vf_V(end+1, :) = {'8. Bloques HIL de QUARC', 'REVISAR', 'Abrir simulink/aero2_control_quarc.slx y revisar los avisos "Configura a mano" de arriba'};
        end
    catch vf_err
        vf_V(end+1, :) = {'7. Modelos de Simulink (SIL)', 'FALLA', vf_err.message};
    end
end

fprintf('9. Conexion con Python...\n');
try
    vf_json = exportar_config_python('propuesto', 1, r, 'nominal');
    [vf_st, vf_out9] = system(sprintf('"%s" "%s" verificar "%s" "%s"', python_ejecutable(), fullfile(r.raiz, 'python', 'aero2_dqn.py'), vf_json, fullfile(r.resultados, 'pol_prototipo.mat')));
    vf_tok = regexp(vf_out9, 'IAE_REI=([\d.]+) IAE_DQN=([\d.]+) T600=([\d.]+) NUMPY=(\S+)', 'tokens', 'once');
    if vf_st ~= 0 || isempty(vf_tok)
        vf_V(end+1, :) = {'9. Python (mismo entorno y DQN)', 'FALLA', sprintf('Python: %s | salida: %s', python_ejecutable(), strtrim(vf_out9(max(1, end-300):end)))};
    else
        vf_n9 = str2double(vf_tok(1:3));
        vf_ok = abs(vf_n9(1) - 85.582) < 0.05 && abs(vf_n9(2) - 100.247) < 0.5;
        vf_V(end+1, :) = {'9. Python (mismo entorno y DQN)', vf_est{vf_ok + 1}, sprintf('IAE RE+I %.3f, DQN %.3f (iguales a MATLAB); 600 episodios: ~%.0f min por semilla, semillas en paralelo; numpy %s', vf_n9, vf_tok{4})};
    end
catch vf_err
    vf_V(end+1, :) = {'9. Python (mismo entorno y DQN)', 'FALLA', vf_err.message};
end

fprintf('\n%-42s %-9s %s\n', 'Prueba', 'Estado', 'Detalle');
fprintf('%s\n', repmat('-', 1, 130));
for vf_k = 1:size(vf_V, 1)
    fprintf('%-42s %-9s %s\n', vf_V{vf_k, :});
end
