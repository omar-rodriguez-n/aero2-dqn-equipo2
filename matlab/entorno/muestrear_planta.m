function p = muestrear_planta(pnom, dr)
p = pnom;
if ~dr.activa
    return
end
nombres = {'Jp', 'Dp', 'Ksp', 'Kp', 'Kn'};
for i = 1:numel(nombres)
    p.(nombres{i}) = pnom.(nombres{i})*(1 + (2*rand - 1)*dr.rel);
end
p.Kn = p.Kn*(1 + (2*rand - 1)*dr.asim);
p.dzp = intervalo(pnom.dzp, dr.dz, inf);
p.dzn = intervalo(pnom.dzn, dr.dz, inf);
p.cp = intervalo(pnom.cp, dr.curv, 1);
p.cn = intervalo(pnom.cn, dr.curv, 1);
p.tm = intervalo(pnom.tm, dr.tm, inf);
p.tc = intervalo(pnom.tc, dr.tc, inf);
p.retardo = double(rand < dr.pretardo);
end

function v = intervalo(nominal, ancho, maximo)
lo = max(nominal - ancho/2, 0);
v = min(lo + rand*ancho, maximo);
end
