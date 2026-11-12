function r = configurar()
r.raiz = fileparts(fileparts(mfilename('fullpath')));
r.matlab = fullfile(r.raiz, 'matlab');
addpath(genpath(r.matlab));
r.datos = fullfile(r.raiz, 'datos');
r.sinteticos = fullfile(r.datos, 'sinteticos');
r.resultados = fullfile(r.raiz, 'resultados');
r.img = fullfile(r.raiz, 'assets', 'img');
r.tablas = fullfile(r.raiz, '_includes', 'tablas');
carpetas = {r.datos, r.sinteticos, r.resultados, r.img, r.tablas};
for i = 1:numel(carpetas)
    if ~exist(carpetas{i}, 'dir')
        mkdir(carpetas{i});
    end
end
end
