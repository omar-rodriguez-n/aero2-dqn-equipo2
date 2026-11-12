function p = variar_parametros(pnom, claves, v)
p = pnom;
for k = 1:numel(claves)
    p.(claves{k}) = pnom.(claves{k})*(1 + v(k));
    if strcmp(claves{k}, 'Kp')
        p.Kn = pnom.Kn*(1 + v(k));
    end
end
end
