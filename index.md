---
title: Inicio
layout: home
nav_order: 1
---

# Control de cabeceo y guiñada del Aero 2 con Deep Q-Learning
{: .fs-8 }

Equipo 2 · Omar · Valerie · Regina — Control Inteligente y Laboratorio, IBERO Otoño 2026
{: .fs-5 .fw-300 }

[Plan de trabajo](docs/plan){: .btn .btn-primary .mr-2 } [Cómo reproducir](docs/reproducir){: .btn .mr-2 } [Repositorio]({{ site.repo_url }}){: .btn }

---

## Objetivo

Diseñar, entrenar e implementar **un agente DQN (Deep Q-Network)** que controle a la vez el **cabeceo** $$\theta$$ y la **guiñada** $$\psi$$ del Quanser Aero 2 en configuración de **helicóptero de 2 GDL** (rotor frontal horizontal, rotor trasero vertical), primero en un gemelo digital y después en la planta real, evaluando su desempeño ante perturbaciones y variaciones paramétricas y comparándolo con un controlador clásico (LQR con integrador).

{: .importante }
El proyecto se hizo en dos etapas. La [etapa 1](docs/etapa1) resolvió el cabeceo con la guiñada bloqueada y probó la red en el Aero real. La etapa 2 extiende el agente a los dos ejes acoplados, que es el reto de 2 GDL del enunciado.

<div class="tarjetas">
  <div class="tarjeta"><strong>1 · Gemelo de 2 GDL</strong>Rotores con empuje cuadrático, pares de reacción cruzados, fuerza centrífuga, giróscopo, fricción y encoders. Calibración automática con una corrida del Aero.</div>
  <div class="tarjeta"><strong>2 · Agente</strong>Un DQN de 9 entradas y 49 acciones (incrementos de voltaje de cada rotor) con integrales del error y aleatorización de dominio.</div>
  <div class="tarjeta"><strong>3 · Comparación</strong>LQR con integrador, compensación de gravedad, inversión del empuje y desacoplo del par de reacción.</div>
  <div class="tarjeta"><strong>4 · Planta real</strong>Bloques MATLAB Function con los pesos escritos, verificados contra el gemelo, para el modelo de QUARC.</div>
</div>

## Flujo del proyecto

```mermaid
flowchart LR
    A[Aero 2 real<br/>corrida de identificación] -->|recalibrar_2gdl.py| B[Gemelo de 2 GDL<br/>Python y MATLAB]
    B --> C[MDP de 2 ejes<br/>9 entradas, 49 acciones]
    C --> D[DQN doble<br/>+ aleatorización de dominio]
    D --> E[Mejor red según<br/>examen en 7 plantas]
    E --> F[Bloque DQN 2 GDL<br/>MATLAB Function]
    B -.-> G[LQR+I 2 GDL]
    G --> F2[Bloque LQR+I 2 GDL]
    F --> H[QUARC<br/>Aero 2 real]
    F2 --> H
    H -->|corridas EXP2| I[Brecha<br/>simulación-realidad]
```

## Estado

| Entregable del enunciado | Dónde | Estado |
| --- | --- | --- |
| Modelo o gemelo validado | [Gemelo de 2 GDL](docs/gemelo2) | <span class="estado-ok">gemelo y calibración listos</span> · <span class="estado-pend">calibrar con la corrida del Aero en 2 GDL</span> |
| MDP, red y entrenamiento | [MDP y agente](docs/agente2) | <span class="estado-ok">agente entrenado en el gemelo</span> |
| Resultados en simulación contra controlador clásico | [Resultados de 2 GDL](docs/resultados2) | <span class="estado-ok">listos en el gemelo</span> |
| Robustez ±2 % | [Resultados de 2 GDL](docs/resultados2#robustez-2-) | <span class="estado-ok">lista</span> |
| Resultados experimentales | [Implementación](docs/bloque2), [Experimentos](docs/resultados-experimentales) | <span class="estado-ok">1 GDL probado en el Aero</span> · <span class="estado-pend">corridas de 2 GDL</span> |
| Conclusiones | [Conclusiones](docs/conclusiones) | <span class="estado-pend">completar con las corridas reales</span> |
| Plan de trabajo, roles y cronograma | [Plan](docs/plan) | <span class="estado-ok">listo</span> |

## Planta y especificaciones de trabajo

| Concepto | Valor |
| --- | --- |
| Configuración | Aero 2, helicóptero de 2 GDL: rotor frontal horizontal (canal 0), trasero vertical (canal 1) |
| Referencias | Cabeceo ±20°, guiñada ±60°. En el Aero, el bloque genera las del enunciado (modo 1: cambios de referencia; modo 2: perturbaciones) o mantiene las que se le den (modo 3) |
| Periodo del agente $$T_s$$ | 0.05 s (20 Hz); QUARC corre a 2 ms |
| Saturación | ±12 V por rotor (el fabricante permite ±24 V y recomienda ±18 V). Con 3 V la guiñada no vence su fricción |
| Paro automático | $$\lvert\theta\rvert > 40°$$, $$\lvert\psi\rvert > 250°$$ desde el arranque, o la guiñada no se mueve con 10 V en el rotor trasero |
| Encoders | Cabeceo 2880 cuentas por vuelta (0.125°), guiñada 4096 (0.088°); la guiñada gira sin tope |
