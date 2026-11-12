function k = calibrar_senales(nombre, carpeta)
r = configurar();
if nargin < 2
    carpeta = r.datos;
end
s = load(fullfile(carpeta, [nombre '.mat']), 'c');
c = s.c;
d = 180/pi;
g = zeros(1, 2);
dz = zeros(1, 2);
th3 = zeros(1, 2);
umax = max(abs(c.u));
for i = 1:2
    sg = 3 - 2*i;
    m = sg*c.u >= 1.5;
    if nnz(m) < 50
        error('%s no tiene suficientes muestras con |u| >= 1.5 V: repite P2 completo.', nombre);
    end
    b = [c.u(m), ones(nnz(m), 1)] \ (c.theta(m)*d);
    g(i) = b(1);
    dz(i) = -sg*b(2)/b(1);
    j = find(sg*c.u >= umax - 1e-6);
    j = j(c.t(j) >= c.t(j(1)) + 1);
    th3(i) = sg*mean(c.theta(j));
end
if any(g <= 0) || any(th3 <= 0)
    error('Pendiente negativa (%.2f y %.2f deg/V): +u no sube el angulo. Corrige hw.signo o hw.mezcla y repite P2.', g(1), g(2));
end
pg = parametros_aero2('gemelo');
s3 = max(sin(max(th3)), sin(0.3/d));
w3 = gemelo_rotor_ss(umax, pg);
k = 0.5;
a8k = 0;
for kk = 0.5:0.01:1.6
    a8 = asin(min(1, s3*(gemelo_rotor_ss(8*kk, pg)/w3)^2))*d;
    a5 = asin(min(1, s3*(gemelo_rotor_ss(5*kk, pg)/w3)^2))*d;
    if a8 <= 28 && 2*a5 <= 40
        k = kk;
        a8k = a8;
    end
end
klin = min(max(2.7/max(g), 0.5), 1.6);
save(fullfile(carpeta, 'escala_senales.mat'), 'k', 'g', 'dz', 'th3', 'klin', 'nombre');
fprintf('Angulo estatico con %+.1f V: %.1f deg; con %+.1f V: %.1f deg.\n', umax, th3(1)*d, -umax, -th3(2)*d);
fprintf('Pendiente entre 1.5 y %.0f V: %.2f deg/V con u > 0 y %.2f deg/V con u < 0. Zona muerta aproximada: %.2f V y %.2f V.\n', umax, g(1), g(2), max(dz(1), 0), max(dz(2), 0));
fprintf('El empuje crece con el cuadrado de la velocidad del rotor: la pendiente a 8 V es varias veces la de 3 V.\n');
fprintf('Factor de escala para E1-E4: k = %.2f (la regla lineal anterior daba %.2f). Prediccion para el nivel mas alto de E2 (%.1f V): %.0f deg.\n', k, klin, 8*k, a8k);
if a8k == 0
    fprintf('Aviso: incluso con k = 0.5 la prediccion pasa de 28 deg. Baja mas la escala con ajustar_escala(0.7) antes de E1.\n');
end
fprintf('Guardado en escala_senales.mat; preparar_experimento lo aplica solo. Si una corrida pasa de 40 deg, usa ajustar_escala(0.8).\n');
end
