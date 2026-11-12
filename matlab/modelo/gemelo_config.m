function [p, c] = gemelo_config(archivo)
if nargin < 1 || isempty(archivo)
    archivo = fullfile(fileparts(fileparts(fileparts(mfilename('fullpath')))), 'config', 'gemelo_aero2.json');
end
c = jsondecode(fileread(archivo));
p = c.nominal;
p.tipo = 'gemelo';
p.fuente = 'gemelo';
p.dr = c.dr;
pl = gemelo_modelo_lineal(p);
p.Kp = pl.Kp;
p.Kn = pl.Kn;
end
