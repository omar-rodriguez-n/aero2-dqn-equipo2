---
title: Inicio
layout: home
nav_order: 1
---

# Control de cabeceo y guiñada del Aero 2 con Deep Q-Learning
{: .fs-8 }

Equipo 2 · Omar Rodriguez · Valerie Santos · Regina Cándano — Control Inteligente y Laboratorio, IBERO Otoño 2026
{: .fs-5 .fw-300 }

[Manual de usuario](docs/manual){: .btn .btn-primary .mr-2 } [Resultados en el Aero real](docs/experimentos2){: .btn .mr-2 } [Vista 3D en vivo]({{ '/web/aero2_3d/' | relative_url }}){: .btn .mr-2 } [Repositorio]({{ site.repo_url }}){: .btn }

---

## Qué hicimos

Entrenamos una red DQN que mueve los dos motores del Quanser Aero 2, armado como helicóptero, para mantener el cabeceo θ y la guiñada ψ en su referencia aunque alguien lo empuje o lo detenga con la mano. La red aprendió en un gemelo digital del Aero y después corrió en el Aero real con QUARC, sin reentrenarla. La comparamos con un LQR con integrador.

{: .importante }
Lo probamos en el Aero real el 24 de noviembre, con los motores bien armados, y funcionó: sin tocarlo, la red mantuvo cabeceo y guiñada dentro de ±1° de [0° 0°] en las dos corridas, sin ningún paro. Después de un empujón de −11° en cabeceo y −10° en guiñada, el cabeceo regresó a ±1° en unos 4 s; la guiñada se quedó a 3°–4° de 0.

![Corrida en el Aero real con empujón](assets/img/2gdl_lab_empujon.png)

## Qué pide el enunciado y dónde está

| Entregable | Página |
| --- | --- |
| Modelo no lineal identificado y validado | [Modelo y gemelo digital](docs/gemelo2) |
| MDP, red y entrenamiento | [Agente DQN](docs/agente2) |
| Resultados en simulación contra un controlador clásico | [Resultados en simulación](docs/resultados2) |
| Robustez ±2 % | [Resultados en simulación](docs/resultados2#robustez-2-) |
| Resultados en la planta real | [Resultados en el Aero real](docs/experimentos2) |
| Conclusiones | [Conclusiones](docs/conclusiones) |
| Plan de trabajo, roles y cronograma | [Plan de trabajo](docs/plan) |
| Evidencias: video, datos, modelo y pesos | [Evidencias](docs/evidencias) |

## La planta y el control

| Concepto | Valor |
| --- | --- |
| Configuración | Helicóptero de 2 GDL: el rotor frontal (canal 0) mueve el cabeceo y el trasero (canal 1) la guiñada |
| Periodo del agente | 50 ms; QUARC corre a 2 ms |
| Voltaje | ±12 V por motor |
| Seguridad | Paro si θ pasa de 40° o ψ de 250°; el control vuelve a entrar solo tras 1.5 s quieto cerca de 0 |
| Encoders | 0.125° por cuenta en cabeceo y 0.088° en guiñada |

## Archivos

| Qué | Dónde |
| --- | --- |
| Modelo de Simulink que usamos en el laboratorio | ([`simulink/laboratorio/q_aero2_2dofVORPrueba2.slx`](simulink/laboratorio/q_aero2_2dofVORPrueba2.slx`)) |
| Código del bloque (red y LQR+I) | ([`matlab/bloque_2gdl/`](`matlab/bloque_2gdl/`)) |
| Pesos de la red final | ([`resultados/2gdl/agente_gemelo2.mat`](`resultados/2gdl/agente_gemelo2.mat`)) |
| Gemelo y entrenamiento | ([`python/aero2_2gdl.py`, `config/`](`python/aero2_2gdl.py`, `config/`)) |
| Corridas del laboratorio | ([`datos/laboratorio/`](`datos/laboratorio/`)) |
| Cómo reproducir cada tabla y figura | ([`README.md`](`README.md`)) del repositorio |
