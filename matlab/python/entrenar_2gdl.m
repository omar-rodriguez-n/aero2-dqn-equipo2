function entrenar_2gdl(semillas, datos_lab)
if nargin < 1
    semillas = 1:2;
end
r = configurar();
py = python_ejecutable();
carpeta = fullfile(r.raiz, 'python');
if nargin >= 2 && ~isempty(datos_lab)
    fprintf('Calibrando el gemelo de 2 GDL con %s...\n', datos_lab);
    correr(sprintf('"%s" "%s" datos "%s" "%s"', py, fullfile(carpeta, 'recalibrar_2gdl.py'), datos_lab, fullfile(r.raiz, 'config', 'gemelo2_aero2.json')));
end
if ~isempty(semillas)
    fprintf('Entrenando el DQN de 2 GDL en Python con las semillas %s (unos 30 min por semilla)...\n', mat2str(semillas));
    correr(sprintf('"%s" "%s" entrenar %s', py, fullfile(carpeta, 'aero2_2gdl.py'), num2str(semillas)));
end
correr(sprintf('"%s" "%s" seleccionar', py, fullfile(carpeta, 'aero2_2gdl.py')));
correr(sprintf('"%s" "%s"', py, fullfile(carpeta, 'exportar_bloque_2gdl.py')));
addpath(fullfile(r.matlab, 'bloque_2gdl'), fullfile(r.matlab, 'gemelo2'));
rehash;
verificar_gemelo2();
crear_bloque_2gdl();
end

function correr(orden)
estado = system(orden, '-echo');
if estado ~= 0
    error('Python termino con error. Revisa que esten instalados: python -m pip install numpy scipy matplotlib');
end
end
