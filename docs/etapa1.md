---
title: "Etapa 1: cabeceo (1 GDL)"
nav_order: 9
has_children: true
---

# Etapa 1: control de cabeceo con la guiñada bloqueada

Antes de pasar a 2 GDL, el proyecto resolvió el problema de 1 GDL que plantea el enunciado: los dos rotores horizontales en modo diferencial ($$V_0 = u$$, $$V_1 = -u$$), guiñada bloqueada y un agente DQN que sigue referencias de cabeceo. Todo lo de esta etapa sigue en el repositorio y es la base de la etapa 2.

| Resultado | Valor |
| --- | --- |
| Modelo del Cuadro 3 | Supone par proporcional al voltaje. Las redes entrenadas con él fallan en el gemelo (IAE 477 con 24 V) porque el empuje real es cuadrático |
| Gemelo de 1 GDL | Rotores ajustados con mediciones de otro Aero 2 real (ajuste de 98.8 % en la velocidad del rotor, 84 % en la validación) |
| MDP | 5 entradas con la integral del error; 9 incrementos de voltaje. Pasar de 4 a 5 entradas bajó el costo de validación de 257 a 204 |
| DQN 24 V contra RE+I (gemelo) | IAE 123.0 contra 101.6; error final 0.49° contra 0.38°; corriente RMS 0.37 A contra 1.07 A |
| Robustez ±2 % | El IAE cambia entre −5.9 % y +2.2 %, sin paros |
| Aero real (12 nov) | La red de 24 V controló el cabeceo sin reentrenar y sin paros. El Aero empuja 21 % más que el gemelo y amortigua unas 7 veces más; el periodo libre coincidió (6.15 s) |

Lo que se aprendió aquí y se lleva a 2 GDL: acciones incrementales con integral del error en el estado, recompensa gaussiana con penalización de cambios de voltaje, aleatorización de dominio, selección por examen en varias plantas, bloque de Simulink con los pesos escritos y verificación del código del bloque contra el gemelo.
