---
title: Inicio
layout: home
nav_order: 1
---

# Control de cabeceo y guiñada del Aero 2 con Deep Q-Learning
{: .fs-8 }

Equipo 2 · Omar · Valerie · Regina — Control Inteligente y Laboratorio, IBERO Otoño 2026
{: .fs-5 .fw-300 }

[Manual de usuario](docs/manual){: .btn .btn-primary .mr-2 } [Resultados en el Aero real](docs/experimentos2){: .btn .mr-2 } [Vista 3D en vivo]({{ '/web/aero2_3d/' | relative_url }}){: .btn .mr-2 } [Repositorio]({{ site.repo_url }}){: .btn }

---

## Objetivo

Diseñar, entrenar e implementar **un agente DQN (Deep Q-Network)** que controle a la vez el **cabeceo** $$\theta$$ y la **guiñada** $$\psi$$ del Quanser Aero 2 en configuración de **helicóptero de 2 GDL** (rotor frontal horizontal, rotor trasero vertical), primero en un gemelo digital y después en la planta real, evaluando su desempeño ante perturbaciones y variaciones paramétricas y comparándolo con un controlador clásico (LQR con integrador).

{: .importante }
**Resultado.** En el Aero real bien armado, la red final **r17** sostiene cabeceo y guiñada en [0° 0°] dentro de **±1°**, sin paros. Después de un empujón de −11° y −10° en los dos ejes a la vez, el cabeceo cruza 0 en unos 2 s y queda en ±1° en unos 4 s; la guiñada regresa hasta quedar a 3°–4° de 0. Ver [resultados en el Aero real](docs/experimentos2).

El proyecto se hizo en dos etapas. La [etapa 1](docs/etapa1) resolvió el cabeceo con la guiñada bloqueada y probó la red en el Aero real. La etapa 2 extiende el agente a los dos ejes acoplados, que es el reto de 2 GDL del enunciado.

<div class="tarjetas">
  <div class="tarjeta"><strong>1 · Gemelo de 2 GDL</strong>Rotores con empuje cuadrático, pares de reacción cruzados, fuerza centrífuga, giróscopo, fricción, topes del cabeceo y encoders. Guiñada identificada con tramos limpios del Aero.</div>
  <div class="tarjeta"><strong>2 · Agente</strong>Un DQN de 9 entradas y 49 acciones (incrementos de voltaje de cada rotor), entrenado con empujones, manos que lo sostienen y aleatorización de dominio.</div>
  <div class="tarjeta"><strong>3 · Comparación</strong>LQR con integrador, compensación de gravedad, inversión del empuje y desacoplo del par de reacción, resintonizado con el gemelo final.</div>
  <div class="tarjeta"><strong>4 · Planta real</strong>Un bloque MATLAB Function con la red escrita, paro, rearme automático e interruptor, idéntico al bit con la versión de Python.</div>
</div>

## Flujo del proyecto

```mermaid
flowchart LR
    A[Aero 2 real<br/>corridas de identificación] --> B[Gemelo de 2 GDL<br/>Python y MATLAB]
    B --> C[MDP de 2 ejes<br/>9 entradas, 49 acciones]
    C --> D[DQN doble<br/>manos, empujones<br/>y aleatorización]
    D --> E[8 mejores redes<br/>elegida en plantas nuevas]
    E --> F[Bloque DQN 2 GDL<br/>MATLAB Function]
    B -.-> G[LQR+I 2 GDL]
    G --> F2[Bloque LQR+I 2 GDL]
    F --> H[QUARC<br/>Aero 2 real]
    F2 -.-> H
    H -->|corridas EXP2| I[Brecha<br/>simulación-realidad]
    I -.->|motores volteados,<br/>reidentificar| A
```

## Estado

| Entregable del enunciado | Dónde | Estado |
| --- | --- | --- |
| Modelo o gemelo validado | [Gemelo de 2 GDL](docs/gemelo2) | <span class="estado-ok">gemelo identificado</span> · <span class="estado-pend">volver a identificar con los motores bien armados</span> |
| MDP, red y entrenamiento | [MDP y agente](docs/agente2) | <span class="estado-ok">red final r17</span> |
| Resultados en simulación contra controlador clásico | [Resultados de 2 GDL](docs/resultados2) | <span class="estado-ok">listos en el gemelo</span> |
| Robustez ±2 % | [Resultados de 2 GDL](docs/resultados2#robustez-2-) | <span class="estado-ok">lista</span> |
| Resultados experimentales | [Resultados en el Aero real](docs/experimentos2) | <span class="estado-ok">DQN probado en el Aero en 2 GDL</span> · <span class="estado-pend">LQR+I en el Aero real</span> |
| Conclusiones | [Conclusiones](docs/conclusiones) | <span class="estado-ok">listas</span> |
| Manual de usuario | [Manual](docs/manual) | <span class="estado-ok">listo</span> |
| Plan de trabajo, roles y cronograma | [Plan](docs/plan) | <span class="estado-ok">listo</span> |

## Planta y especificaciones de trabajo

| Concepto | Valor |
| --- | --- |
| Configuración | Aero 2, helicóptero de 2 GDL: rotor frontal horizontal (canal 0), trasero vertical (canal 1) |
| Referencias | Demostración: sostener [0° 0°]. El bloque también genera las del enunciado (modo 1: cambios de referencia; modo 2: perturbaciones) o mantiene las que se le den (modo 3, cabeceo hasta ±20°) |
| Periodo del agente $$T_s$$ | 0.05 s (20 Hz); QUARC corre a 2 ms |
| Saturación | ±12 V por rotor (el fabricante permite ±24 V y recomienda ±18 V). Con 3 V la guiñada no vence su fricción |
| Paro automático | $$\lvert\theta\rvert > 40°$$ o $$\lvert\psi\rvert > 250°$$ desde el arranque |
| Rearme automático | 1.5 s con $$\lvert\theta\rvert < 10°$$, $$\lvert\dot\theta\rvert < 20°/s$$, $$\lvert\psi\rvert < 200°$$, $$\lvert\dot\psi\rvert < 30°/s$$; hasta 20 veces. El modo 0 apaga los motores y borra el paro |
| Encoders | Cabeceo 2880 cuentas por vuelta (0.125°), guiñada 4096 (0.088°); la guiñada gira sin tope |
