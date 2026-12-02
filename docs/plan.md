---
title: Plan de trabajo
nav_order: 3
---

# Plan de trabajo, roles y cronograma
{: .no_toc }

1. TOC
{:toc}

## Roles

| Rol | Responsable | Revisa |
| --- | --- | --- |
| Diseño y entrenamiento del agente | Omar | Valerie |
| Modelado e identificación del Aero | Regina | Valerie |
| Implementación en el Aero (QUARC, seguridad) y controlador clásico | Valerie | Omar |
| Análisis de robustez ±2 % | Valerie | Omar |
| Repositorio y sitio | Omar | Regina |
| Documentación | Todos | Todos |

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

