---
title: Bitácora
nav_order: 10
---

# Bitácora
{: .no_toc }

Qué se hizo, quién y dónde está la evidencia en el repositorio.

| Fecha | Quién | Actividad | Evidencia |
| --- | --- | --- | --- |
| 5 al 12 nov | Omar | Repositorio, sitio, plan de trabajo, primer gemelo del Aero y primeras redes | commits del 5 al 12 nov |
| 13 nov | Omar | Gemelo de helicóptero de 2 GDL, DQN de dos ejes, LQR+I y bloques de Simulink | commit `f7e7f0b` |
| 13 nov | Equipo | Corrida de identificación en 2 GDL (254 s) | `datos/laboratorio/lab_13nov_ident2dof.mat` |
| 17 nov | Equipo | Primeras corridas del DQN en 2 GDL y escalones manuales de voltaje | `datos/laboratorio/lab_17nov_*.mat` |
| 17 nov | Omar | Rondas 8 a 17: manos en el entrenamiento, rearme automático, referencias en rampa, guiñada identificada, topes del cabeceo y red r17 | commits `00178cb` a `779d0c8` |
| 24 nov | Equipo | Se encuentran los motores volteados; con el Aero bien armado la r17 mantiene [0 0] y aguanta un empujón | `datos/laboratorio/lab_24nov_*.mat`, `simulink/laboratorio/q_aero2_2dofVORPrueba2.slx` |
| 24 nov | Omar | LQR+I resintonizado, resultados finales en simulación y manual de usuario | `python/evaluar_final_2gdl.py` |
| 27 nov | Omar | Repositorio en GitHub y sitio publicado | GitHub Pages |
| 2 dic | Regina | Revisión del sitio: menos negritas y texto, roles y nombres completos | commits del 2 dic en GitHub |
| 2 dic | Omar | Sitio más corto y directo, con los comentarios del equipo | commit del 2 dic |
| 2 dic | Equipo | Video de la prueba de paro y rearme en el laboratorio | `assets/video/aero2_lab.mp4` |

## Notas de laboratorio

| Sesión | Notas |
| --- | --- |
| 13 nov | Aero armado como helicóptero. 3 V en cada rotor y oscilaciones libres: periodo libre del cabeceo de unos 11 s; la guiñada no se movió con 3 V. |
| 17 nov | Primeras pruebas del DQN en 2 GDL. El cabeceo se quedó en ±1.5°, pero la guiñada se atoró después de sostenerla. Los motores estaban volteados (se supo el 24 nov). |
| 24 nov | Con los motores volteados el cabeceo oscilaba de −13° a +5°. Con los motores bien armados: [0 0] dentro de ±1°, sin paros; tras un empujón de −11° / −10°, el cabeceo regresa en unos 4 s y la guiñada queda a 3°–4°. |
