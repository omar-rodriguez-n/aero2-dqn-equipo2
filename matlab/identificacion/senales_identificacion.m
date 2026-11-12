function S = senales_identificacion(k)
if nargin < 1
    k = 1;
end
v = @(x) sign(x).*min(round(abs(x)*k*10)/10, 14);
S.escala = k;
S.P1.cambios = [0 0];
S.P1.T = 40;
S.P1.descripcion = 'Prueba con la mano: 0 V, mover el Aero arriba y abajo y al final pasar de 50 grados';
[S.P2.cambios, S.P2.T] = rampa_lenta();
S.P2.descripcion = 'Signos y calibracion: rampa lenta de 0.1 V/s, 0 -> +3 -> -3 -> 0 V';
S.E1.cambios = [0 0; 2 v(5); 10 0; 40 -v(5); 48 0];
S.E1.T = 78;
S.E1.descripcion = 'Oscilacion libre despues de un escalon positivo y uno negativo';
pos = v([0.5 1 1.5 2 3 4 5 6 7 8]);
niv = [0, pos, fliplr(pos(1:end-1)), 0, -pos, -fliplr(pos(1:end-1)), 0];
ret = 16;
S.E2.cambios = [(0:numel(niv)-1)'*ret, niv(:)];
S.E2.T = numel(niv)*ret;
S.E2.retencion = ret;
S.E2.descripcion = 'Escalera de voltajes de ida y vuelta en ambos sentidos';
dob = [6 0.4; -9 0.6; 12 0.4; -6 0.8; 9 0.4; -12 0.6; 6 0.6; -9 0.4; 12 0.8; -6 0.4; 9 0.8; -12 0.4];
c = [0 0];
t = 2;
for i = 1:size(dob, 1)
    a = v(dob(i, 1));
    c = [c; t a; t + dob(i, 2) -a; t + 2*dob(i, 2) 0];
    t = t + 8;
end
S.E3.cambios = c;
S.E3.T = t + 6;
S.E3.descripcion = 'Dobletes de voltaje para la dinamica del rotor';
S.E4.cambios = [0 0; 2 v(3); 12 -v(2); 22 0; 30 v(6); 30.5 -v(6); 31 0; 38 v(4); 46 0; 56 -v(7); 56.6 v(7); 57.2 0; 64 -v(3); 74 0];
S.E4.T = 90;
S.E4.descripcion = 'Escalones y dobletes de validacion cruzada';
end

function [c, t] = rampa_lenta()
c = [0 0];
t = 3;
u = 0;
tramos = [3 5; -3 5; 0 7];
for i = 1:size(tramos, 1)
    s = 0.1*sign(tramos(i, 1) - u);
    while abs(u - tramos(i, 1)) > 1e-9
        u = round((u + s)*10)/10;
        c = [c; t u];
        t = t + 1;
    end
    t = t + tramos(i, 2);
end
end
