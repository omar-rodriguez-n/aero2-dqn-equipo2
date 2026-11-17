---
title: Gemelo digital de 2 GDL
nav_order: 3
---

# Gemelo digital del Aero 2 en configuración helicóptero
{: .no_toc }

1. TOC
{:toc}

## Qué cambió y por qué

El proyecto pasó de controlar solo el cabeceo (guiñada bloqueada, los dos rotores horizontales) a controlar **cabeceo y guiñada a la vez** en la configuración de **helicóptero de 2 GDL** del manual del Aero 2: el rotor frontal queda horizontal y mueve el cabeceo; el trasero queda vertical, empuja de lado y mueve la guiñada. La guiñada gira sin tope gracias al anillo colector.

En esta configuración los dos ejes están acoplados:

- El rotor frontal, además de levantar la nariz, **tuerce la guiñada** con su par de reacción. Para sostener el cabeceo en 20° hace falta un par que el rotor trasero tiene que compensar todo el tiempo.
- El rotor trasero, además de girar la guiñada, **empuja el cabeceo** con su propio par de reacción, porque su eje queda alineado con el eje de cabeceo.
- Cuando la guiñada gira rápido, la fuerza centrífuga baja la nariz, y la hélice frontal actúa como giróscopo.

El gemelo de 1 GDL ([etapa 1](gemelo)) no tiene nada de esto, así que se construyó uno nuevo que reutiliza el modelo de los rotores ya validado contra mediciones reales.

## Ecuaciones

Estado: $$x = [\theta,\ \dot\theta,\ \psi,\ \dot\psi,\ \omega_0,\ \omega_1]$$ (cabeceo, guiñada y velocidad de cada rotor). Entradas: $$V_0$$ (rotor frontal, canal 0) y $$V_1$$ (rotor trasero, canal 1).

**Rotores** (los mismos del gemelo de 1 GDL, ajustados con mediciones de otro Aero 2 real):

$$
J_{eq}\dot\omega_i = \frac{k_t}{R_m}\big(\mathrm{dz}(V_i) - k_m\omega_i\big) - k_v\omega_i - \rho k_q\,\omega_i\lvert\omega_i\rvert
$$

**Empuje** cuadrático, más débil en reversa: $$F_i = \rho k_f g_i\,\omega_i^2$$ si $$\omega_i \ge 0$$ y $$-\rho k_f g_i r_{inv}\,\omega_i^2$$ si $$\omega_i < 0$$.

**Par de reacción** de cada rotor sobre el cuerpo: $$Q_i = \tfrac{k_t}{R_m}\big(\mathrm{dz}(V_i) - k_m\omega_i\big) - k_v\omega_i = J_{eq}\dot\omega_i + \rho k_q\,\omega_i\lvert\omega_i\rvert$$.

**Cabeceo**:

$$
J_p\ddot\theta = D_t F_0 + k_p Q_1 + \tau_{d,\theta} - \big[D_p + k_a(\lvert\omega_0\rvert + \lvert\omega_1\rvert)\big]\dot\theta - K_{sp}\sin(\theta - \theta_0) - \tau_c\tanh(50\dot\theta) - J_c\sin\theta\cos\theta\,\dot\psi^2 - c_g\,\omega_0\dot\psi\sin\theta
$$

**Guiñada**:

$$
\big(J_{y0} - J_c\sin^2\theta\big)\ddot\psi = \big(D_t F_1 + k_y Q_0\big)\cos\theta + \tau_{d,\psi} - \big[D_y + k_{ay}(\lvert\omega_0\rvert + \lvert\omega_1\rvert)\big]\dot\psi - \tau_{cy}\tanh(20\dot\psi) + 2J_c\sin\theta\cos\theta\,\dot\theta\dot\psi + c_g\,\omega_0\dot\theta\sin\theta
$$

Los términos con $$J_c$$ salen del lagrangiano: los dos conjuntos de rotor están a $$D_t$$ del pivote, así que la inercia de guiñada baja cuando la nariz se inclina, y eso produce la fuerza centrífuga en el cabeceo y el término de Coriolis en la guiñada.

Encima de la dinámica: retardo de hasta 40 ms, fluctuación aleatoria del empuje, encoders de 2880 (cabeceo) y 4096 (guiñada) cuentas por vuelta con una cuenta de ruido, y velocidad estimada por diferencias, igual que en el bloque de Simulink. Integración con RK4 en 5 subpasos de 10 ms.

## De dónde salen los números

{% include tablas/2gdl_parametros.md %}

