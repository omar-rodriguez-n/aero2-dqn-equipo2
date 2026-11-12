function cfg = config_entrenamiento(nombre)
if nargin < 1
    nombre = 'propuesto';
end
cfg.nombre = nombre;
cfg.modelo = 'auto';
cfg.Ts = 0.05;
cfg.T = 20;
cfg.refmax = 30*pi/180;
cfg.retencion = [4 8];
cfg.th0max = 30*pi/180;
cfg.u0frac = 0.6;
cfg.pdist = 0.5;
cfg.tdmax = 0.004;
cfg.thn = 30*pi/180;
cfg.wn = 1;
cfg.zn = 0.5;
cfg.thlim = 50*pi/180;
cfg.pterm = 200;
cfg.modo = 'incremental';
cfg.dU = [-4 -1.5 -0.5 -0.1 0 0.1 0.5 1.5 4];
cfg.niveles = 21;
cfg.rec = struct('tipo', 'gauss', 'sig', 3*pi/180, 'we', 0.5, 'wv', 0.05, 'wdu', 0.05, 'wu', 0);
cfg.dr = struct('activa', false, 'rel', 0.15, 'dz', 1.5, 'asim', 0.2, 'curv', 0.4, 'tm', 0.2, 'tc', 5e-4, 'pretardo', 0.3);
cfg.capas = [64 64];
cfg.gamma = 0.99;
cfg.lr = 1e-3;
cfg.gth = 1;
cfg.l2 = 1e-4;
cfg.buffer = 1e5;
cfg.B = 64;
cfg.tau = 1e-3;
cfg.warm = 1000;
cfg.eps0 = 1;
cfg.epsmin = 0.02;
cfg.epsdecay = 5e-5;
cfg.episodios = 600;
cfg.evalcada = 25;
cfg.semilla = 1;
switch nombre
    case 'propuesto'
    case 'propuesto_dr'
        cfg.dr.activa = true;
    case 'absoluto'
        cfg.modo = 'absoluto';
        cfg.rec = struct('tipo', 'absoluta', 'sig', 0, 'we', 1, 'wv', 0.05, 'wdu', 0.02, 'wu', 0);
    case 'absoluto_integral'
        cfg.modo = 'absoluto_integral';
        cfg.rec = struct('tipo', 'absoluta', 'sig', 0, 'we', 1, 'wv', 0.05, 'wdu', 0.02, 'wu', 0);
    case 'absoluto_gauss'
        cfg.modo = 'absoluto';
    case 'absoluto_integral_gauss'
        cfg.modo = 'absoluto_integral';
    case {'gemelo_15V', 'gemelo_24V'}
        cfg.modelo = 'gemelo';
        cfg.Vsat = sscanf(nombre, 'gemelo_%dV');
        cfg.dr.activa = true;
        cfg.dr.escala = 1;
        cfg.u0frac = 0.4;
        cfg.nval = 10;
        cfg.polyak = 2e-4;
        cfg.modo = 'incremental_integral';
        cfg.zn = 0.25;
        cfg.rec.wdu = 0.5;
        cfg.episodios = 1200;
        cfg.epsdecay = 3e-5;
        cfg.lrfin = 2e-4;
    case 'rec_cuadratica'
        cfg.rec = struct('tipo', 'cuadratica', 'sig', 0, 'we', 1, 'wv', 0.05, 'wdu', 0.1, 'wu', 0);
    case 'rec_absoluta'
        cfg.rec = struct('tipo', 'absoluta', 'sig', 0, 'we', 1, 'wv', 0.05, 'wdu', 0.05, 'wu', 0);
    otherwise
        error('Configuracion desconocida: %s', nombre);
end
end
