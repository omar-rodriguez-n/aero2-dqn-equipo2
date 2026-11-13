function e = gemelo2_escenario(nombre, Ts)
if nargin < 2
    Ts = 0.05;
end
switch nombre
    case 'seguimiento'
        T = 64; cp = [2 10; 18 -10; 34 15; 50 0]; cy = [10 40; 26 -40; 42 0];
    case 'validacion'
        T = 40; cp = [2 12; 14 -8; 26 4]; cy = [8 30; 20 -20; 32 10];
    case 'suave'
        T = 48; cp = [2 8; 26 0]; cy = [10 20; 34 0];
    case 'perturbacion'
        T = 40; cp = [2 10]; cy = [2 20];
    otherwise
        error('Escenario desconocido: %s', nombre);
end
N = round(T/Ts);
t = (0:N)'*Ts;
e.t = t;
e.refp = zeros(N + 1, 1);
e.refy = zeros(N + 1, 1);
for i = 1:size(cp, 1)
    e.refp(t >= cp(i, 1)) = cp(i, 2)*pi/180;
end
for i = 1:size(cy, 1)
    e.refy(t >= cy(i, 1)) = cy(i, 2)*pi/180;
end
e.tdp = zeros(N + 1, 1);
e.tdy = zeros(N + 1, 1);
if strcmp(nombre, 'perturbacion')
    e.tdp(t >= 15 & t < 20) = 0.004;
    e.tdy(t >= 27 & t < 32) = 0.004;
end
e.nombre = nombre;
end
