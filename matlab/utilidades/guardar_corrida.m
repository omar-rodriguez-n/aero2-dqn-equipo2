function archivo = guardar_corrida(nombre, variable, carpeta)
if nargin < 3
    r = configurar();
    carpeta = r.datos;
end
if evalin('base', sprintf('exist(''%s'', ''var'')', variable))
    L = evalin('base', variable);
else
    salida = evalin('base', 'out');
    L = salida.(variable);
end
c.t = L.time(:);
v = L.signals.values;
if strcmp(variable, 'log_ident')
    c.theta = v(:, 1);
    c.u = v(:, 2);
    c.paro = v(:, 3);
else
    c.ref = v(:, 1);
    c.theta = v(:, 2);
    c.u = v(:, 3);
    c.west = v(:, 4);
    c.dv = v(:, 5);
    c.accion = v(:, 6);
    c.paro = v(:, 7);
end
c.fecha = datestr(now, 'yyyy-mm-dd HH:MM:SS');
archivo = fullfile(carpeta, [nombre '.mat']);
if exist(archivo, 'file') == 2
    error('%s ya existe; usa otro nombre para no sobrescribir datos del laboratorio.', archivo);
end
save(archivo, 'c');
fprintf('Guardado %s (%d muestras, %.1f s)\n', archivo, numel(c.t), c.t(end) - c.t(1));
k = find(c.paro > 0.5, 1);
if ~isempty(k)
    fprintf('Aviso: el paro se activo en t = %.1f s (theta = %.1f deg).\n', c.t(k) - c.t(1), c.theta(k)*180/pi);
end
end
