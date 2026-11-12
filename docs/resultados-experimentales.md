---
title: Resultados experimentales
nav_order: 10
---

# Resultados en la planta real
{: .no_toc }

1. TOC
{:toc}

## Matriz de corridas

Cada celda son 3 repeticiones (`_01`, `_02`, `_03`). Los nombres siguen la convención `EXP_<escenario>_<controlador>_<nn>.mat`, que es la que entiende `analizar_experimento.m`; el controlador es `rei`, `dqn` (agente nominal) o `dqndr` (agente con aleatorización de dominio).

| Escenario | RE+I | DQN | DQN con aleatorización | Saturación |
| --- | --- | --- | --- | --- |
| `seguimiento_suave` | ✔ | ✔ | ✔ | 15 V |
| `seguimiento` | ✔ | ✔ | ✔ | 24 V |
| `perturbacion_voltaje` | ✔ | ✔ | ✔ | 24 V |
| Par físico (golpe o masa en el cuerpo) | ✔ | ✔ | ✔ | 24 V, sobre `seguimiento_suave` |

Para la perturbación de par físico se corre `seguimiento_suave` y se aplica el par a mano en un instante anotado en la bitácora (o se pega una masa conocida a una distancia conocida del pivote, que equivale a un $$\tau_d$$ constante de $$m g r\cos\theta$$).

## Resultados

{: .pendiente }
Se generan con `analizar_experimento.m`. Cada figura compara la corrida real contra la simulación del mismo controlador, con la misma referencia, la misma perturbación de voltaje y el mismo ángulo inicial, sobre el modelo identificado.

{% include tablas/experimentos.md %}

![Seguimiento suave con RE+I](../assets/img/exp_EXP_seguimiento_suave_rei_01.png)
![Seguimiento suave con DQN](../assets/img/exp_EXP_seguimiento_suave_dqn_01.png)
![Seguimiento con DQN](../assets/img/exp_EXP_seguimiento_dqn_01.png)
![Seguimiento con DQN y aleatorización](../assets/img/exp_EXP_seguimiento_dqndr_01.png)
![Perturbación de voltaje con DQN](../assets/img/exp_EXP_perturbacion_voltaje_dqn_01.png)
![Perturbación de voltaje con RE+I](../assets/img/exp_EXP_perturbacion_voltaje_rei_01.png)

## Guía para analizar la brecha simulación-realidad

Para cada diferencia entre la curva real y la simulada, identificar a cuál de estas causas corresponde y apoyarla con datos:

| Síntoma en la planta real | Causa probable | Cómo comprobarlo |
| --- | --- | --- |
| Error estacionario mayor que en simulación, que cambia de signo según el lado | Zona muerta o asimetría mal identificadas | Comparar $$u$$ en estado estacionario con $$\tau_{ss}^{-1}(K_{sp}\sin\theta_{ref})$$ del modelo |
| Oscilación lenta (periodo ~5 s) alrededor de la referencia | $$D_p$$ o $$K_{sp}$$ distintos, o fricción de Coulomb | FIT por ventanas de E4; repetir E1 |
| Castañeteo del voltaje mayor que en simulación | Ruido del encoder o vibración del cuerpo que el modelo no tiene | Espectro de $$\hat{\dot\theta}$$ real contra simulado |
| Respuesta más lenta al inicio de cada escalón | $$\tau_m$$ subestimada o retardo de la comunicación USB | Desfase entre el primer cambio de $$u$$ y el primer cambio de $$\theta$$ |
| Comportamiento distinto conforme se calientan los motores | Deriva de $$K_\pm$$ con la temperatura | Repetir la misma corrida al inicio y al final de la sesión |

El agente con aleatorización de dominio debería reducir las diferencias de las primeras cuatro filas; si no lo hace, es evidencia de que el rango de aleatorización no cubre la planta real.
