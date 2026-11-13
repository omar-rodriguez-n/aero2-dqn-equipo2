---
title: Resultados de 2 GDL
nav_order: 5
---

# Resultados en el gemelo de 2 GDL
{: .no_toc }

1. TOC
{:toc}

## Controlador de comparación: LQR con integrador

El enunciado pide comparar contra un controlador clásico. El de 2 GDL es un **LQR con acción integral en los dos ejes**, diseñado sobre el modelo lineal en pares

$$
J_p\ddot\theta + D_p\dot\theta + K_{sp}\theta = \tau_p, \qquad J_{y}\ddot\psi + D_y\dot\psi = \tau_y
$$

con estado $$[\theta - \theta_{ref},\ \dot\theta,\ \psi - \psi_{ref},\ \dot\psi,\ \int e_\theta,\ \int e_\psi]$$, discretizado a 50 ms y resuelto con la ecuación de Riccati discreta. Los pares que pide el LQR se convierten en voltajes con lo que sabemos del Aero:

1. Se suma el par de gravedad de la referencia, $$K_{sp}\sin\theta_{ref}$$.
2. Se invierte el empuje cuadrático del rotor frontal para obtener $$V_0$$, restando el par de reacción que mete el rotor trasero en el cabeceo.
3. Se invierte el empuje del rotor trasero para obtener $$V_1$$, restando el par de reacción que el rotor frontal mete en la guiñada (desacoplo).

Cerca de 0 V el empuje cuadrático tiene ganancia casi nula y su inversa ganancia infinita, así que por debajo de 10 V la inversión se reemplaza por una recta; sin eso el voltaje castañeteaba. La velocidad se filtra con una constante de tiempo de 0.4 s. Es un controlador clásico fuerte: usa el modelo para cancelar la gravedad, la no linealidad del empuje y el acoplamiento, que es justo lo que el agente tiene que aprender solo.

## Comparación

{: .nota }
El LQR+I tiene un compromiso que no se pudo resolver: con ganancias altas sigue bien la guiñada pero los voltajes castañetean de tope a tope (±8 V) porque el modelo lineal ignora el retardo de los rotores y el golpe de su par de reacción; con ganancias bajas (las de abajo) los voltajes son suaves pero la fricción de la guiñada lo deja 2° a 4° lejos de la referencia. El DQN aprendió a dar el empujón que vence la fricción y luego bajar el voltaje.


{% include tablas/2gdl_metricas.md %}

![Escalones en los dos ejes](../assets/img/2gdl_seguimiento.png)

![Escalones pequeños](../assets/img/2gdl_suave.png)

![Perturbaciones](../assets/img/2gdl_perturbacion.png)

## Robustez ±2 %

Se varían ±2 % las inercias, la rigidez, los amortiguamientos y los empujes de los dos rotores ($$J_p, K_{sp}, D_p, J_{y0}, D_y, g_0, g_1$$): uno a la vez hacia arriba y hacia abajo (14 casos) y 40 combinaciones al azar. El IAE combinado es $$\mathrm{IAE}_\theta + \tfrac13\mathrm{IAE}_\psi$$.

{% include tablas/2gdl_robustez.md %}

![Robustez](../assets/img/2gdl_robustez.png)

## Plantas que ninguno vio

30 plantas sorteadas del rango de aleatorización (más anchas que ±2 %), escenario de validación:

{% include tablas/2gdl_plantas.md %}
