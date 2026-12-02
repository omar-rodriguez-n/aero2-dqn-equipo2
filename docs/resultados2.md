---
title: Resultados en simulación
nav_order: 6
---

# Resultados en simulación
{: .no_toc }

1. TOC
{:toc}

Todas las simulaciones usan el código exacto del bloque de Simulink, con ±12 V, ruido en los encoders y el gemelo nominal. Las tablas y figuras las genera `python/evaluar_final_2gdl.py`. Lo que pasó en el Aero real está en [resultados en el Aero real](experimentos2).

## Controlador clásico: LQR con integrador

Para comparar usamos un LQR con acción integral en los dos ejes, diseñado con el modelo lineal

$$
J_p\ddot\theta + D_p\dot\theta + K_{sp}\theta = \tau_p, \qquad J_{y}\ddot\psi + D_y\dot\psi = \tau_y
$$

con estado $$[e_\theta,\ \dot\theta,\ e_\psi,\ \dot\psi,\ \int e_\theta,\ \int e_\psi]$$, discretizado a 50 ms, $$Q = \mathrm{diag}\big(2/(8°)^2,\ 0.05,\ 2/(8°)^2,\ 0.05,\ 5,\ 2\big)$$ y $$R = \mathrm{diag}(1/0.002^2,\ 1/0.002^2)$$. Los pares que pide se convierten en voltajes con lo que sabemos del Aero: compensación de gravedad, inversión del empuje de cada rotor y resta del par de reacción entre rotores. Los pesos se eligieron entre 144 combinaciones probadas en el gemelo.

## Sostener [0 0] con manos

Es la prueba que más se parece a la demostración: el Aero sostiene [0 0] mientras una "mano" simulada lo empuja o lo detiene.

| Tiempo | Qué hace la mano |
| --- | --- |
| 15 s | Empuja la guiñada |
| 26 a 32 s | Sostiene la guiñada en +35° |
| 42 s | Empuja el cabeceo |
| 50 a 53 s | Sostiene el cabeceo en −10° |

El regreso es el tiempo desde que la mano suelta hasta que el error queda dentro de ±8° en guiñada o ±3° en cabeceo.

{% include tablas/2gdl_final_mano.md %}

![Sostener con manos](../assets/img/2gdl_final_mano.png)

La red regresa el cabeceo en unos 4 s y el LQR+I en unos 6 s: la red aprendió a usar los ±12 V completos en cuanto el cabeceo se va. En la guiñada los dos tardan unos 4 s, cerca del límite físico. Quieto, el LQR+I deja la guiñada casi en 0 y la red a medio grado.

## Cambios de referencia y perturbaciones de voltaje

Modo 1: cada 8 s cambian las referencias de cabeceo (0, 10, −10, 15°) y guiñada (0, ±40°). Modo 2: se suman 2.5 V extra a cada motor durante 3 s.

{% include tablas/2gdl_final_bloque.md %}

![Modo 1](../assets/img/2gdl_final_modo1.png)

![Modo 2](../assets/img/2gdl_final_modo2.png)

Aquí el LQR+I es mejor, sobre todo con las perturbaciones de voltaje. La r17 se entrenó para sostener [0 0] y aguantar manos, que es lo que el equipo eligió para la demostración; con cambios grandes de referencia el cabeceo oscila más y la guiñada se queda hasta 7° lejos.

## Robustez ±2 %

Variamos ±2 % las inercias, la rigidez, los amortiguamientos y los empujes ($$J_p, K_{sp}, D_p, J_{y0}, D_y, g_0, g_1$$): uno a la vez hacia arriba y hacia abajo (14 casos) y 40 combinaciones al azar. En cada caso corrimos el modo 1 y la prueba con manos.

{% include tablas/2gdl_final_robustez.md %}

![Robustez](../assets/img/2gdl_final_robustez.png)

Ninguno de los dos pierde el control en los 54 casos. La red es más sensible: su IAE cambia hasta 13 % y sus tiempos de regreso hasta 5.5 s, contra menos de 2 % del LQR+I. Una red que elige entre 49 acciones cambia de decisión con cambios pequeños de la planta, y la trayectoria se separa, aunque siga regresando a [0 0].

## Plantas que ninguno vio

30 plantas sorteadas de los rangos de aleatorización, más distintas que ±2 %, con la prueba de manos. Cada celda es mediana / percentil 90 del regreso:

{% include tablas/2gdl_final_plantas.md %}

La red no tuvo paros; el LQR+I sí, en 6 plantas, porque su modelo lineal se aleja de la planta cuando cambian la fricción y el acoplamiento.
