function [V, u, paro, angulos_grados] = prueba_manual_2gdl(cuentas_cab, cuentas_gui, V0_manual, V1_manual, habilitar, t)
signo_cabeceo = 1;
signo_guinada = 1;
signo_V0 = 1;
signo_V1 = 1;
paro_cabeceo_grados = 40;
paro_guinada_grados = 300;
Vsat = 10;
persistent parado u_ant
if isempty(parado)
    parado = false;
end
theta = signo_cabeceo*2*pi/2880*double(cuentas_cab);
psi = signo_guinada*2*pi/4096*double(cuentas_gui);
angulos_grados = [theta; psi]*180/pi;
angulos_grados = angulos_grados + 0*t;
if abs(angulos_grados(1)) > paro_cabeceo_grados || abs(angulos_grados(2)) > paro_guinada_grados
    parado = true;
end
if parado || habilitar < 0.5
    u_ant = [0; 0];
else
    u_ant = [min(max(V0_manual, -Vsat), Vsat); min(max(V1_manual, -Vsat), Vsat)];
end
u = u_ant;
V = [signo_V0*u(1); signo_V1*u(2)];
paro = double(parado);
end
