function [u, t] = muestrear_senal(cambios, T, Ts)
t = (0:round(T/Ts)-1)'*Ts;
idx = zeros(size(t));
for i = 1:size(cambios, 1)
    idx(t >= cambios(i, 1) - 1e-9) = i;
end
u = cambios(max(idx, 1), 2);
end
