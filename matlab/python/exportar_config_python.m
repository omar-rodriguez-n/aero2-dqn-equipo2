function [archivo, cfg] = exportar_config_python(nombre, semillas, r, fuente)
cfg = config_entrenamiento(nombre);
if nargin < 4
    fuente = cfg.modelo;
end
pnom = parametros_aero2(fuente);
cfg.Vmax = pnom.Vmax;
if strcmp(cfg.modo, 'incremental')
    cfg.A = cfg.dU;
else
    cfg.A = linspace(-pnom.Vmax, pnom.Vmax, cfg.niveles);
end
rd = disenar_rei(pnom, cfg.Ts);
ent.cfg = cfg;
ent.pnom = pnom;
ent.escenarios = escenarios(cfg.Ts);
ent.semillas = semillas;
ent.resultados = r.resultados;
ent.K_rei = rd.K;
archivo = fullfile(tempdir, ['aero2_' nombre '.json']);
fid = fopen(archivo, 'w');
fprintf(fid, '%s', jsonencode(ent));
fclose(fid);
end