Los acoplamientos $$k_p$$ y $$k_y$$ se escalaron para reproducir los cocientes de la identificación lineal de Quanser para el helicóptero ($$K_{py}/K_{yy} = 0.22$$ y $$K_{yp}/K_{pp} = -0.99$$, archivo `aero2_parameters_id.m` del repositorio oficial). Los valores de Quanser están en V, así que no se usan directo: el gemelo trabaja con empuje cuadrático, que es lo que se midió.

## Lo que no se pudo medir y cómo se cubre

| Incógnita | Cómo se resolvió |
| --- | --- |
| Sentido del encoder de guiñada y hacia dónde empuja el rotor trasero con V1 > 0 | El bloque lo detecta al arrancar. En el gemelo, la guiñada positiva es **siempre** hacia donde empuja V1 > 0 |
| Signo del acoplamiento del rotor frontal sobre la guiñada ($$k_y$$) | En ese marco es una propiedad del hardware (hélices, polaridad de los motores), no del encoder. En la identificación de Quanser para el helicóptero, $$K_{yp}/K_{yy} < 0$$ y $$K_{py} > 0$$; nuestro Aero dio $$k_p > 0$$ (V1 > 0 sube la nariz), igual que Quanser. Se toma $$k_y < 0$$ y se sortea entre −1.7 y −0.6. Con los dos signos sorteados la red no aprendió |
| Si V1 > 0 es el sentido eficiente de la hélice trasera | Eficiencia en reversa del rotor trasero `rinv1` sorteada entre 0.5 y 1.5, y su factor de empuje entre 0.6 y 1.35 veces el nominal |
| Fricción seca de la guiñada | Sorteada entre 0.0008 y 0.005 N m |

## Aleatorización de dominio

Cada episodio usa una planta distinta. Los rangos son anchos mientras el gemelo no esté calibrado con nuestro Aero en 2 GDL; tras la calibración se estrechan alrededor de lo medido (`recalibrar_2gdl.py` los reescribe).

{% include tablas/2gdl_dr.md %}

## Lo que se midió en nuestro Aero (13 nov)

Una corrida de 254 s con la configuración de helicóptero: 3 V en el rotor trasero, 3 V en el frontal y oscilaciones libres del cabeceo. Con ella se ajustaron $$K_{sp}, D_p, \tau_c, \theta_0, g_0$$ y $$k_p$$:

| Hallazgo | Valor |
| --- | --- |
| Rigidez de cabeceo | 0.0074 N m/rad (periodo libre de unos 11 s). Quanser reporta 0.00744 para el helicóptero; en 1 GDL nuestro Aero tenía 0.0242 |
| Empuje del rotor frontal | 0.81 del de las mediciones públicas |
| Golpe del rotor trasero en el cabeceo | Al prender el trasero a 3 V la nariz sube 10° y se asienta en 2°: el par de reacción del arranque del rotor ($$k_p = 0.51$$) |
| Guiñada | Gira libre con la mano, pero **no se movió con 3 V en ningún rotor**: la fricción seca supera unos 0.0008 N m. Se sortea entre 0.0008 y 0.004 N m |

![Cabeceo medido contra el gemelo](../assets/img/2gdl_calibracion.png)

{% include tablas/2gdl_calibracion.md %}

## Calibración con el laboratorio

`python python/recalibrar_2gdl.py datos EXP_ident2dof_01.mat config/gemelo2_aero2.json` lee la corrida de identificación (cabeceo, guiñada, $$V_0$$, $$V_1$$), la parte en tramos de voltaje constante, detecta los tramos en que alguien movió el Aero con la mano (con los motores apagados la energía mecánica solo puede bajar; si sube, hubo una mano) y ajusta 11 parámetros a la vez simulando cada tramo desde su estado medido: $$K_{sp}, D_p, \tau_c, \theta_0, g_0, r_{inv}, g_1, D_y, \tau_{cy}, k_y, k_p$$.

Con datos sintéticos del mismo protocolo, generados con parámetros desconocidos para el ajuste, todos se recuperan con menos de 7 % de error:

{% include tablas/2gdl_ensayo_calibracion.md %}

## Mismo código en Python, MATLAB y el bloque

`matlab/gemelo2/` tiene el gemelo en MATLAB y `simular_2gdl('red_dqn_2gdl', 'seguimiento')` lo corre con **el mismo archivo que va dentro del bloque de Simulink**. `verificar_gemelo2` compara contra Python:

{% include tablas/2gdl_verificacion.md %}
