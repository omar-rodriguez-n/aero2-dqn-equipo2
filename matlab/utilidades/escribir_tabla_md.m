function escribir_tabla_md(archivo, encabezados, filas)
fid = fopen(archivo, 'w');
fprintf(fid, '| %s |\n', strjoin(encabezados, ' | '));
fprintf(fid, '|%s\n', repmat(' --- |', 1, numel(encabezados)));
for i = 1:size(filas, 1)
    fprintf(fid, '| %s |\n', strjoin(filas(i, :), ' | '));
end
fprintf(fid, '\n<small>Generada automaticamente el %s</small>\n', datestr(now, 'yyyy-mm-dd HH:MM'));
fclose(fid);
end
