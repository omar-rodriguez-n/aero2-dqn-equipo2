function [V, registro] = aero2_manual_2gdl(cuentas_cab, cuentas_gui, modo, ref_manual, t)
paro_cabeceo_grados = 40;
paro_guinada_grados = 250;
persistent parado
if isempty(parado)
    parado = 0;
end
theta = 2*pi/2880*double(cuentas_cab) + 0*t;
psi_enc = 2*pi/4096*double(cuentas_gui);
if parado == 0 && abs(theta)*180/pi > paro_cabeceo_grados
    parado = 1;
end
if parado == 0 && abs(psi_enc)*180/pi > paro_guinada_grados
    parado = 2;
end
if parado == 0 && round(modo) > 0
    V = [min(max(ref_manual(1), -10), 10); min(max(ref_manual(2), -10), 10)];
else
    V = [0; 0];
end
registro = [theta*180/pi; psi_enc*180/pi; 0; 0; V(1); V(2); round(modo); 0; parado; 0];
end
