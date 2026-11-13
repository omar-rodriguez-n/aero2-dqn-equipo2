---
title: Implementación en el Aero (2 GDL)
nav_order: 6
---

# Bloques de Simulink de 2 GDL y prueba en el Aero
{: .no_toc }

1. TOC
{:toc}

## Los tres bloques

`matlab/bloque_2gdl/crear_bloque_2gdl.m` arma `bloque_2gdl.slx` con tres subsistemas que tienen las mismas entradas y salidas. En el modelo de Quanser se conecta **uno a la vez**.

| Bloque | Qué hace | Cuándo se usa |
| --- | --- | --- |
| **Prueba manual 2 GDL** | Manda a cada rotor el voltaje que escribes (límite 10 V). No tiene control | Al inicio de cada sesión, para revisar signos y paro, y para la corrida de identificación |
| **DQN 2 GDL** | La red entrenada en el gemelo. Decide los dos voltajes cada 50 ms | El resultado principal |
| **LQR+I 2 GDL** | Controlador clásico de comparación: LQR con integrador sobre un modelo lineal en pares, compensación de gravedad, inversión del empuje cuadrático y compensación del par de reacción | La comparación que pide el enunciado |

Adentro de cada bloque hay un *MATLAB Function* con los números escritos (pesos de la red o ganancias del LQR) y un reloj. El modelo de Quanser corre a 2 ms y el bloque decide cada 50 ms.

| Puerto | Qué es | Conexión |
| --- | --- | --- |
| `cuentas_cab` (entrada) | Cuentas crudas del encoder de cabeceo | Salida 1 del *HIL Read Encoder Timebase*, **antes** de la ganancia a radianes |
| `cuentas_gui` (entrada) | Cuentas crudas del encoder de guiñada | Salida 2 del mismo bloque, antes de la ganancia |
| `ref_cab_grados`, `ref_gui_grados` (entradas) | Referencias en grados (en la prueba manual: `V0_manual`, `V1_manual` en volts) | Constantes o *Repeating Sequence Stair* |
| `habilitar` (entrada) | 1 enciende, 0 manda 0 V | Constante |
| `V0_V1` (salida) | Voltajes [V0; V1] | *Demux* → *HIL Write Analog* canales 0 y 1 |
| `u` (salida) | Los mismos voltajes, para registrar | *Mux* del registro |
| `paro` (salida) | 1 si el cabeceo pasó de 40° o la guiñada de 300°; queda enclavado | *Mux* del registro y un *Scope* |
| `angulos_grados` (salida) | [cabeceo; guiñada] en grados | *Mux* del registro y un *Scope* |

Al inicio de cada bloque hay cuatro signos: `signo_cabeceo`, `signo_guinada`, `signo_V0` y `signo_V1`. Si una prueba sale al revés se cambia ahí, nunca en el gemelo.

## Registro de datos

Un *Mux* de 7 entradas al *To Host File*, en este orden: `angulos_grados` (2), `u` (2), `ref_cab_grados`, `ref_gui_grados` y `paro`. El archivo se nombra por corrida: `EXP2_<escenario>_<controlador>_<nn>.mat` (por ejemplo `EXP2_seguimiento_dqn_01.mat`).

## Verificación

- `probar_bloque_2gdl` corre el código de los bloques fuera de Simulink contra el gemelo de Python: diferencia de 0 V con la red y de 10⁻¹⁴ V con el LQR+I, paro enclavado y apagado con `habilitar = 0`.
- `crear_bloque_2gdl` repite la prueba dentro de Simulink con paso de 2 ms.
- `verificar_gemelo2` cierra el lazo en MATLAB con el gemelo y el mismo código del bloque y lo compara con Python.

## En el laboratorio

1. Configuración helicóptero: rotor trasero vertical, guiñada y cabeceo libres, Aero balanceado. Nadie dentro del radio de giro.
2. **Prueba manual 2 GDL** con 3 V en cada rotor, uno a la vez: V0 > 0 debe subir la nariz y V1 > 0 debe aumentar la guiñada que marca `angulos_grados(2)`. Si no, cambiar el signo correspondiente en los tres bloques.
3. **DQN 2 GDL** con referencias en 0° durante 20 s. Si se queda quieto, escalones pequeños: cabeceo 8°, guiñada 20°.
4. Escenario completo: cabeceo `[0 10 -10 15 0]` cada 16 s y guiñada `[0 40 -40 0]` desfasada 8 s, 3 repeticiones.
5. Lo mismo con **LQR+I 2 GDL**.
6. Perturbación: referencias fijas (10°, 20°) y un toque suave en la nariz y otro en el brazo; anotar los segundos.

Si el cabeceo o la guiñada oscilan cada vez más, `habilitar = 0` y avisar con el archivo de la corrida.
