---
title: MDP y agente DQN de 2 GDL
nav_order: 4
---

# Un solo agente DQN para cabeceo y guiñada
{: .no_toc }

1. TOC
{:toc}

{: .importante }
La red final es la **r17** (`resultados/2gdl/agente_gemelo2.mat`, ronda 17, semilla 22, episodio 325). Es la que va dentro del bloque de Simulink final y la que sostuvo [0 0] en el Aero real.

## Decisiones

| Decisión | Elección | Por qué |
| --- | --- | --- |
| Número de agentes | **Uno** que decide los dos voltajes | Los ejes están acoplados: el voltaje que sostiene el cabeceo tuerce la guiñada. Un solo agente ve los dos errores y aprende la compensación; dos agentes separados se estorban |
| Acciones | Incrementos de voltaje por rotor, 7 niveles cada uno: −2, −0.6, −0.15, 0, +0.15, +0.6, +2 V. Juntos son **7 × 7 = 49 acciones** | Como en 1 GDL: los incrementos dan voltajes finos con pocas acciones y evitan saltos. Los pasos grandes llevan rápido a la zona de trabajo y los chicos ajustan |
| Saturación | **±12 V** por rotor | Con 3 V la guiñada no se movió. Con 12 V sobra para vencer su fricción, y el rotor frontal alcanza a compensar el golpe que el trasero le da al cabeceo |
| Periodo | 50 ms (20 Hz) | Igual que en 1 GDL y que el bloque de Simulink |
| Error de guiñada | Envuelto a (−180°, 180°] | La guiñada gira sin tope; el agente toma el camino corto y no hay discontinuidad cuando da la vuelta |
| Objetivo de la red final | **Sostener [0 0] y aguantar perturbaciones** con la mano | Es la demostración que eligió el equipo: que regrese rápido, sin brusquedad, en los dos ejes a la vez |

## Estado (9 entradas)

$$
o_k = \left[\frac{e_{\theta}}{30°},\ \frac{\hat{\dot\theta}}{1\ \text{rad/s}},\ \frac{\theta_{ref}}{30°},\ \frac{e_{\psi}}{60°},\ \frac{\hat{\dot\psi}}{2\ \text{rad/s}},\ \frac{V_{0,k-1}}{24},\ \frac{V_{1,k-1}}{24},\ \frac{z_\theta}{0.25},\ \frac{z_\psi}{0.5}\right]
$$

- $$e_\theta = \theta_{ref} - \theta$$ y $$e_\psi = \mathrm{envolver}(\psi_{ref} - \psi)$$.
- $$\theta_{ref}$$ entra porque el voltaje que sostiene el cabeceo depende del ángulo (gravedad). La guiñada no tiene gravedad, así que $$\psi_{ref}$$ no hace falta.
- $$z_\theta$$ y $$z_\psi$$ son las integrales del error, saturadas en ±3 veces su escala.
- **Fuga en la integral de guiñada.** En la red final, $$z_{\psi,k} = 0.9875\,z_{\psi,k-1} + e_{\psi,k}T_s$$: una constante de tiempo de 4 s. Sin fuga, cuando alguien sostenía la guiñada la integral se llenaba y al soltarla la red se pasaba de largo.
- Los voltajes anteriores entran porque las acciones son incrementos y porque el par de reacción de un rotor depende de su voltaje.

## Recompensa

$$
r_k = \tfrac12 e^{-(e_\theta/3°)^2} + \tfrac12 e^{-(e_\psi/4°)^2} + \tfrac14 e^{-(e_\psi/20°)^2} - 0.5\cdot\tfrac12\left(\frac{\lvert e_\theta\rvert}{30°} + \frac{\lvert e_\psi\rvert}{60°}\right) - 0.05\cdot\tfrac12\left(\hat{\dot\theta}^2 + \left(\frac{\hat{\dot\psi}}{2}\right)^2\right) - 0.5\cdot\tfrac12\left(\left(\frac{\Delta V_0}{24}\right)^2 + \left(\frac{\Delta V_1}{24}\right)^2\right) + r^{prog}_k
$$

Es la forma que funcionó en 1 GDL, repartida entre los dos ejes: campanas para la precisión, un término lineal que empuja a acercarse desde lejos, uno que pide amortiguar y uno que castiga los cambios bruscos de voltaje. La red final agrega dos cosas:

- Una campana ancha de guiñada (20°), porque la de 4° casi no da señal cuando una mano dejó la guiñada a 30° de la referencia.
- Una **recompensa por avanzar**, basada en potencial, que no cambia cuál es la mejor política pero premia cada paso que acerca el Aero a la referencia:

$$
r^{prog}_k = 10\,\frac{\lvert e_{\theta,k-1}\rvert - \gamma\lvert e_{\theta,k}\rvert}{30°} + 20\,\frac{\lvert e_{\psi,k-1}\rvert - \gamma\lvert e_{\psi,k}\rvert}{60°}
$$

