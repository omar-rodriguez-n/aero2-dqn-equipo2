function archivo = exportar_senales()
r = configurar();
S = senales_identificacion(1);
archivo = fullfile(r.raiz, 'config', 'senales_identificacion.json');
fid = fopen(archivo, 'w');
fprintf(fid, '%s', jsonencode(S));
fclose(fid);
end
