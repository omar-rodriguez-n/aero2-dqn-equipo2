function M = ver_corrida_2gdl(archivo, controlador)
carpeta = fileparts(mfilename('fullpath'));
addpath(carpeta);
addpath(fullfile(fileparts(carpeta), 'gemelo2'));
s = load(archivo);
c = fieldnames(s);
D = double(s.(c{1}));
if size(D, 1) < size(D, 2)
    D = D';
end
if size(D, 2) ~= 11
    error('El archivo debe traer el tiempo y las 10 senales de registro (tiene %d columnas). Revisa que el To Host File reciba la salida registro del bloque.', size(D, 2));
end
t = D(:, 1);
R = D(:, 2:end);
modo = mode(R(R(:, 7) > 0, 7));
if isempty(modo) || isnan(modo)
    modo = 0;
end
if nargin < 2 || isempty(controlador)
    if ~isempty(strfind(lower(archivo), 'lqr'))
        controlador = 'aero2_lqr_2gdl';
    else
        controlador = 'aero2_dqn_2gdl';
    end
end
k2 = find(R(:, 8) == 2, 1);
G = [];
if modo > 0 && ~isempty(k2)
    ref = [0 0];
    if modo >= 3
        ref = [R(end, 3), R(end, 4)];
    end
    sy = R(end, 10);
    if sy == 0
        sy = 1;
    end
    G = simular_2gdl(controlador, modo, ref, min(t(end) - t(1), 120), sy, [], false);
    G.t = G.t + t(1);
end
[~, nombre] = fileparts(archivo);
graficar_registro(D, sprintf('%s (modo %d)', strrep(nombre, '_', ' '), modo), G);
M = struct();
if isempty(k2)
    fprintf('La corrida nunca llego a la fase de control (fase 2). Ultimo estado: fase %d, paro %d.\n', R(end, 8), R(end, 9));
    explicar_paro(R(end, 9));
    return;
end
dt = median(diff(t));
k = k2:size(R, 1);
eth = R(k, 3) - R(k, 1);
eps_ = mod(R(k, 4) - R(k, 2) + 180, 360) - 180;
M.IAE_cabeceo = sum(abs(eth))*dt;
M.IAE_guinada = sum(abs(eps_))*dt;
M.error_final_cabeceo = mean(abs(eth(max(1, end - round(2/dt)):end)));
M.error_final_guinada = mean(abs(eps_(max(1, end - round(2/dt)):end)));
M.V_rms = sqrt(mean(R(k, 5:6).^2));
M.signo_detectado = R(end, 10);
M.paro = R(end, 9);
M.inicio_control_s = t(k2) - t(1);
fprintf('\n%s\n', nombre);
fprintf('  control desde t = %.1f s, signo de guinada %+d, paro %d\n', M.inicio_control_s, M.signo_detectado, M.paro);
fprintf('  IAE cabeceo %.1f deg s, IAE guinada %.1f deg s\n', M.IAE_cabeceo, M.IAE_guinada);
fprintf('  error en los ultimos 2 s: cabeceo %.2f deg, guinada %.2f deg\n', M.error_final_cabeceo, M.error_final_guinada);
fprintf('  voltaje RMS: V0 %.1f V, V1 %.1f V\n', M.V_rms(1), M.V_rms(2));
explicar_paro(M.paro);
end

function explicar_paro(c)
switch c
    case 1
        fprintf('  PARO: el cabeceo paso de 40 grados.\n');
    case 2
        fprintf('  PARO: la guinada paso de 250 grados desde donde arranco.\n');
    case 3
        fprintf('  PARO: con 12 V en el rotor trasero, en los dos sentidos, la guinada no se movio 8 grados. Revisa el seguro de guinada y que el rotor trasero gire.\n');
end
end
