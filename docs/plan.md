---
title: Plan de trabajo
nav_order: 2
---

# Plan de trabajo, roles y cronograma
{: .no_toc }

1. TOC
{:toc}

## Roles

La asignación es una **propuesta** para ajustarse en la primera reunión. Cada rol tiene un responsable y un revisor, de modo que cada parte del proyecto la conocen al menos dos personas y en la defensa cualquiera puede responder sobre cualquier parte.

| Rol | Responsable | Revisa | Entregables principales |
| --- | --- | --- | --- |
| Diseño y entrenamiento del agente (MDP, recompensa, hiperparámetros, aleatorización de dominio) | **Omar** | Valerie | `matlab/entorno`, `matlab/agente`, estudio comparativo, pesos entrenados |
| Modelado e identificación del Aero 2 (protocolo E0–E4, ajuste, validación) | **Valerie** | Regina | `datos/E*.mat`, `modelo_identificado.mat`, página de identificación |
| Implementación en hardware y controlador de referencia (QUARC, seguridad, RE+I, corridas) | **Regina** | Omar | modelos `simulink/`, corridas `datos/EXP_*.mat`, análisis sim-real |
| Análisis de robustez ±2 % | Valerie | Omar | `analisis_robustez.m` corrido sobre el modelo final |
| Integración del repositorio y del sitio | Omar | Regina | `main` siempre compilando, GitHub Pages publicado |
| Documentación | **Todos**: cada quien escribe la página de su parte | el revisor de esa parte | páginas en `docs/` |

{: .importante }
La rúbrica pide que **todos dominen el proyecto completo**. Por eso hay dos sesiones de transferencia (cada quien explica su parte a las otras dos personas) y un ensayo de defensa con preguntas cruzadas.

## Cómo resultó

El cronograma de abajo fue el plan del 5 de noviembre. Lo que pasó en realidad:

| Fecha | Qué se hizo |
| --- | --- |
| 5 al 12 nov | Etapa 1: gemelo de 1 GDL, agentes, RE+I y primera prueba de la red en el Aero real (12 nov) |
| 13 nov | Se decidió pasar a 2 GDL (cabeceo y guiñada); corrida de identificación como helicóptero |
| 17 nov | Primeras corridas del DQN en 2 GDL; rondas de entrenamiento 8 a 17 y red final r17 |
| 24 nov | Se encontraron los motores volteados; con el Aero bien armado, r17 sostuvo [0 0] en ±1° (modelo final `q_aero2_2dofVORPrueba2.slx`) |
| 24 nov | Resultados finales en el gemelo, LQR+I resintonizado, manual de usuario y sitio al día |
| Pendiente | Reidentificar con los motores bien, LQR+I en el Aero real, ensayo de defensa |

## Cronograma

Supuesto: la presentación cae en la semana del 30 de noviembre (la fecha oficial está por definir). Las sesiones de laboratorio se acomodan al horario del CPB05.

```mermaid
gantt
    title Proyecto final Aero 2 - Equipo 2
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Arranque
    Repositorio, Pages y lectura del plan          :done,    a1, 2026-11-05, 2d
    Reunion de roles y revision de seguridad        :         a2, 2026-11-09, 1d
    section Modelado e identificacion
    Lab 1 E0 signos y canales, E1 oscilacion libre  :crit,    b1, 2026-11-10, 1d
    Lab 1 E2 mapa estatico                          :crit,    b2, 2026-11-10, 1d
    Lab 2 E3 rotor y E4 validacion                  :crit,    b3, 2026-11-13, 1d
    identificar_modelo y pagina de identificacion   :         b4, 2026-11-13, 4d
    section Agente
    Entrenamiento con Cuadro 3 y estudio comparativo:         c1, 2026-11-06, 7d
    Reentrenar sobre modelo identificado y con DR   :crit,    c2, after b4, 3d
    Evaluacion en simulacion                        :         c3, after c2, 2d
    section Hardware y referencia
    Construir modelos Simulink y prueba SIL         :         d1, 2026-11-09, 5d
    RE+I en la planta real (baja saturacion)        :         d2, 2026-11-13, 1d
    Lab 3 transferencia DQN y RE+I                  :crit,    d3, 2026-11-20, 1d
    Lab 4 perturbaciones y agente DR                :crit,    d4, 2026-11-24, 1d
    Analisis sim-real                               :         d5, after d4, 2d
    section Robustez y cierre
    Robustez 2 por ciento y barrido                 :         e1, after c3, 3d
    Sesion de transferencia 1                       :milestone, m1, 2026-11-17, 0d
    Sesion de transferencia 2                       :milestone, m2, 2026-11-26, 0d
    Conclusiones, video y pulido del sitio          :         e2, 2026-11-26, 4d
    Ensayo de defensa                               :milestone, m3, 2026-11-30, 0d
```

## Sesiones de laboratorio

| Sesión | Objetivo | Scripts y modelos | Personas |
| --- | --- | --- | --- |
| Lab 1 | E0 verificación de canales, signos y paro; E1 oscilación libre; E2 mapa estático (≈ 15 min de corrida) | `E0_generar_senales.m`, `preparar_experimento`, `aero2_identificacion_quarc.slx` | Valerie, Regina |
| Lab 2 | E3 dinámica del rotor y E4 validación cruzada; primera prueba del RE+I con ±15 V | `identificar_modelo.m`, `aero2_control_quarc.slx` | Valerie, Regina |
| Lab 3 | Transferencia del DQN nominal; seguimiento con DQN y RE+I, 3 repeticiones cada uno | `preparar_despliegue.m`, `preparar_corrida` | Regina, Omar |
| Lab 4 | Perturbaciones (voltaje sumado y par físico), agente con aleatorización de dominio, video | `analizar_experimento.m` | Todos |

## Reglas del repositorio

La rúbrica evalúa el historial del repositorio como evidencia del trabajo en equipo, así que se trabaja con commits de cada integrante desde su propia cuenta:

- Cada tarea del cronograma es un *issue* con responsable.
- Cada quien trabaja en una rama (`identificacion`, `agente`, `hardware`) y abre un *pull request* hacia `main`; el revisor indicado en la tabla de roles lo aprueba.
- Mensajes de commit en español y en imperativo: `Agrega datos E2 del Aero 2 (corrida 01)`.
- Los datos del laboratorio (`datos/*.mat`) se suben el mismo día de la sesión; `guardar_corrida` impide sobrescribirlos.
- Las figuras y tablas del sitio las generan los scripts; no se editan a mano.

## Riesgos y mitigación

| Riesgo | Mitigación |
| --- | --- |
| Gemelo digital inservible | Modelo propio identificado en el Aero real (ya decidido) |
| Poco tiempo de laboratorio | Señales de identificación fijas (≈ 25 min en total), modelos QUARC generados por script y ensayo previo con datos sintéticos |
| El DQN entrenado no transfiere | Reentrenar sobre el modelo identificado, aleatorización de dominio y selección por validación; el RE+I sirve de respaldo para validar el montaje |
| Variación entre semillas del DQN | Dos semillas por configuración y selección del mejor punto de control por validación |
| Daño al equipo | Saturación inicial de 15 V, paro enclavado a 50°, habilitación de motores ligada al paro y paro de emergencia a la mano |
