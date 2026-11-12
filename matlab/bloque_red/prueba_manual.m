function [V, u, paro, theta_grados] = prueba_manual(cuentas, u_manual, habilitar, t)
signo_encoder = 1;
mezcla = [1; -1];
Vsat = 6;
paro_grados = 50;
persistent parado
if isempty(parado)
    parado = false;
end
theta_grados = signo_encoder*360/2880*double(cuentas) + 0*t;
if abs(theta_grados) > paro_grados
    parado = true;
end
if parado || habilitar < 0.5
    u = 0;
else
    u = min(max(u_manual, -Vsat), Vsat);
end
V = mezcla*u;
paro = double(parado);
end
