function p = gemelo2_config(archivo)
if nargin < 1 || isempty(archivo)
    archivo = fullfile(fileparts(fileparts(fileparts(mfilename('fullpath')))), 'config', 'gemelo2_aero2.json');
end
c = jsondecode(fileread(archivo));
p = c.nominal;
end
