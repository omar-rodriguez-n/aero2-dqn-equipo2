---
title: Resultados experimentales (1 GDL)
nav_order: 10
parent: "Etapa 1: cabeceo (1 GDL)"
---

# Resultados en la planta real (etapa 1)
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

## Primera sesión en el Aero real (12 nov 2026)

Se usó el modelo de Quanser `q_aero2_2dof_pd.slx` con la guiñada bloqueada, los dos rotores horizontales y el bloque suelto de la red (`matlab/bloque_red`). El modelo guardado quedó como `q_aero2_2dofVOR.slx`: la entrada `cuentas` del bloque sale directo del *HIL Read Encoder Timebase* (antes de la ganancia a radianes), la salida `V0_V1` va por un *Demux* a los dos canales del *HIL Write Analog* y el paso fijo es de 2 ms; la red decide cada 50 ms con su reloj interno.

**Prueba manual de signos (sin red).** Todos los puntos de la lista pasaron: voltaje positivo sube el frente, el encoder cuenta positivo hacia arriba y el paro por ángulo corta los motores.

| Medición | Aero real | Gemelo antes de calibrar | Gemelo calibrado |
| --- | --- | --- | --- |
| Cabeceo con $$u = 3$$ V | 4.8° | 3.3° | 4.8° |
| Cabeceo con $$u = 5$$ V | 13.1° | 9.7° | 13.1° |
| Periodo de la oscilación libre | 6.15 s | 6.15 s | 6.15 s |
| Decaimiento por ciclo (soltando desde 13°) | 0.65 | 0.87 | 0.58 |

El Aero del laboratorio empuja alrededor de 21 % más que el de las mediciones públicas y amortigua bastante más ($$\zeta \approx 0.075$$ contra $$0.010$$). La calibración con estos cuatro datos está en `config/gemelo_aero2_lab_12nov.json`; es parcial (solo $$u > 0$$ y una oscilación), así que la configuración principal del gemelo no se cambió y los agentes entregados son los entrenados con ella.

**Prueba con la red.** La red controló el cabeceo de la planta real sin reentrenar y sin paros. El modelo guardado usa la red de 24 V con referencia constante de 30°.

**Qué predice el gemelo calibrado para esos mismos agentes** (sin reentrenar, escenario `seguimiento`):

| Controlador | IAE [° s] | $$e_{ss}$$ [°] | $$M_p$$ [%] |
| --- | --- | --- | --- |
| DQN 15 V | 129.7 | 0.74 | 11.6 |
| RE+I 15 V | 102.5 | 0.18 | 21.2 |
| DQN 24 V | 128.5 | 0.57 | 18.4 |
| RE+I 24 V | 99.3 | 0.37 | 31.0 |

Con referencias de hasta ±25° las dos redes se asientan a menos de 1° en el gemelo calibrado. En 30°, que es el borde del rango de entrenamiento, la de 24 V se mantiene (30.1°) y la de 15 V tiene excursiones de varios grados: las corridas para el informe se hacen con referencias de ±20° como máximo.

{: .pendiente }
Falta registrar $$\theta$$, $$u$$ y la referencia en las corridas (el *To Host File* del modelo solo guarda cabeceo y guiñada), repetir con cambios de referencia y con perturbación, y correr el RE+I en la planta para la comparación.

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
