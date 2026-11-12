function v = agente_desactualizado(archivo, pnom)
v = exist(archivo, 'file') ~= 2;
if ~v
    e = load(archivo, 'pnom');
    v = ~isfield(e, 'pnom') || ~strcmp(char(e.pnom.fuente), char(pnom.fuente));
end
end
