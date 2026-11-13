function p = gemelo2_config(archivo)
if nargin < 1 || isempty(archivo)
    archivo = fullfile(fileparts(fileparts(fileparts(mfilename('fullpath')))), 'config', 'gemelo2_aero2.json');
    if exist(archivo, 'file') ~= 2
        archivo = fullfile(fileparts(mfilename('fullpath')), 'gemelo2_aero2.json');
    end
end
c = jsondecode(fileread(archivo));
p = c.nominal;
end
