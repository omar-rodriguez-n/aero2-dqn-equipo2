function J = costo_libre(z, seg, Ts)
p = p_normalizado(exp(z(1)), exp(z(2)), exp(z(3)), 0, 0, 0, 0, 0, 0, 0, parametros_aero2('nominal'));
J = 0;
for i = 1:numel(seg)
    th = aero2_simular(zeros(size(seg{i}.th)), p, Ts, seg{i}.x0);
    J = J + sum((th - seg{i}.th).^2);
end
end
