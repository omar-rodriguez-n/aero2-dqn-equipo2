---
title: Plan de trabajo
nav_order: 3
---

# Plan de trabajo, roles y cronograma
{: .no_toc }

1. TOC
{:toc}

## Roles

Cada parte tiene una persona responsable y otra que la revisa, para que al menos dos la conozcan y en la defensa cualquiera pueda responder.

| Rol | Responsable | Revisa |
| --- | --- | --- |
| Diseño y entrenamiento del agente | Omar | Valerie |
| Modelado e identificación del Aero | Valerie | Regina |
| Implementación en el Aero (QUARC, seguridad) y controlador clásico | Regina | Omar |
| Análisis de robustez ±2 % | Valerie | Omar |
| Repositorio y sitio | Omar | Regina |
| Documentación | Todos | Quien revisa cada parte |

## Cronograma

| Fecha | Qué se hizo |
| --- | --- |
| 5 al 12 nov | Repositorio, primer gemelo del Aero y primeras redes; prueba de una red en el Aero real (12 nov) |
| 13 nov | Aero armado como helicóptero de 2 GDL; corrida de identificación |
| 17 nov | Primeras corridas del DQN en 2 GDL; rondas de entrenamiento 8 a 17 y red final r17 |
| 24 nov | Encontramos los motores volteados; con el Aero bien armado, la r17 mantuvo [0 0] dentro de ±1° |
| 24 al 27 nov | Resultados finales en simulación, LQR+I resintonizado, manual de usuario y sitio publicado |
| Antes de la presentación | Ensayo de defensa con preguntas cruzadas |

## Sesiones de laboratorio

| Fecha | Objetivo | Resultado |
| --- | --- | --- |
| 13 nov | Identificar el Aero como helicóptero | Cabeceo calibrado; la guiñada no se movió con 3 V |
| 17 nov | Primeras pruebas del DQN en 2 GDL | Cabeceo quieto en ±1.5°, guiñada atorada tras sostenerla (motores volteados, sin saberlo) |
| 24 nov | Prueba de la red final | Con los motores bien armados: [0 0] dentro de ±1° y aguanta empujones |

## Reglas del repositorio

- Cada integrante hace commits desde su propia cuenta; el historial es evidencia del trabajo en equipo.
- Mensajes de commit en español: `Agrega corrida del 24 nov`.
- Los datos del laboratorio se suben el mismo día de la sesión.
- Las tablas y figuras del sitio las generan los scripts; no se editan a mano.

## Riesgos

| Riesgo | Cómo lo cubrimos |
| --- | --- |
| El gemelo no se parece al Aero real | Identificación con corridas del Aero y aleatorización de dominio |
| Poco tiempo de laboratorio | Un solo bloque de Simulink para todo y pruebas en simulación antes de cada sesión |
| La red no transfiere | Se prueba en el gemelo con el código exacto del bloque; el LQR+I queda de respaldo |
| Daño al equipo | ±12 V, paro automático y Stop siempre a la mano |
