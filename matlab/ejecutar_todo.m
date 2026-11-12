r = configurar();
if ~exist('usar_python', 'var')
    usar_python = true;
end
E0_generar_senales;
if ~isempty(dir(fullfile(r.datos, 'E1_*.mat')))
    carpeta_datos = r.datos;
    identificar_modelo;
else
    warning('Sin datos E1-E4 del Aero 2 en datos/: se entrena con el modelo del Cuadro 3.');
end
if usar_python
    entrenar_python('propuesto', 1:3);
    entrenar_python('propuesto_dr', 1:3);
else
    for s = 1:3
        entrenar_agente('propuesto', s);
        entrenar_agente('propuesto_dr', s);
    end
end
estudio_comparativo;
evaluar_controladores;
analisis_robustez;
