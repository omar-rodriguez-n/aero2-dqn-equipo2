---
title: Evidencias
nav_order: 8
---

# Evidencias
{: .no_toc }

Todo lo que respalda los resultados está en el repositorio. Esta página lo junta en un solo lugar.

1. TOC
{:toc}

## Video en el laboratorio

Empujamos el Aero hasta pasar el límite de seguridad: el control se apaga y, cuando el Aero vuelve a quedar cerca de 0, el control entra de nuevo.

<video controls playsinline preload="metadata" poster="{{ '/assets/video/aero2_lab_poster.jpg' | relative_url }}" style="display:block; max-width:100%; max-height:75vh; margin:0 auto;">
  <source src="{{ '/assets/video/aero2_lab.mp4' | relative_url }}" type="video/mp4">
</video>

Si no se reproduce, [descárgalo aquí]({{ '/assets/video/aero2_lab.mp4' | relative_url }}).

## Pruebas en el Aero real

Las dos corridas del 24 de noviembre con los motores bien armados. A la izquierda, la red sostiene [0 0] y aguanta un empujón a los 36 s; a la derecha, solo sostiene [0 0] durante 36 s.

![Corridas del 24 de noviembre con los motores bien armados](../assets/img/evidencia_lab_24nov.png)

Los datos crudos de todas las sesiones, grabados por QUARC a 2 ms:

| Archivo | Fecha | Qué contiene |
| --- | --- | --- |
| [lab_13nov_ident2dof.mat](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/datos/laboratorio/lab_13nov_ident2dof.mat) | 13 nov | Identificación como helicóptero (254 s) |
| [lab_13nov_guinada.mat](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/datos/laboratorio/lab_13nov_guinada.mat) | 13 nov | Prueba de la guiñada |
| [lab_17nov_EXP2_ident_guinada_01.mat](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/datos/laboratorio/lab_17nov_EXP2_ident_guinada_01.mat) | 17 nov | Escalones manuales de voltaje para identificar la guiñada |
| [lab_17nov_EXP2_manual_dqn_01.mat](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/datos/laboratorio/lab_17nov_EXP2_manual_dqn_01.mat) | 17 nov | Primera red en 2 GDL |
| [lab_17nov_EXP2_dqn_final_01.mat](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/datos/laboratorio/lab_17nov_EXP2_dqn_final_01.mat) | 17 nov | Red r8 con empujones y la guiñada sostenida |
| [lab_24nov_EXP2_dqn_final_r17_motores_volteados.mat](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/datos/laboratorio/lab_24nov_EXP2_dqn_final_r17_motores_volteados.mat) | 24 nov | Red r17 con los motores volteados |
| [lab_24nov_EXP2_r17_motoresbien_sostener.mat](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/datos/laboratorio/lab_24nov_EXP2_r17_motoresbien_sostener.mat) | 24 nov | Red r17, motores bien: sostener [0 0] |
| [lab_24nov_EXP2_r17_motoresbien_empujon.mat](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/datos/laboratorio/lab_24nov_EXP2_r17_motoresbien_empujon.mat) | 24 nov | Red r17, motores bien: sostener [0 0] y empujón |

Cada archivo trae la variable `data`; en el [manual](manual#qué-trae-el-archivo-que-se-guarda) dice qué es cada fila.

## Modelo de Simulink del laboratorio

![Modelo de Simulink con el bloque de la red](../assets/img/evidencia_simulink_lab.png)

El modelo final es [`q_aero2_2dofVORPrueba2.slx`](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/simulink/laboratorio/q_aero2_2dofVORPrueba2.slx): los encoders entran al bloque Aero2 DQN 2GDL, que manda V0 y V1 a los motores y guarda el registro de la corrida.

## La red que corrió es la que entrenamos

- El código dentro del bloque del `.slx` es idéntico, carácter por carácter, a [`aero2_dqn_2gdl.m`](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/matlab/bloque_2gdl/aero2_dqn_2gdl.m).
- Al pasar las cuentas de encoder grabadas en el Aero por la versión de Python del bloque, los voltajes calculados coinciden con los que se mandaron a los motores, con diferencia de 0 V ([`reproducir_corrida_lab.py`](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/python/analisis/reproducir_corrida_lab.py)).
- Las pruebas de MATLAB contra Python pasan todas, incluidos el paro, el rearme y el interruptor ([validación del código](gemelo2#validación-del-código)).

## Pesos y código

| Qué | Archivo |
| --- | --- |
| Pesos de la red final (r17) | [`resultados/2gdl/agente_gemelo2.mat`](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/blob/main/resultados/2gdl/agente_gemelo2.mat) |
| Código del bloque de la red y del LQR+I | [`matlab/bloque_2gdl/`](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/tree/main/matlab/bloque_2gdl) |
| Gemelo, entrenamiento y evaluación | [`python/`](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/tree/main/python) |
| Parámetros del gemelo y del entrenamiento | [`config/`](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/tree/main/config) |

## Historial del trabajo

- Todos los cambios, con fecha y autor: [commits del repositorio](https://github.com/omar-rodriguez-n/aero2-dqn-equipo2/commits/main).
- Qué hizo cada quien y cuándo: [bitácora](bitacora).
- El Aero simulado con la red, en el navegador: [vista 3D en vivo]({{ '/web/aero2_3d/' | relative_url }}).
