function [u, z_int, paro] = ctrl_rei_bloque(theta, ref, habilitar, rei_blq)
persistent th_ant z parado iniciado
if isempty(iniciado)
    iniciado = true;
    th_ant = theta;
    z = 0;
    parado = false;
end
west = (theta - th_ant)/rei_blq.Ts;
th_ant = theta;
if abs(theta) > rei_blq.th_paro
    parado = true;
end
if parado || habilitar < 0.5
    z = 0;
    u = 0;
    z_int = z;
    paro = double(parado);
    return
end
v = -(rei_blq.K(1)*(theta - ref) + rei_blq.K(2)*west + rei_blq.K(3)*z);
dz = (ref - theta)*rei_blq.Ts;
du = -rei_blq.K(3)*dz;
if ~((v > rei_blq.Vsat && du > 0) || (v < -rei_blq.Vsat && du < 0))
    z = z + dz;
end
u = min(max(v, -rei_blq.Vsat), rei_blq.Vsat);
z_int = z;
paro = 0;
end
