r = configurar();
vg_archivo = fullfile(r.resultados, 'verificacion_gemelo.json');
if exist(vg_archivo, 'file') ~= 2
    error('Falta %s. Genera el archivo con: python python/evaluar_gemelo.py verificacion', vg_archivo);
end
vg = jsondecode(fileread(vg_archivo));
vg_Ts = vg.Ts;
vg_d = 180/pi;
vg_res = struct('nombre', {}, 'dif_theta', {}, 'dif_rotor', {}, 'dif_u', {});
vg_casos = vg.abierto;
vg_Xm = cell(numel(vg_casos), 1);
for vg_i = 1:numel(vg_casos)
    vg_c = vg_casos(vg_i);
    vg_p = vg_c.p;
    vg_p.tipo = 'gemelo';
    vg_X = gemelo_simular(vg_c.u(:), vg_p, vg_Ts);
    vg_Xm{vg_i} = vg_X;
    vg_res(end+1) = struct('nombre', ['lazo abierto: ' vg_c.nombre], 'dif_theta', max(abs(vg_X(:, 1) - vg_c.X(:, 1)))*vg_d, ...
        'dif_rotor', max(max(abs(vg_X(:, 3:4) - vg_c.X(:, 3:4)))), 'dif_u', 0);
end
vg_E = escenarios(vg_Ts);
vg_lazo = vg.cerrado;
vg_Sm = cell(numel(vg_lazo), 1);
for vg_i = 1:numel(vg_lazo)
    vg_c = vg_lazo(vg_i);
    vg_p = vg_c.p;
    vg_p.tipo = 'gemelo';
    vg_e = vg_E(strcmp({vg_E.nombre}, vg_c.escenario));
    if strcmp(vg_c.tipo, 'rei')
        vg_ctrl = crear_controlador('rei', struct('K', vg_c.K(:)', 'Ts', vg_Ts), vg_p, vg_c.Vsat);
        vg_S = gemelo_lazo(vg_ctrl, vg_p, vg_e, vg_Ts);
    else
        vg_a = load(fullfile(r.resultados, vg_c.agente), 'pol');
        vg_pol = vg_a.pol;
        vg_pol.modo = char(vg_pol.modo);
        if strcmp(vg_c.tipo, 'dqn')
            vg_ctrl = crear_controlador('dqn', vg_pol, vg_p, vg_c.Vsat);
            vg_S = gemelo_lazo(vg_ctrl, vg_p, vg_e, vg_Ts);
        else
            vg_blq = struct('W1', vg_pol.W1, 'b1', vg_pol.b1, 'W2', vg_pol.W2, 'b2', vg_pol.b2, 'W3', vg_pol.W3, 'b3', vg_pol.b3, ...
                'A', vg_pol.A(:), 'thn', vg_pol.thn, 'wn', vg_pol.wn, 'Vmax', vg_pol.Vmax, 'Ts', vg_Ts, 'Vsat', vg_c.Vsat, 'th_paro', 50*pi/180);
            clear ctrl_dqn_bloque
            vg_C = gemelo_constantes(vg_p);
            vg_nd = gemelo_retardo(vg_p, vg_Ts, 5);
            vg_N = numel(vg_e.ref) - 1;
            vg_x = [0; 0; 0; 0];
            vg_v1 = 0;
            vg_v2 = 0;
            vg_S = struct('th', zeros(vg_N + 1, 1), 'u', zeros(vg_N + 1, 1));
            for vg_k = 1:vg_N
                vg_thm = round(vg_x(1)/vg_p.q)*vg_p.q;
                vg_u = ctrl_dqn_bloque(vg_thm, vg_e.ref(vg_k), 1, vg_blq);
                vg_v = min(max(vg_u + vg_e.dv(vg_k), -vg_c.Vsat), vg_c.Vsat);
                vg_x = gemelo_avanzar(vg_x, vg_v, vg_v1, vg_v2, vg_e.td(vg_k), vg_C, vg_Ts/5, 5, vg_nd);
                vg_v2 = vg_v1;
                vg_v1 = vg_v;
                vg_S.th(vg_k + 1) = vg_x(1);
                vg_S.u(vg_k + 1) = vg_u;
            end
        end
    end
    vg_Sm{vg_i} = [vg_S.th, vg_S.u];
    vg_n = min(numel(vg_S.th), numel(vg_c.th));
    vg_res(end+1) = struct('nombre', sprintf('lazo cerrado: %s, %s', vg_c.nombre, vg_c.escenario), 'dif_theta', max(abs(vg_S.th(1:vg_n) - vg_c.th(1:vg_n)))*vg_d, ...
        'dif_rotor', 0, 'dif_u', max(abs(vg_S.u(1:vg_n) - vg_c.u(1:vg_n))));
end
fprintf('\n%-62s %14s %16s %10s\n', 'Caso (Python contra MATLAB)', 'theta [deg]', 'rotor [rad/s]', 'u [V]');
fprintf('%s\n', repmat('-', 1, 106));
vg_ok = true;
for vg_i = 1:numel(vg_res)
    fprintf('%-62s %14.2e %16.2e %10.2e\n', vg_res(vg_i).nombre, vg_res(vg_i).dif_theta, vg_res(vg_i).dif_rotor, vg_res(vg_i).dif_u);
    vg_ok = vg_ok && vg_res(vg_i).dif_theta < 1e-6 && vg_res(vg_i).dif_u < 1e-9;
end
vg_estado = {'FALLA', 'PASA'};
fprintf('\nVerificacion cruzada del gemelo: %s (tolerancia 1e-6 grados)\n', vg_estado{vg_ok + 1});
vg_dif_theta = [vg_res.dif_theta];
vg_dif_u = [vg_res.dif_u];
vg_nombres = {vg_res.nombre};
vg_X1 = vg_Xm{1};
save(fullfile(r.resultados, 'verificacion_gemelo_matlab.mat'), 'vg_dif_theta', 'vg_dif_u', 'vg_nombres', 'vg_X1', 'vg_ok', '-v7');
try
    col = colores_galaxia();
    vg_c = vg_casos(1);
    vg_t = (0:numel(vg_c.u))'*vg_Ts;
    f = figure('Position', [100 100 1000 650]);
    subplot(3, 1, 1);
    plot(vg_t, vg_c.X(:, 1)*vg_d, 'Color', col.dqn, 'LineWidth', 2.2); hold on;
    plot(vg_t, vg_X1(:, 1)*vg_d, '--', 'Color', col.medido, 'LineWidth', 1.2);
    ylabel('\theta [deg]'); grid on;
    legend('Python', 'MATLAB', 'Location', 'northeast');
    title(sprintf('Gemelo en lazo abierto: diferencia maxima %.1e grados', vg_res(1).dif_theta));
    subplot(3, 1, 2);
    plot(vg_t, vg_c.X(:, 3:4), 'LineWidth', 2.2); hold on;
    plot(vg_t, vg_X1(:, 3:4), '--', 'Color', col.medido, 'LineWidth', 1.2);
    ylabel('rotores [rad/s]'); grid on;
    subplot(3, 1, 3);
    stairs(vg_t(1:end-1), vg_c.u, 'Color', col.rei, 'LineWidth', 1.2);
    ylabel('u [V]'); xlabel('t [s]'); grid on;
    estilo_figura(f);
    guardar_figura(f, fullfile(r.img, 'gemelo_verificacion_matlab.png'));
catch vg_err
    fprintf('Figura omitida: %s\n', vg_err.message);
end
