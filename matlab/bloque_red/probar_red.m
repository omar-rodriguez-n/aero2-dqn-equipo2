function ok = probar_red()
carpeta = fileparts(mfilename('fullpath'));
d = load(fullfile(carpeta, 'prueba_bloque_red.mat'));
nombres = {'red_dqn_15V', 'red_dqn_24V'};
h = 0.002;
ok = true;
fprintf('\nPrueba de las funciones de la red (sin Simulink), paso base de %.0f ms\n', 1000*h);
for i = 1:numel(nombres)
    p = d.(nombres{i});
    f = str2func(nombres{i});
    clear(nombres{i});
    m = round(p.Ts/h);
    N = numel(p.u);
    u = zeros(N, 1);
    for j = 0:N*m - 1
        k = floor(j/m) + 1;
        [V, uj] = f(p.cuentas(k), p.ref_grados(k), 1, j*h);
        if mod(j, m) == 0
            u(k) = uj;
        end
    end
    dif = max(abs(u - p.u));
    mezcla = abs(V(1) - uj) < 1e-12 && abs(V(2) + uj) < 1e-12;
    [Vp, up, paro1] = f(420, 0, 1, N*m*h);
    [Vq, uq, paro2] = f(0, 0, 1, N*m*h + h);
    paro = paro1 == 1 && paro2 == 1 && all(Vp == 0) && all(Vq == 0);
    clear(nombres{i});
    [Vh, uh] = f(0, 10, 0, 0);
    apagado = uh == 0 && all(Vh == 0);
    clear(nombres{i});
    bien = dif < 1e-6 && mezcla && paro && apagado;
    ok = ok && bien;
    estado = {'FALLA', 'PASA'};
    fprintf('  %s: %d pasos de control, diferencia maxima con el gemelo %.1e V, mezcla %d, paro enclavado %d, habilitar en 0 apaga %d -> %s\n', ...
        nombres{i}, N, dif, mezcla, paro, apagado, estado{bien + 1});
end
if ~ok
    error('La prueba de la red fallo: no la uses en el Aero y avisa.');
end
end
