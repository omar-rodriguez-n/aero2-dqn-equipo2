function k = ajustar_escala(factor)
r = configurar();
archivo = fullfile(r.datos, 'escala_senales.mat');
if exist(archivo, 'file') ~= 2
    error('No existe %s: corre calibrar_senales primero.', archivo);
end
e = load(archivo);
e.k = max(e.k*factor, 0.3);
save(archivo, '-struct', 'e');
k = e.k;
fprintf('Nueva escala de E1-E4: k = %.2f\n', k);
end
