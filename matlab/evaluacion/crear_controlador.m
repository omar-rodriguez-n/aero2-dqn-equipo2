function c = crear_controlador(tipo, datos, p, Vsat)
if nargin < 4
    Vsat = p.Vmax;
end
c.tipo = tipo;
c.Vsat = Vsat;
c.z = 0;
c.Ts = datos.Ts;
if strcmp(tipo, 'dqn')
    c.pol = datos;
else
    c.K = datos.K;
end
end
