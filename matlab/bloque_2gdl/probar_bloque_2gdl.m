function ok = probar_bloque_2gdl()
carpeta = fileparts(mfilename('fullpath'));
d = load(fullfile(carpeta, 'prueba_bloque_2gdl.mat'));
nombres = {'red_dqn_2gdl', 'lqr_2gdl'};
h = 0.002;
ok = true;
fprintf('\nPrueba de los controladores de 2 GDL (sin Simulink), paso base de %.0f ms\n', 1000*h);
for i = 1:numel(nombres)
    p = d.(nombres{i});
    f = str2func(nombres{i});
    clear(nombres{i});
    m = round(p.Ts/h);
    N = size(p.u, 1);
    u = zeros(N, 2);
    for j = 0:N*m - 1
        k = floor(j/m) + 1;
        [V, uj] = f(p.cuentas(k, 1), p.cuentas(k, 2), p.ref_grados(k, 1), p.ref_grados(k, 2), 1, j*h);
        if mod(j, m) == 0
            u(k, :) = uj';
        end
    end
    dif = max(abs(u(:) - p.u(:)));
    salida = abs(V(1) - uj(1)) < 1e-12 && abs(V(2) - uj(2)) < 1e-12;
    [Vp, up, paro1] = f(400, 0, 0, 0, 1, N*m*h);
    [Vq, uq, paro2] = f(0, 0, 0, 0, 1, N*m*h + h);
    paro = paro1 == 1 && paro2 == 1 && all(Vp == 0) && all(Vq == 0);
    clear(nombres{i});
    [Vh, uh] = f(0, 0, 10, 20, 0, 0);
    apagado = all(uh == 0) && all(Vh == 0);
    clear(nombres{i});
    bien = dif < 1e-6 && salida && paro && apagado;
    ok = ok && bien;
    estado = {'FALLA', 'PASA'};
    fprintf('  %s: %d pasos de control, diferencia maxima con el gemelo %.1e V, salida %d, paro enclavado %d, habilitar en 0 apaga %d -> %s\n', ...
        nombres{i}, N, dif, salida, paro, apagado, estado{bien + 1});
end
if ~ok
    error('La prueba de los bloques de 2 GDL fallo: no los uses en el Aero y avisa.');
end
end
