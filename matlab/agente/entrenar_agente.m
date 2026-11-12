function salida = entrenar_agente(nombre, semilla)
if nargin < 1
    nombre = 'propuesto';
end
r = configurar();
cfg = config_entrenamiento(nombre);
if nargin >= 2
    cfg.semilla = semilla;
end
pnom = parametros_aero2(cfg.modelo);
rng(cfg.semilla);
[env, obsInfo, actInfo, cfg] = crear_entorno(cfg, pnom);
agente = crear_agente_dqn(obsInfo, actInfo, cfg);
etiqueta = sprintf('%s_s%d', nombre, cfg.semilla);
dirAg = fullfile(r.resultados, ['puntos_' etiqueta]);
if exist(dirAg, 'dir')
    rmdir(dirAg, 's');
end
opt = rlTrainingOptions('MaxEpisodes', cfg.episodios, 'MaxStepsPerEpisode', round(cfg.T/cfg.Ts), ...
    'ScoreAveragingWindowLength', 25, 'StopTrainingCriteria', 'EpisodeCount', 'StopTrainingValue', cfg.episodios, ...
    'SaveAgentCriteria', 'EvaluationStatistic', 'SaveAgentValue', -Inf, 'SaveAgentDirectory', dirAg, ...
    'Plots', 'training-progress', 'Verbose', false);
evl = rlEvaluator('EvaluationFrequency', cfg.evalcada, 'NumEpisodes', 1, 'RandomSeeds', 1000);
reloj = tic;
resultado = train(agente, env, opt, 'Evaluator', evl);
tiempo = toc(reloj);
[pol, tabla] = seleccionar_mejor_agente(dirAg, agente, cfg, pnom);
curva.episodio = resultado.EpisodeIndex(:);
curva.recompensa = resultado.EpisodeReward(:);
curva.promedio = resultado.AverageReward(:);
curva.pasos = resultado.EpisodeSteps(:);
try
    curva.evaluacion = resultado.EvaluationStatistic(:);
catch
    curva.evaluacion = nan(size(curva.episodio));
end
Jval = min(tabla(:, 4));
criterio = 'nominal';
if cfg.dr.activa
    criterio = 'robusto';
end
save(fullfile(r.resultados, ['agente_' etiqueta '.mat']), 'agente', 'pol', 'cfg', 'pnom', 'curva', 'tabla', 'tiempo', 'Jval', 'criterio');
actualizar_agente_principal(r, nombre, etiqueta, Jval, pnom.fuente, criterio);
graficar_entrenamiento(curva, tabla, pol, cfg, fullfile(r.img, ['entrenamiento_' nombre '.png']));
fprintf('%s: %.1f min, punto de control elegido en el episodio %d\n', etiqueta, tiempo/60, pol.episodio);
salida = struct('pol', pol, 'curva', curva, 'tabla', tabla, 'tiempo', tiempo, 'cfg', cfg);
end
