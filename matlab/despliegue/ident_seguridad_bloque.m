function [uo, paro] = ident_seguridad_bloque(theta, u, hw)
persistent parado
if isempty(parado)
    parado = false;
end
if abs(theta) > hw.th_paro
    parado = true;
end
if parado
    uo = 0;
    paro = 1;
else
    uo = min(max(u, -hw.Vsat), hw.Vsat);
    paro = 0;
end
end
