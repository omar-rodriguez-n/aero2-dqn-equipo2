---
title: Resultados de 2 GDL
nav_order: 5
---

# Resultados en el gemelo de 2 GDL
{: .no_toc }

1. TOC
{:toc}

Todas las corridas de esta página usan **el código exacto del bloque de Simulink** (`python/bloque_2gdl.py`, idéntico al bit con el `.m`): arranque de 1 s con los motores en 0, `signo_guinada = 1` como en el laboratorio, referencias en rampa, rearme automático, ruido en los encoders y en el empuje, y saturación de ±12 V. La planta es el gemelo nominal de `config/gemelo2_aero2.json`. Las tablas y figuras las genera `python/evaluar_final_2gdl.py`.

{: .nota }
Este gemelo se identificó con las corridas del 17 de noviembre, cuando los motores del Aero estaban volteados (ver [resultados en el Aero real](experimentos2)). Los números de esta página comparan la red y el LQR+I **en el gemelo**; lo que pasó en el Aero bien armado está en esa otra página.

## Controlador de comparación: LQR con integrador

El enunciado pide comparar contra un controlador clásico. El de 2 GDL es un **LQR con acción integral en los dos ejes**, diseñado sobre el modelo lineal en pares

$$
J_p\ddot\theta + D_p\dot\theta + K_{sp}\theta = \tau_p, \qquad J_{y}\ddot\psi + D_y\dot\psi = \tau_y
$$

con estado $$[\theta - \theta_{ref},\ \dot\theta,\ \psi - \psi_{ref},\ \dot\psi,\ \int e_\theta,\ \int e_\psi]$$, discretizado a 50 ms y resuelto con la ecuación de Riccati discreta. Los pares que pide el LQR se convierten en voltajes con lo que sabemos del Aero:

1. Se suma el par de gravedad de la referencia, $$K_{sp}\sin\theta_{ref}$$.
2. Se invierte el empuje cuadrático del rotor frontal para obtener $$V_0$$, restando el par de reacción que mete el rotor trasero en el cabeceo.
3. Se invierte el empuje del rotor trasero para obtener $$V_1$$.

Cerca de 0 V el empuje cuadrático tiene ganancia casi nula y su inversa ganancia infinita, así que por debajo de 10 V la inversión se reemplaza por una recta; sin eso el voltaje castañeteaba. La velocidad se filtra con una constante de tiempo de 0.25 s y las integrales se limitan a ±0.5 rad s.

**Resintonización con el gemelo identificado (24 nov).** Con los pesos anteriores, el LQR+I llegaba al paro de cabeceo en el modo 1 del gemelo nuevo. Se probaron 144 combinaciones de pesos, filtro y límite de las integrales con los dos modos del enunciado y la prueba con manos. Se eligió duplicar el peso de los dos ángulos: $$Q = \mathrm{diag}\big(2/(8°)^2,\ 0.05,\ 2/(8°)^2,\ 0.05,\ 5,\ 2\big)$$ y $$R = \mathrm{diag}(1/0.002^2,\ 1/0.002^2)$$. Es un controlador clásico fuerte: usa el modelo para cancelar la gravedad, la no linealidad del empuje y el acoplamiento, que es justo lo que el agente tiene que aprender solo.

## Prueba principal: sostener [0 0] con manos

Es la prueba que más se parece a la demostración: el Aero sostiene [0 0] mientras alguien lo empuja o lo detiene con la mano.

| Tiempo | Qué hace la "mano" |
| --- | --- |
| 15 s | Empujón de guiñada: le da 0.8 rad/s en medio segundo |
| 26 a 32 s | Sostiene la guiñada en +35° (resorte y amortiguador, como una mano) |
| 42 s | Empujón de cabeceo: le da 0.5 rad/s en 0.3 s |
| 50 a 53 s | Sostiene el cabeceo en −10° |

El **regreso** es el tiempo desde que la mano suelta hasta que el error (promediado en 0.5 s) queda dentro de ±8° en guiñada o ±3° en cabeceo.

{% include tablas/2gdl_final_mano.md %}

![Sostener con manos](../assets/img/2gdl_final_mano.png)

El DQN regresa el cabeceo en 3.7 a 4.1 s y el LQR+I en 5.6 a 6 s: la red aprendió a usar los ±12 V completos en cuanto ve que el cabeceo se va, mientras que el LQR+I no puede ser más agresivo sin castañetear. En la guiñada los dos tardan unos 4 s (el límite físico con ±12 V es de 3 a 3.5 s para 35°). Quieto, el LQR+I deja la guiñada casi en 0 gracias a su integrador sin fuga, pero el cabeceo a 1°; la red deja los dos a 0.4°–0.5°.

## Modos 1 y 2 del enunciado

{% include tablas/2gdl_final_bloque.md %}

![Modo 1](../assets/img/2gdl_final_modo1.png)

![Modo 2](../assets/img/2gdl_final_modo2.png)

{: .importante }
La red r17 se entrenó para **sostener [0 0] y aguantar perturbaciones**, que es lo que el equipo eligió como objetivo de la demostración. En los cambios grandes de referencia (modo 1) el cabeceo oscila más que con el LQR+I y la guiñada se queda hasta 7° lejos de la referencia; con las perturbaciones de voltaje (modo 2), el LQR+I es claramente mejor. Una red entrenada para seguir referencias grandes daría otro resultado en estos dos modos.

## Robustez ±2 %

Se varían ±2 % las inercias, la rigidez, los amortiguamientos y los empujes de los dos rotores ($$J_p, K_{sp}, D_p, J_{y0}, D_y, g_0, g_1$$): uno a la vez hacia arriba y hacia abajo (14 casos) y 40 combinaciones al azar. En cada caso se corren el modo 1 (cambio del IAE combinado $$\mathrm{IAE}_\theta + \tfrac13\mathrm{IAE}_\psi$$) y la prueba con manos (cambio de la suma de los cuatro regresos).

{% include tablas/2gdl_final_robustez.md %}

![Robustez](../assets/img/2gdl_final_robustez.png)

Ninguno de los dos pierde el control en los 54 casos. El DQN es más sensible: su IAE cambia hasta 13 % y la suma de regresos hasta 5.5 s, mientras que el LQR+I cambia menos de 2 %. Es lo que se espera de una política aprendida, que es una función discontinua (un $$\arg\max$$ sobre 49 acciones): un cambio pequeño en la planta hace que la red tome otra acción en algún instante y la trayectoria se separa. Aun así, con las variaciones del enunciado la red sigue regresando a [0 0] sin paros.

## Plantas que ninguno vio

30 plantas sorteadas del rango de aleatorización (más anchas que ±2 %; ver [gemelo](gemelo2#aleatorización-de-dominio)), con la prueba de manos. Cada celda es mediana / percentil 90 del regreso:

{% include tablas/2gdl_final_plantas.md %}

La red no tuvo paros en las 30 plantas; el LQR+I llegó al paro en 6, porque su modelo lineal se aleja de la planta cuando cambian la fricción y el acoplamiento (en esas plantas el rearme lo volvió a encender). En la mediana, el LQR+I regresa la guiñada más rápido (4.6 s contra 6.3 s después del empujón) y la red regresa más rápido el cabeceo (5.4 s contra 7.5 s). Las medianas cuentan todas las plantas.
