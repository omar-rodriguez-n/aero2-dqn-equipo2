function ok = verificar_gemelo2()
carpeta = fileparts(mfilename('fullpath'));
addpath(carpeta);
addpath(fullfile(fileparts(carpeta), 'bloque_2gdl'));
d = load(fullfile(carpeta, 'verificacion_2gdl.mat'));
p = gemelo2_config();
casos = {'red_dqn_2gdl', 'seguimiento'; 'red_dqn_2gdl', 'perturbacion'; 'lqr_2gdl', 'seguimiento'; 'lqr_2gdl', 'perturbacion'};
ok = true;
fprintf('\nVerificacion cruzada del gemelo de 2 GDL: MATLAB con el codigo de los bloques contra Python\n');
for i = 1:size(casos, 1)
    r = d.([casos{i, 1} '_' casos{i, 2}]);
    S = simular_2gdl(casos{i, 1}, casos{i, 2}, p, false);
    n = min(size(S.X, 1), size(r.X, 1));
    dth = max(abs(S.X(1:n, 1) - r.X(1:n, 1)))*180/pi;
    dps = max(abs(S.X(1:n, 3) - r.X(1:n, 3)))*180/pi;
    du = max(max(abs(S.u(1:n - 1, :) - r.U(1:n - 1, :))));
    bien = dth < 1e-6 && dps < 1e-6 && du < 1e-6;
    ok = ok && bien;
    estado = {'FALLA', 'PASA'};
    fprintf('  %-14s %-13s theta %.1e deg, psi %.1e deg, voltaje %.1e V -> %s\n', casos{i, 1}, casos{i, 2}, dth, dps, du, estado{bien + 1});
end
end
