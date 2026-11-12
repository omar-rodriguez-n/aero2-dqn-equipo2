function k = calibrar_senales(nombre)
r = configurar();
s = load(fullfile(r.datos, [nombre '.mat']), 'c');
c = s.c;
d = 180/pi;
g = zeros(1, 2);
dz = zeros(1, 2);
for i = 1:2
    sg = 3 - 2*i;
    m = sg*c.u >= 1.5;
    if nnz(m) < 50
        error('%s no tiene suficientes muestras con |u| >= 1.5 V: repite P2 completo.', nombre);
    end
    b = [c.u(m), ones(nnz(m), 1)] \ (c.theta(m)*d);
    g(i) = b(1);
    dz(i) = -sg*b(2)/b(1);
end
if any(g <= 0)
    error('Pendiente negativa (%.2f y %.2f deg/V): +u no sube el angulo. Corrige hw.signo o hw.mezcla y repite P2.', g(1), g(2));
end
k = min(max(2.7/max(g), 0.5), 1.6);
save(fullfile(r.datos, 'escala_senales.mat'), 'k', 'g', 'dz', 'nombre');
pn = parametros_aero2('nominal');
fprintf('Pendiente estatica: %.2f deg/V con u > 0 y %.2f deg/V con u < 0 (Cuadro 3: %.2f; Aero 2 segun Quanser: ~3).\n', g(1), g(2), pn.Kp/pn.Ksp*d);
fprintf('Zona muerta aproximada: %.2f V y %.2f V.\n', max(dz(1), 0), max(dz(2), 0));
fprintf('Factor de escala para E1-E4: k = %.2f (guardado en datos/escala_senales.mat; preparar_experimento lo aplica solo).\n', k);
end
