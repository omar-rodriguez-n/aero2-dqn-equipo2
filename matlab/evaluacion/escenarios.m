function E = escenarios(Ts)
E = [crear('seguimiento', 'Escalones de referencia entre -30 y 30 grados', Ts, 40, [1 10; 9 25; 17 -15; 25 -30; 33 0], zeros(0, 3), zeros(0, 3))
    crear('perturbacion_par', 'Par externo: escalon de 4 mN m y pulso de 30 mN m por 0.2 s', Ts, 30, [1 15], [8 16 0.004; 20 20.2 0.03], zeros(0, 3))
    crear('perturbacion_voltaje', 'Voltaje sumado a la entrada: +4 V por 8 s y -12 V por 0.5 s', Ts, 30, [1 15], zeros(0, 3), [8 16 4; 20 20.5 -12])
    crear('validacion', 'Escenario de seleccion de puntos de control', Ts, 36, [1 -30; 8 20; 15 30; 22 -10; 29 5], zeros(0, 3), zeros(0, 3))
    crear('seguimiento_suave', 'Escalones de hasta 15 grados para las primeras pruebas con 15 V', Ts, 30, [1 8; 8 15; 15 -10; 22 0], zeros(0, 3), zeros(0, 3))];
end

function e = crear(nombre, descripcion, Ts, T, refs, pares, voltajes)
N = round(T/Ts);
t = (0:N)'*Ts;
e.nombre = nombre;
e.descripcion = descripcion;
e.t = t;
e.ref = zeros(N + 1, 1);
for i = 1:size(refs, 1)
    e.ref(t >= refs(i, 1)) = refs(i, 2)*pi/180;
end
e.td = zeros(N + 1, 1);
for i = 1:size(pares, 1)
    e.td(t >= pares(i, 1) & t < pares(i, 2)) = pares(i, 3);
end
e.dv = zeros(N + 1, 1);
for i = 1:size(voltajes, 1)
    e.dv(t >= voltajes(i, 1) & t < voltajes(i, 2)) = voltajes(i, 3);
end
e.x0 = 0;
e.u0 = 0;
end
