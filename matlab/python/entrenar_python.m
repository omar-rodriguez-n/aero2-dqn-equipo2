function d = entrenar_python(nombre, semillas)
if nargin < 1
    nombre = 'propuesto';
end
if nargin < 2
    semillas = 1;
end
r = configurar();
[archivo, cfg] = exportar_config_python(nombre, semillas, r);
script = fullfile(r.raiz, 'python', 'aero2_dqn.py');
fprintf('Entrenando %s en Python con %d semilla(s) en paralelo...\n', nombre, numel(semillas));
estado = system(sprintf('"%s" "%s" entrenar "%s"', python_ejecutable(), script, archivo), '-echo');
if estado ~= 0
    error('Python termino con error (codigo %d). Revisa pyenv y que esten numpy y scipy: pip install numpy scipy', estado);
end
for s = semillas
    etiqueta = sprintf('%s_s%d', nombre, s);
    e = load(fullfile(r.resultados, ['agente_' etiqueta '.mat']), 'Jval', 'pnom', 'criterio');
    actualizar_agente_principal(r, nombre, etiqueta, e.Jval, char(e.pnom.fuente), char(e.criterio));
end
d = load(fullfile(r.resultados, ['agente_' nombre '.mat']));
d.pol.modo = char(d.pol.modo);
graficar_entrenamiento(d.curva, d.tabla, d.pol, cfg, fullfile(r.img, ['entrenamiento_' nombre '.png']));
fprintf('Agente principal %s: episodio %d, J_val %.1f\n', nombre, d.pol.episodio, d.Jval);
end
