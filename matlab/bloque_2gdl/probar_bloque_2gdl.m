function ok = probar_bloque_2gdl()
carpeta = fileparts(mfilename('fullpath'));
addpath(carpeta);
d = load(fullfile(carpeta, 'prueba_bloque_2gdl.mat'));
h = 0.002;
ok = true;
estado = {'FALLA', 'PASA'};
fprintf('\nPrueba de los bloques de 2 GDL fuera de Simulink, paso base de %.0f ms\n', 1000*h);
nombres = fieldnames(d);
for i = 1:numel(nombres)
    if ~strncmp(nombres{i}, 'caso', 4)
        continue;
    end
    p = d.(nombres{i});
    f = str2func(p.funcion);
    clear(p.funcion);
    m = round(p.Ts/h);
    N = size(p.V, 1);
    V = zeros(N, 2);
    R = zeros(N, 10);
    for j = 0:(N - 1)*m
        k = floor(j/m) + 1;
        [v, reg] = f(p.cuentas(k, 1), p.cuentas(k, 2), p.modo, p.ref_manual(:)', j*h);
        if mod(j, m) == 0
            V(k, :) = v';
            R(k, :) = reg';
        end
    end
    clear(p.funcion);
    dif = max(max(abs(V - p.V)));
    difr = max(max(abs(R - p.registro)));
    bien = dif < 1e-6 && difr < 1e-6;
    ok = ok && bien;
    fprintf('  %-15s modo %d, guinada del Aero %+d: %d pasos, diferencia con Python %.1e V, registro %.1e, signo detectado %+d -> %s\n', ...
        p.funcion, p.modo, p.sy, N, dif, difr, R(end, 10), estado{bien + 1});
end
f = @aero2_dqn_2gdl;
clear('aero2_dqn_2gdl');
[v1, r1] = f(0, 0, 1, [0 0], 0);
[v2, r2] = f(400, 0, 1, [0 0], 0.05);
[v3, r3] = f(0, 0, 1, [0 0], 0.1);
paro = all(v2 == 0) && all(v3 == 0) && r3(9) == 1;
for j = 3:40
    [v3, r3] = f(400, 0, 1, [0 0], j*0.05);
end
paro = paro && all(v3 == 0) && r3(9) == 1;
t_re = -1;
for j = 41:120
    [v5, r5] = f(0, 0, 1, [0 0], j*0.05);
    if t_re < 0 && r5(9) == 0
        t_re = (j - 40)*0.05;
    end
end
rearme = t_re >= 1.5 - 1e-9 && t_re <= 1.6 + 1e-9;
clear('f');
clear('aero2_dqn_2gdl');
f = @aero2_dqn_2gdl;
[v6, r6] = f(0, 0, 1, [0 0], 0);
[v6, r6] = f(400, 0, 1, [0 0], 0.05);
p1 = r6(9) == 1;
[v6, r6] = f(400, 0, 0, [0 0], 0.1);
[v6, r6] = f(0, 0, 0, [0 0], 0.15);
p3 = r6(9) == 0 && all(v6 == 0);
[v6, r6] = f(0, 0, 1, [0 0], 0.2);
manual = p1 && p3 && r6(9) == 0;
clear('f');
clear('aero2_dqn_2gdl');
f = @aero2_dqn_2gdl;
[v4, r4] = f(0, 0, 0, [0 0], 0);
apagado = true;
for j = 1:100
    [v4, r4] = f(0, 0, 0, [0 0], j*0.05);
    apagado = apagado && all(v4 == 0);
end
clear('aero2_dqn_2gdl');
bien = paro && apagado && rearme && manual;
ok = ok && bien;
fprintf('  paro sostenido mientras el cabeceo sigue en 50 grados %d, rearme %.2f s despues de volver a 0 grados %d, modo 0 y de regreso reinicia el control %d, modo 0 apaga los motores %d -> %s\n', paro, t_re, rearme, manual, apagado, estado{bien + 1});
if ~ok
    error('La prueba de los bloques de 2 GDL fallo: no los uses en el Aero y avisa.');
end
end
