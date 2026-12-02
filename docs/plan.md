---
title: Plan de trabajo
nav_order: 2
---

# Plan de trabajo, roles y cronograma
{: .no_toc }

1. TOC
{:toc}

## Roles

| Rol | Responsable | Revisa | Entregables principales |
| --- | --- | --- | --- |
| Diseño y entrenamiento del agente (MDP, recompensa, hiperparámetros, aleatorización de dominio) | Omar| Valerie | `matlab/entorno`, `matlab/agente`, estudio comparativo, pesos entrenados |
| Modelado e identificación del Aero 2 (protocolo E0–E4, ajuste, validación) | Regina | Valerie | `datos/E*.mat`, `modelo_identificado.mat`, página de identificación |
| Implementación en hardware y controlador de referencia (QUARC, seguridad, RE+I, corridas) | valerie | Omar | modelos `simulink/`, corridas `datos/EXP_*.mat`, análisis sim-real |
| Análisis de robustez ±2 % | Valerie | Omar | `analisis_robustez.m` corrido sobre el modelo final |
| Integración del repositorio y del sitio | Omar | Regina | `main` siempre compilando, GitHub Pages publicado |
| Documentación |Todos | Todos | páginas en `docs/` |


## Cómo resultó

| Fecha | Qué se hizo |
| --- | --- |
| 5 al 12 nov | Etapa 1: gemelo de 1 GDL, agentes, RE+I y primera prueba de la red en el Aero real (12 nov) |
| 13 nov | Se decidió pasar a 2 GDL (cabeceo y guiñada); corrida de identificación como helicóptero |
| 17 nov | Primeras corridas del DQN en 2 GDL; rondas de entrenamiento 8 a 17 y red final r17 |
| 24 nov | Se encontraron los motores volteados; con el Aero bien armado, r17 sostuvo [0 0] en ±1° (modelo final `q_aero2_2dofVORPrueba2.slx`) |
| 24 nov | Resultados finales en el gemelo, LQR+I resintonizado, manual de usuario y sitio al día |


## Sesiones de laboratorio

| Sesión | Objetivo | Scripts y modelos | Personas |
| --- | --- | --- | --- |
| Lab 1 | E0 verificación de canales, signos y paro; E1 oscilación libre; E2 mapa estático (≈ 15 min de corrida) | `E0_generar_senales.m`, `preparar_experimento`, `aero2_identificacion_quarc.slx` | Omar, Valerie |
| Lab 2 | E3 dinámica del rotor y E4 validación cruzada; primera prueba del RE+I con ±15 V | `identificar_modelo.m`, `aero2_control_quarc.slx` | Valerie, Regina |
| Lab 3 | Transferencia del DQN nominal; seguimiento con DQN y RE+I, 3 repeticiones cada uno | `preparar_despliegue.m`, `preparar_corrida` | Regina, Omar |
| Lab 4 | Perturbaciones (voltaje sumado y par físico), agente con aleatorización de dominio, video | `analizar_experimento.m` | Todos |


## Riesgos y mitigación

| Riesgo | Mitigación |
| --- | --- |
| Gemelo digital inservible | Modelo propio identificado en el Aero real (ya decidido) |
| Poco tiempo de laboratorio | Señales de identificación fijas (≈ 25 min en total), modelos QUARC generados por script y ensayo previo con datos sintéticos |
| El DQN entrenado no transfiere | Reentrenar sobre el modelo identificado, aleatorización de dominio y selección por validación; el RE+I sirve de respaldo para validar el montaje |
| Variación entre semillas del DQN | Dos semillas por configuración y selección del mejor punto de control por validación |
| Daño al equipo | Saturación inicial de 15 V, paro enclavado a 50°, habilitación de motores ligada al paro y paro de emergencia a la mano |
