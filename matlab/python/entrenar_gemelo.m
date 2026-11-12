function entrenar_gemelo(semillas, agentes)
if nargin < 1
    semillas = 1:3;
end
if nargin < 2
    agentes = {'gemelo_15V', 'gemelo_24V'};
end
r = configurar();
py = python_ejecutable();
carpeta = fullfile(r.raiz, 'python');
for i = 1:numel(agentes)
    if isempty(semillas)
        orden = sprintf('"%s" "%s" seleccionar %s', py, fullfile(carpeta, 'aero2_gemelo.py'), agentes{i});
    else
        fprintf('Entrenando %s en Python con las semillas %s...\n', agentes{i}, mat2str(semillas));
        orden = sprintf('"%s" "%s" entrenar %s %s', py, fullfile(carpeta, 'aero2_gemelo.py'), agentes{i}, num2str(semillas));
    end
    correr(orden);
end
correr(sprintf('"%s" "%s"', py, fullfile(carpeta, 'exportar_bloque.py')));
addpath(fullfile(r.matlab, 'bloque_red'));
rehash;
crear_bloque_red();
end

function correr(orden)
estado = system(orden, '-echo');
if estado ~= 0
    error('Python termino con error. Revisa que esten instalados: python -m pip install numpy scipy');
end
end
