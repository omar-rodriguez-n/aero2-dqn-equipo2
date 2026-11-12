# Bloque de la red DQN para el Aero 2

Carpeta independiente: no necesita el resto del repositorio. Contiene las dos redes entrenadas con el gemelo, con los pesos escritos dentro de la función.

| Archivo | Qué es |
| --- | --- |
| `crear_bloque_red.m` | Prueba las redes y crea `bloque_red_dqn.slx` con los tres bloques listos para copiar |
| `red_dqn_15V.m` | Red 5-64-64-9 entrenada con saturación de 15 V (primeras pruebas) |
| `red_dqn_24V.m` | Red entrenada con saturación de 24 V (después de validar la de 15 V) |
| `prueba_manual.m` | Bloque sin red para revisar signos: manda el voltaje que tú pongas, limitado a 6 V |
| `probar_red.m`, `prueba_bloque_red.mat` | Comparan la salida de cada red con la del gemelo, paso por paso |

## Entradas y salidas de cada bloque

| Puerto | Señal |
| --- | --- |
| Entrada `cuentas` | Cuentas del encoder de cabeceo (canal 2, 2880 por vuelta) |
| Entrada `ref_grados` | Ángulo deseado en grados (en la prueba manual: `u_manual` en volts) |
| Entrada `habilitar` | 1 controla, 0 manda 0 V |
| Salida `V0_V1` | Vector de dos voltajes para los motores 0 y 1 (`V0 = u`, `V1 = -u`) |
| Salida `u` | Voltaje diferencial que decide la red |
| Salida `paro` | 1 si el ángulo pasó de 50°; queda en 1 y manda 0 V hasta reiniciar el modelo |
| Salida `theta_grados` | Ángulo medido en grados |

El bloque decide cada 50 ms con un reloj interno, sin importar el paso del modelo (probado con 2 ms). No lleva Rate Transition.

Los cuatro ajustes están en las primeras líneas del código de cada bloque (doble clic en el bloque `Red`): `signo_encoder`, `mezcla`, `Vsat` y `paro_grados`.

## Pasos

1. En MATLAB, dentro de esta carpeta: `crear_bloque_red`. Debe imprimir cuatro veces `PASA` y abrir `bloque_red_dqn.slx`.
2. Abre tu modelo que ya corre en el Aero y guárdalo con otro nombre.
3. Copia el bloque **Prueba manual de signos**. Conecta `cuentas` al encoder de cabeceo, `u_manual` a una constante en 0, `habilitar` a una constante en 1 y `V0_V1` a la escritura analógica de los canales 0 y 1. Manda `theta_grados` a un Scope.
4. Arranca con el Aero quieto y nivelado (el encoder toma esa pose como cero) y revisa:
   - Con `u_manual = 0`, sube con la mano el lado del rotor 0: `theta_grados` debe ser positivo. Si sale negativo, pon `signo_encoder = -1` en los tres bloques.
   - Con `u_manual = 3`: el ángulo debe subir unos 3°. Si baja, pon `mezcla = [-1; 1]` en los tres bloques. Si no se mueve, los amplificadores no están habilitados.
   - Pasa de 50° con la mano: `paro` cambia a 1 y los motores se apagan.
   - Anota el ángulo con 3 V, 5 V, −3 V y −5 V: con eso se recalibra el gemelo.
5. Sustituye el bloque por **Red DQN 15 V**. `ref_grados` a una constante en 0 y `habilitar` en 0.
6. Arranca con el Aero quieto, cambia `habilitar` a 1 y después mueve la referencia: 10, 20, −10.

## Cuándo apagar

Pon `habilitar` en 0 o detén el modelo si el ángulo se aleja de la referencia en los primeros dos segundos, si la oscilación crece durante más de tres ciclos, si el voltaje se queda pegado en ±15 V más de dos segundos o si los motores pasan de 50 °C.

## Si `crear_bloque_red` falla

Crea un bloque MATLAB Function, borra su contenido y pega todo `red_dqn_15V.m`. Conecta un bloque Clock a la entrada `t`.

## Regenerar

Después de reentrenar: `python python/exportar_bloque.py` vuelve a escribir las dos redes y la prueba.
