function [u, accion, west, paro] = ctrl_dqn_bloque(theta, ref, habilitar, pol_blq)
persistent th_ant u_ant parado iniciado
if isempty(iniciado)
    iniciado = true;
    th_ant = theta;
    u_ant = 0;
    parado = false;
end
west = (theta - th_ant)/pol_blq.Ts;
th_ant = theta;
if abs(theta) > pol_blq.th_paro
    parado = true;
end
if parado || habilitar < 0.5
    u_ant = 0;
    u = 0;
    accion = 0;
    paro = double(parado);
    return
end
o = [(ref - theta)/pol_blq.thn; west/pol_blq.wn; ref/pol_blq.thn; u_ant/pol_blq.Vmax];
h1 = max(pol_blq.W1*o + pol_blq.b1, 0);
h2 = max(pol_blq.W2*h1 + pol_blq.b2, 0);
q = pol_blq.W3*h2 + pol_blq.b3;
[~, accion] = max(q);
u = min(max(u_ant + pol_blq.A(accion), -pol_blq.Vsat), pol_blq.Vsat);
u_ant = u;
paro = 0;
end
