---
title: Agente DQN
nav_order: 5
---

# Agente DQN
{: .no_toc }

1. TOC
{:toc}

Un solo agente decide los dos voltajes, porque los ejes están acoplados: el voltaje que sostiene el cabeceo también tuerce la guiñada, y uno que solo viera un eje no podría compensarlo. La red final es la r17 (`resultados/2gdl/agente_gemelo2.mat`).

## Estado

$$
o_k = \left[\frac{e_{\theta}}{30°},\ \frac{\dot\theta}{1\ \text{rad/s}},\ \frac{\theta_{ref}}{30°},\ \frac{e_{\psi}}{60°},\ \frac{\dot\psi}{2\ \text{rad/s}},\ \frac{V_{0,k-1}}{24},\ \frac{V_{1,k-1}}{24},\ \frac{z_\theta}{0.25},\ \frac{z_\psi}{0.5}\right]
$$

- $$e_\theta = \theta_{ref} - \theta$$ y $$e_\psi = \psi_{ref} - \psi$$, este último envuelto a ±180° para que la red tome el camino corto.
- $$\theta_{ref}$$ entra porque el voltaje que sostiene el cabeceo depende del ángulo; la guiñada no tiene gravedad y no lo necesita.
- $$z_\theta$$ y $$z_\psi$$ son las integrales del error, para quitar el error en estado estacionario. La de guiñada tiene una fuga de 4 s ($$z_{\psi,k} = 0.9875\,z_{\psi,k-1} + e_{\psi,k}T_s$$); sin ella, cuando alguien sostenía la guiñada, la integral se llenaba y al soltarla el Aero se pasaba de largo.
- Los voltajes anteriores entran porque las acciones son incrementos.

## Acciones

Cada 50 ms la red elige un incremento de voltaje para cada rotor entre −2, −0.6, −0.15, 0, +0.15, +0.6 y +2 V: 7 × 7 = 49 acciones, con saturación de ±12 V. Los pasos grandes llevan rápido a la zona de trabajo y los chicos ajustan fino, sin necesitar cientos de acciones.

## Recompensa

$$
r_k = \tfrac12 e^{-(e_\theta/3°)^2} + \tfrac12 e^{-(e_\psi/4°)^2} + \tfrac14 e^{-(e_\psi/20°)^2} - 0.25\left(\frac{\lvert e_\theta\rvert}{30°} + \frac{\lvert e_\psi\rvert}{60°}\right) - 0.025\left(\dot\theta^2 + \frac{\dot\psi^2}{4}\right) - 0.25\left(\frac{\Delta V_0^2 + \Delta V_1^2}{24^2}\right) + r^{prog}_k
$$

- Las campanas premian la precisión; la ancha de guiñada (20°) da señal aunque una mano la haya dejado lejos. Los términos negativos piden acercarse desde lejos, amortiguar y no cambiar el voltaje de golpe.
- $$r^{prog}_k$$ premia cada paso que acerca el Aero a la referencia: $$10\,(\lvert e_{\theta,k-1}\rvert - \gamma\lvert e_{\theta,k}\rvert)/30° + 20\,(\lvert e_{\psi,k-1}\rvert - \gamma\lvert e_{\psi,k}\rvert)/60°$$. Como es una diferencia de potencial, no cambia cuál es la mejor política.
- Si el cabeceo pasa de 40°, el episodio termina con −200.

## Episodios

Cada episodio usa una planta sorteada (ver [aleatorización de dominio](gemelo2#aleatorización-de-dominio)) y, encima, perturbaciones como las de la demostración:

| Qué pasa en el episodio | Probabilidad |
| --- | --- |
| Referencia fija, como sostener [0 0] | 50 % |
| Empujón de guiñada (hasta dos por episodio) | 40 % cada uno |
| Alguien sostiene la guiñada de 2 a 8 s | 40 % |
| Empujón de cabeceo | 30 % |
| Alguien sostiene el cabeceo de 1 a 5 s | 20 % |
| Pulsos ocultos de voltaje de hasta 3 V | 20 % |
| Arranque como después de un rearme | 15 % |

## Red y entrenamiento

| Hiperparámetro | Valor |
| --- | --- |
| Red | 9 → 128 → 128 → 49, ReLU |
| Algoritmo | DQN doble con red objetivo suave |
| γ | 0.99 |
| Memoria y lote | 200 000 transiciones, lotes de 64 |
| Exploración | ε de 0.06 a 0.03 (la ronda parte de una red ya entrenada) |
| Tasa de aprendizaje | Adam, de 10⁻⁴ a 3×10⁻⁵ |

{% include tablas/2gdl_final_agente.md %}

![Entrenamiento de la ronda 17](../assets/img/2gdl_final_entrenamiento.png)

Cada 25 episodios se prueba el bloque completo, igual que en el laboratorio, con empujones, manos y cambios de referencia, y se guardan las 8 redes con menor costo. El costo sube y baja mucho entre puntos, así que no elegimos solo con él: las 8 candidatas se probaron en 12 plantas que el entrenamiento no usó y se quedó la del episodio 325.

## Cómo llegamos a la r17

Cada ronda parte de la red anterior y cambia pocas cosas:

| Rondas | Problema | Cambio |
| --- | --- | --- |
| Primeras | Con 18 V y acciones al azar, el Aero se salía del rango en el 80 % de los episodios | ±12 V, pasos más chicos y error de guiñada envuelto |
| 8 | En el Aero (17 nov) el cabeceo funcionaba, pero la guiñada se atoraba tras sostenerla | Empujones y manos en el entrenamiento |
| 11 a 13 | Plantas sorteadas imposibles hacían explotar el entrenamiento | Se descartan esas plantas |
| 14 y 15 | Oscilaban al arrancar desde el reposo, como en el laboratorio | Validar y elegir siempre arrancando desde el reposo |
| 16 | La guiñada se pasaba al soltarla | Fuga en la integral y recompensa por avanzar |
| 17 | La red era tímida y el cabeceo atravesaba el cuerpo en el gemelo | Guiñada identificada, rangos más angostos y topes de ±50°: red final |
