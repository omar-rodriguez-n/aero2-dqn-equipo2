function ok = verificar_gemelo2()
carpeta = fileparts(mfilename('fullpath'));
addpath(carpeta);
addpath(fullfile(fileparts(carpeta), 'bloque_2gdl'));
d = load(fullfile(carpeta, 'verificacion_2gdl.mat'));
p = gemelo2_config();
p.pruido = 0;
p.sigF = 0;
ok = true;
fprintf('\nVerificacion en lazo cerrado: gemelo de MATLAB con el codigo de los bloques contra Python\n');
nombres = fieldnames(d);
for i = 1:numel(nombres)
    r = d.(nombres{i});
    S = simular_2gdl(r.funcion, r.modo, r.ref_manual(:)', r.T, r.sy, p, false);
    dth = max(abs(S.X(:, 1) - r.X(:, 1)))*180/pi;
    dps = max(abs(S.X(:, 3) - r.X(:, 3)))*180/pi;
    du = max(max(abs(S.V - r.V)));
    dreg = max(max(abs(S.registro - r.registro)));
    bien = dth < 1e-6 && dps < 1e-6 && du < 1e-6 && dreg < 1e-6;
    ok = ok && bien;
    estado = {'FALLA', 'PASA'};
    fprintf('  %-15s modo %d, guinada del Aero %+d: theta %.1e deg, psi %.1e deg, voltaje %.1e V, registro %.1e -> %s\n', r.funcion, r.modo, r.sy, dth, dps, du, dreg, estado{bien + 1});
end
end
