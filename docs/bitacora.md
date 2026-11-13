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
| | Valerie | Lab 1: E0, E1 y E2 | `datos/E1_01.mat`, `datos/E2_01.mat` |
| | Regina | Modelos de QUARC generados y probados en SIL | `simulink/`, PR #… |
| | | | |

## Notas de laboratorio

Anotar en cada sesión: fecha y hora, número de serie del Aero, saturación usada, temperatura aproximada de los motores (al inicio y al final), incidentes (paros, fallas de amplificador) y cualquier cambio en `hw`.

| Sesión | Notas |
| --- | --- |
| Lab 1 (12 nov 2026) | Prueba manual de signos y primera prueba de la red en el Aero real con el bloque suelto; todo pasó sin paros. Mediciones: 4.8° con 3 V, 13.1° con 5 V, periodo libre 6.15 s, decaimiento 0.65 por ciclo. Modelo: `q_aero2_2dofVOR.slx`. Pendiente: registrar θ, u y referencia. |
| Lab 2 | |
| Lab 3 | |
| Lab 4 | |
