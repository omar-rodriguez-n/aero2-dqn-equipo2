---
title: Inicio
layout: home
nav_order: 1
---

# Control de cabeceo del Aero 2 con Deep Q-Learning
{: .fs-8 }

Equipo 2 · Omar · Valerie · Regina — Control Inteligente y Laboratorio, IBERO Otoño 2026
{: .fs-5 .fw-300 }

[Plan de trabajo](docs/plan){: .btn .btn-primary .mr-2 } [Cómo reproducir](docs/reproducir){: .btn .mr-2 } [Repositorio]({{ site.repo_url }}){: .btn }

---

## Objetivo

Diseñar, entrenar e implementar un agente **DQN (Deep Q-Network)** que haga que el ángulo de cabeceo $$\theta$$ del Quanser Aero 2 (un grado de libertad, guiñada bloqueada) siga una referencia $$\theta_{ref}$$, primero en simulación y después en la planta real, evaluando su desempeño ante perturbaciones y variaciones paramétricas y comparándolo con un controlador por variables de estado.

{: .importante }
El gemelo digital de Quanser no funcionó en las computadoras del CPB05, así que el equipo usa la **opción 1 del enunciado**: el modelo no lineal propuesto, con sus parámetros y la característica par-voltaje de los rotores **identificados experimentalmente en el Aero 2 real**. Ese modelo es el entorno de entrenamiento.

{: .nota }
Mientras llega la identificación completa, el entrenamiento usa un [gemelo digital propio](docs/gemelo): rotores, empuje cuadrático y fluctuación del empuje ajustados a mediciones de un Aero 2 real, con las mismas ecuaciones en Python y en MATLAB y recalibración automática con los datos del laboratorio.

<div class="tarjetas">
  <div class="tarjeta"><strong>1 · Modelo</strong>Ecuación no lineal con zona muerta, asimetría, curvatura y saturación del rotor, dinámica del rotor, fricción y cuantización del encoder.</div>
  <div class="tarjeta"><strong>2 · Identificación</strong>Cuatro experimentos en el Aero real (oscilación libre, mapa estático, dinámica del rotor, validación cruzada).</div>
  <div class="tarjeta"><strong>3 · Agente</strong>MDP con acciones incrementales de voltaje y recompensa gaussiana; DQN doble con selección de puntos de control.</div>
  <div class="tarjeta"><strong>4 · Planta real</strong>Política exportada a un bloque MATLAB Function en QUARC, con saturación, paro automático y comparación contra RE+I.</div>
</div>

## Flujo del proyecto

```mermaid
flowchart LR
    A[Aero 2 real<br/>experimentos E1-E4] -->|datos| B[identificar_modelo.m<br/>modelo no lineal]
    B --> C[Entorno rlFunctionEnv<br/>MDP incremental]
    C --> D[DQN doble<br/>+ aleatorización de dominio]
    D --> E[Selección del mejor<br/>punto de control]
    E --> F[Pesos W1..b3<br/>bloque MATLAB Function]
    F --> G[Simulink SIL<br/>aero2_control_sim]
    G --> H[QUARC<br/>aero2_control_quarc]
    H -->|corridas EXP| I[analizar_experimento.m<br/>brecha sim-real]
    B -.-> J[RE+I por reubicación<br/>de polos]
    J --> G
```

## Estado

| Entregable del enunciado | Dónde | Estado |
| --- | --- | --- |
| Obtención y validación del modelo no lineal | [Modelo](docs/modelo), [Identificación](docs/identificacion) | <span class="estado-ok">código y protocolo listos, probados con datos sintéticos</span> · <span class="estado-pend">faltan datos del Aero</span> |
| Formulación del MDP, arquitectura y entrenamiento | [MDP](docs/mdp), [Agente DQN](docs/agente) | <span class="estado-ok">agentes entrenados con el Cuadro 3 y estudio comparativo</span> · <span class="estado-pend">reentrenar con el modelo identificado</span> |
| Controlador de referencia | [RE+I](docs/referencia) | <span class="estado-ok">listo</span> |
| Resultados en simulación | [Simulación](docs/resultados-simulacion) | <span class="estado-ok">listos con el Cuadro 3</span> · <span class="estado-pend">repetir con el modelo identificado</span> |
| Resultados experimentales | [Implementación](docs/implementacion), [Experimentos](docs/resultados-experimentales) | <span class="estado-pend">sesiones de laboratorio</span> |
| Robustez ±2 % | [Robustez](docs/robustez) | <span class="estado-ok">lista con el Cuadro 3</span> · <span class="estado-pend">repetir con el modelo identificado</span> |
| Conclusiones | [Conclusiones](docs/conclusiones) | <span class="estado-ok">redactadas con la evidencia de simulación</span> · <span class="estado-pend">faltan los datos del Aero real</span> |
| Plan de trabajo, roles y cronograma | [Plan](docs/plan) | <span class="estado-ok">listo</span> |

## Planta y especificaciones de trabajo

| Concepto | Valor |
| --- | --- |
| Configuración | Aero 2, 1 GDL, guiñada bloqueada, ambos rotores en modo diferencial |
| Rango de referencias | ±30° |
| Periodo del agente $$T_s$$ | 0.05 s (20 Hz); QUARC corre a 2 ms |
| Saturación del fabricante | ±24 V (las pruebas inician en ±15 V) |
| Paro automático | $$\lvert\theta\rvert > 50°$$ (topes mecánicos aproximados −62° / +54°) |
| Encoder de cabeceo | 2880 cuentas por vuelta (0.125°) |
