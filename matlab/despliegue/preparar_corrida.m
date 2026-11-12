function preparar_corrida(escenario, controlador)
E = escenarios(0.05);
e = E(strcmp({E.nombre}, escenario));
if isempty(e)
    error('Escenario desconocido: %s', escenario);
end
assignin('base', 'ref_ts', [e.t, e.ref]);
assignin('base', 'dv_ts', [e.t, e.dv]);
assignin('base', 'td_ts', [e.t, e.td]);
assignin('base', 'T_exp', e.t(end));
assignin('base', 'sel_ctrl', 1 + strcmp(controlador, 'rei'));
if any(e.td ~= 0)
    fprintf('Aviso: %s usa par externo; en la planta real aplicalo fisicamente o usa perturbacion_voltaje.\n', escenario);
end
fprintf('%s con %s: %.0f s. Guardar como EXP_%s_%s_NN.\n', escenario, upper(controlador), e.t(end), escenario, controlador);
end
