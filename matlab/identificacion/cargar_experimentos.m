function D = cargar_experimentos(carpeta, prefijo, Ts)
lista = dir(fullfile(carpeta, [prefijo '_*.mat']));
D = {};
for i = 1:numel(lista)
    s = load(fullfile(carpeta, lista(i).name), 'c');
    c = s.c;
    t = (c.t(1):Ts:c.t(end))';
    d.nombre = lista(i).name;
    d.t = t - t(1);
    d.theta = interp1(c.t, c.theta, t, 'linear');
    d.u = interp1(c.t, c.u, t, 'previous');
    D{end+1} = d;
end
if isempty(D)
    error('No hay archivos %s_*.mat en %s', prefijo, carpeta);
end
end
