function [env, obsInfo, actInfo, cfg] = crear_entorno(cfg, pnom)
cfg.Vmax = pnom.Vmax;
if strncmp(cfg.modo, 'incremental', 11)
    cfg.A = cfg.dU;
else
    cfg.A = linspace(-pnom.Vmax, pnom.Vmax, cfg.niveles);
end
nobs = numel(observacion_dqn(cfg, 0, 0, 0, 0, 0));
obsInfo = rlNumericSpec([nobs 1]);
obsInfo.Name = 'observaciones';
actInfo = rlFiniteSetSpec(cfg.A);
actInfo.Name = 'voltaje';
env = rlFunctionEnv(obsInfo, actInfo, @(a, ls) aero2_step(a, ls, cfg), @() aero2_reset(cfg, pnom));
end
