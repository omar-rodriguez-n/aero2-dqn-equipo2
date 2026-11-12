function preparar_experimento(nombre)
r = configurar();
k = 1;
if any(strcmp(nombre, {'E1', 'E2', 'E3', 'E4'}))
    archivo = fullfile(r.datos, 'escala_senales.mat');
    if exist(archivo, 'file') == 2
        e = load(archivo, 'k');
        k = e.k;
    else
        k = 0.5;
        warning('No hay calibracion: se usa k = 0.5. Corre P2 y calibrar_senales(''P2_01'') antes de E1.');
    end
end
S = senales_identificacion(k);
E = S.(nombre);
assignin('base', 'senal_ident', E.cambios);
assignin('base', 'T_exp', E.T);
umax = max(abs(E.cambios(:, 2)));
if evalin('base', 'exist(''hw'', ''var'')')
    hw = evalin('base', 'hw');
    if umax > hw.Vsat
        warning('%s llega a %.1f V pero hw.Vsat = %.0f V: los niveles mayores se recortan.', nombre, umax, hw.Vsat);
    end
else
    warning('No existe hw en el workspace: corre preparar_despliegue antes.');
end
fprintf('%s listo (escala k = %.2f): %s.\nDuracion %.0f s, voltaje maximo %.1f V. En modo externo el registro necesita al menos %.0f muestras de 2 ms.\n', nombre, k, E.descripcion, E.T, umax, ceil(E.T/0.002));
fprintf('Compila y corre aero2_identificacion_quarc; al terminar: guardar_corrida(''%s_01'', ''log_ident''), luego revisar_corrida(''%s_01'').\n', nombre, nombre);
end
