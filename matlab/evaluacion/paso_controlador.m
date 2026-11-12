function [u, c, a] = paso_controlador(c, thm, west, ref, uprev)
a = 0;
if strcmp(c.tipo, 'dqn')
    o = observacion_dqn(c.pol, ref - thm, west, ref, uprev, c.z);
    a = politica_dqn(c.pol, o);
    if strncmp(c.pol.modo, 'incremental', 11)
        u = uprev + c.pol.A(a);
    else
        u = c.pol.A(a);
    end
    u = min(max(u, -c.Vsat), c.Vsat);
else
    v = -(c.K(1)*(thm - ref) + c.K(2)*west + c.K(3)*c.z);
    dz = (ref - thm)*c.Ts;
    du = -c.K(3)*dz;
    if ~((v > c.Vsat && du > 0) || (v < -c.Vsat && du < 0))
        c.z = c.z + dz;
    end
    u = min(max(v, -c.Vsat), c.Vsat);
end
end
