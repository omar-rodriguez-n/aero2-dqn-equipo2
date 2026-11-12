function actualizar_agente_principal(r, nombre, etiqueta, Jval, fuente, criterio)
principal = fullfile(r.resultados, ['agente_' nombre '.mat']);
reemplazar = exist(principal, 'file') ~= 2;
if ~reemplazar
    previo = load(principal);
    reemplazar = ~isfield(previo, 'Jval') || ~isfield(previo, 'criterio') || Jval < previo.Jval || ...
        ~strcmp(char(previo.pnom.fuente), fuente) || ~strcmp(char(previo.criterio), criterio);
end
if reemplazar
    copyfile(fullfile(r.resultados, ['agente_' etiqueta '.mat']), principal);
end
end
