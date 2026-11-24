---
title: Bitácora
nav_order: 11
---

# Bitácora de actividades

Registro de lo que se hizo, quién lo hizo y dónde está la evidencia. Cada renglón debe apuntar a un commit, un *pull request* o un archivo de datos del repositorio; así el historial de Git y esta bitácora se respaldan mutuamente.

| Fecha | Responsable | Actividad | Evidencia |
| --- | --- | --- | --- |
| 2026-11-05 | Omar | Estructura del repositorio, código base de MATLAB, prototipo del MDP, sitio y plan de trabajo | commit inicial |
| 2026-11-05 | Omar | Entrenamiento en Python de los agentes principales (3 semillas, nominal y con aleatorización), estudio comparativo (7 variantes × 2 semillas), simulación y robustez sobre el Cuadro 3 | `resultados/agente_*.mat`, `resultados/bitacora_2026-11-05_2325.txt`, `resultados/bitacora_estudio.txt` |
| 2026-11-06 | Omar | Revisión de la documentación oficial del Aero 2 y rediseño de las señales de identificación con calibración previa (P2) | `matlab/identificacion/`, `docs/identificacion.md` |
| 2026-11-12 | Omar | Gemelo digital propio en Python y MATLAB con un solo archivo de parámetros; verificación cruzada con diferencia de 1e-14 grados, también contra el bloque de QUARC | `config/gemelo_aero2.json`, `python/aero2_gemelo.py`, `matlab/modelo/gemelo_*.m`, `matlab/modelo/verificar_gemelo.m` |
| 2026-11-12 | Omar | Ajuste del gemelo a mediciones reales de un Aero 2 (datos públicos del Politecnico di Milano): rotor FIT 98.8 %, cabeceo en equilibrio dentro de 0.3°, validación 84 % | `python/calibrar_con_datos_publicos.py`, `assets/img/gemelo_datos_reales.png` |
| 2026-11-12 | Omar | Observación con integral del error (red 5-64-64-9) y bloque de despliegue de cinco entradas compatible con los agentes anteriores | `python/aero2_dqn.py`, `matlab/despliegue/ctrl_dqn_bloque.m`, `matlab/despliegue/bloque_dqn.m` |
| 2026-11-12 | Omar | Agentes entrenados con el gemelo para 15 V y 24 V (3 semillas cada uno), comparación con el RE+I y robustez | `resultados/agente_gemelo_*.mat`, `docs/gemelo.md` |
| 2026-11-12 | Omar | Recalibración automática con los datos del laboratorio, probada con datos sintéticos; nueva regla de escala para E1 a E4 | `python/recalibrar_gemelo.py`, `matlab/identificacion/calibrar_senales.m` |
| 2026-11-13 | Omar | Proyecto en 2 GDL: gemelo de helicóptero, DQN de dos ejes, LQR+I, bloques de Simulink y documentación | commit `f7e7f0b` |
| 2026-11-13 | Equipo | Corrida de identificación en 2 GDL (254 s): cabeceo calibrado; la guiñada no se movió con 3 V | `datos/laboratorio/lab_13nov_ident2dof.mat` |
| 2026-11-17 | Equipo | Primeras corridas en 2 GDL: red de la mañana, escalones manuales de voltaje y red r8 s5 (con los motores volteados, sin saberlo) | `datos/laboratorio/lab_17nov_*.mat` |
| 2026-11-17 | Omar | Rondas 8 a 17: perturbaciones con la mano, rearme automático, referencias en rampa, plantas válidas, guiñada identificada, topes del cabeceo, red r17 y vista 3D en vivo | commits `00178cb` a `779d0c8` |
| 2026-11-24 | Equipo | r17 en el Aero: el cabeceo oscila; se encuentra que los motores estaban volteados desde el 17 nov | `datos/laboratorio/lab_24nov_EXP2_dqn_final_r17_motores_volteados.mat` |
| 2026-11-24 | Equipo | r17 con los motores bien armados: sostiene [0 0] en ±1° y aguanta un empujón; modelo final de Simulink | `datos/laboratorio/lab_24nov_EXP2_r17_motoresbien_*.mat`, `simulink/laboratorio/q_aero2_2dofVORPrueba2.slx` |
| 2026-11-24 | Omar | LQR+I resintonizado, resultados finales en el gemelo, manual de usuario y sitio al día | `python/evaluar_final_2gdl.py`, `docs/manual.md`, `docs/experimentos2.md` |
| | Valerie | Lab 1: E0, E1 y E2 | `datos/E1_01.mat`, `datos/E2_01.mat` |
| | Regina | Modelos de QUARC generados y probados en SIL | `simulink/`, PR #… |
| | | | |

## Notas de laboratorio

Anotar en cada sesión: fecha y hora, número de serie del Aero, saturación usada, temperatura aproximada de los motores (al inicio y al final), incidentes (paros, fallas de amplificador) y cualquier cambio en `hw`.

| Sesión | Notas |
| --- | --- |
| Lab 1 (12 nov 2026) | Prueba manual de signos y primera prueba de la red en el Aero real con el bloque suelto; todo pasó sin paros. Mediciones: 4.8° con 3 V, 13.1° con 5 V, periodo libre 6.15 s, decaimiento 0.65 por ciclo. Modelo: `q_aero2_2dofVOR.slx`. Pendiente: registrar θ, u y referencia. |
| Lab 2 (13 nov 2026) | Aero armado como helicóptero de 2 GDL. Corrida de identificación con 3 V en cada rotor y oscilaciones libres: periodo libre del cabeceo de unos 11 s; la guiñada no se movió con 3 V. |
| Lab 3 (17 nov 2026) | Primeras pruebas del DQN en 2 GDL. r8 s5 sostuvo el cabeceo en ±1.5°, pero la guiñada se atoró después de sostenerla con la mano. **Los motores estaban volteados** (se supo el 24 nov). |
| Lab 4 (24 nov 2026) | r17 con los motores volteados: cabeceo oscilando de −13° a +5°. Con los motores bien armados: [0 0] dentro de ±1° sin paros; empujón de −11° / −10°: el cabeceo regresa en ~2 s, la guiñada queda a 3°–4°. Modelo final `q_aero2_2dofVORPrueba2.slx`. |