Si el cabeceo pasa de 40° el episodio termina con −200.

## Episodios de la red final

Cada episodio usa una planta sorteada del rango de aleatorización ([gemelo de 2 GDL](gemelo2#aleatorización-de-dominio)); se descartan las plantas en que el lazo de pares de reacción entre los dos rotores no es físicamente posible. Encima de eso:

| Qué | Probabilidad por episodio |
| --- | --- |
| Referencias fijas (como sostener [0 0]) en vez de escalones | 50 % |
| Empujón de guiñada (le da entre 0.3 y 1 rad/s), hasta dos por episodio | 40 % cada uno |
| Alguien sostiene la guiñada de 2 a 8 s en otro ángulo | 40 % |
| Empujón de cabeceo (entre 0.2 y 0.6 rad/s) | 30 % |
| Alguien sostiene el cabeceo de 1 a 5 s | 20 % |
| Pulsos ocultos de voltaje de hasta 3 V en cada rotor | 20 % |
| Arranque como después de un rearme (cerca de 0, motores apagados) | 15 % |
| Arranque con la guiñada lejos (hasta ±90°) | 10 % |

Las referencias de los escalones cambian en rampa, como en el bloque (15°/s en cabeceo y 20°/s en guiñada).

## Red y entrenamiento

| Hiperparámetro | Valor |
| --- | --- |
| Red | 9 → 128 → 128 → 49, ReLU (23 345 parámetros) |
| Algoritmo | DQN doble con red objetivo suave y promedio de Polyak de los pesos |
| γ | 0.99 |
| Memoria | 200 000 transiciones, lotes de 64 |
| Ronda 17 | Parte de la red de la ronda 16; 1500 episodios; ε de 0.06 a 0.03; Adam de 10⁻⁴ a 3×10⁻⁵ |
| Validación | Cada 25 episodios se corre **el bloque completo** con `signo_guinada = 1` desde el reposo, como en el laboratorio, en 8 casos: la prueba con manos, el modo 1 y el modo 2. Se guardan las 8 redes con menor costo |
| Selección | Las 8 candidatas se prueban en 12 plantas que el entrenamiento no usó (`python/evaluar_mano_2gdl.py`): paros, tiempos de regreso tras empujones y tras soltar, error quieto y los modos 1 y 2. La elegida fue la del episodio 325 |

{% include tablas/2gdl_final_agente.md %}

![Entrenamiento de la ronda 17](../assets/img/2gdl_final_entrenamiento.png)

El costo de validación sube y baja mucho entre puntos porque cada evaluación corre escenarios con perturbaciones y la política cambia de acción en instantes distintos. Por eso no se elige solo con ese costo: se guardan las mejores y se comparan en plantas nuevas.

## Cómo se llegó a la r17

Cada ronda parte de la red anterior y cambia pocas cosas a la vez. Los registros están en `resultados/2gdl/log/`.

| Etapa | Problema | Cambio |
| --- | --- | --- |
| Primera red (13 nov) | Con acciones al azar y 18 V, la guiñada se iba a girar o el cabeceo pasaba de 40° en el 80 % de los episodios | Saturación de ±12 V, pasos de voltaje más chicos y error de guiñada envuelto |
| Primera red | El Aero como helicóptero es más flojo (periodo libre de 10.4 s) y la guiñada no se mueve con 3 V | Rigidez y fricción medidas en el gemelo; la red de ±12 V parte de la de ±8 V |
| Rondas 7 a 10 | No se sabía el signo del acoplamiento del rotor frontal sobre la guiñada; sorteándolo en los dos sentidos la red aprendía a medias | Gemelo recalibrado con las corridas del 17 nov y rondas sesgadas a cada signo |
| Ronda 8 | Primera red probada en el Aero en 2 GDL (17 nov): cabeceo en ±1.5°, pero la guiñada se atoraba tras sostenerla | Empujones y manos en el entrenamiento, arranques tipo rearme y referencias en rampa |
| Rondas 11 a 13 | Plantas sorteadas imposibles (inercias negativas, pares de reacción que se alimentan solos) hacían que el entrenamiento explotara | Se descartan las plantas imposibles |
| Rondas 14 y 15 | En el gemelo regresaban rápido, pero oscilaban al arrancar desde el reposo con el signo fijo, como en el laboratorio | Toda la validación y la selección se hacen con `signo_guinada = 1` desde el reposo |
| Ronda 16 | La guiñada se pasaba al soltarla y tardaba en arrancar hacia la referencia | Fuga de 4 s en la integral de guiñada, recompensa por avanzar y más episodios de sostener [0 0] |
| Ronda 17 | La aleatorización ancha volvía tímida a la red, y el cabeceo atravesaba el cuerpo con empujones fuertes | Guiñada identificada con tramos limpios, rangos más angostos y topes mecánicos de ±50° en el gemelo: **red final** |
