function p = parametros_aero2(fuente)
if nargin < 1
    fuente = 'auto';
end
if strcmp(fuente, 'gemelo')
    p = gemelo_config();
    return
end
p.Jp = 0.0219;
p.Dp = 0.0071;
p.Ksp = 0.0375;
p.Kp = 0.0011;
p.Kn = 0.0011;
p.Vmax = 24;
p.dzp = 0;
p.dzn = 0;
p.cp = 0;
p.cn = 0;
p.tm = 0;
p.tc = 0;
p.q = 2*pi/2880;
p.retardo = 0;
p.fuente = 'nominal';
archivo = fullfile(fileparts(fileparts(fileparts(mfilename('fullpath')))), 'resultados', 'modelo_identificado.mat');
usar = strcmp(fuente, 'identificado') || (strcmp(fuente, 'auto') && exist(archivo, 'file') == 2);
if usar
    if exist(archivo, 'file') ~= 2
        error('No existe %s. Corre primero identificar_modelo.m', archivo);
    end
    s = load(archivo, 'pid');
    campos = fieldnames(s.pid);
    for i = 1:numel(campos)
        p.(campos{i}) = s.pid.(campos{i});
    end
    p.fuente = 'identificado';
end
end
