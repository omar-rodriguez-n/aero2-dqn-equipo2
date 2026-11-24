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

{: .importante }
El gemelo final (`config/gemelo2_aero2.json`) se identificó con las corridas del 17 de noviembre. El 24 nov el equipo encontró que **los motores del Aero estaban volteados desde el 17 nov**, así que la guiñada y el acoplamiento entre rotores de este gemelo corresponden a un Aero mal armado. Aun así, la red entrenada con él sostuvo [0 0] en el Aero bien armado ([resultados en el Aero real](experimentos2)). Para seguir mejorando hay que volver a identificar con los motores en su lugar.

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
J_p\ddot\theta = D_t F_0 + k_p Q_1 + \tau_{d,\theta} - \big[D_p + k_a(\lvert\omega_0\rvert + \lvert\omega_1\rvert)\big]\dot\theta - K_{sp}\sin(\theta - \theta_0) - \tau_c\tanh(50\dot\theta) - J_c\sin\theta\cos\theta\,\dot\psi^2 - c_g\,\omega_0\dot\psi\sin\theta + \tau_{tope}
$$

**Guiñada**:

$$
\big(J_{y0} - J_c\sin^2\theta\big)\ddot\psi = \big(D_t F_1 + k_y Q_0\big)\cos\theta + \tau_{d,\psi} - \big[D_y + k_{ay}(\lvert\omega_0\rvert + \lvert\omega_1\rvert)\big]\dot\psi - \tau_{cy}\tanh(50\dot\psi) + 2J_c\sin\theta\cos\theta\,\dot\theta\dot\psi + c_g\,\omega_0\dot\theta\sin\theta
$$

**Topes mecánicos del cabeceo.** El cuerpo del Aero choca en unos ±50°. Al pasar el tope, el gemelo aplica un resorte-amortiguador que solo empuja el cuerpo de regreso a la zona libre (nunca lo jala hacia el tope):

$$
\tau_{tope} = \begin{cases} -k_{tope}\,\delta - c_{tope}\,\dot\theta & \text{si empuja de regreso} \\ 0 & \text{si no} \end{cases}, \qquad \delta = \text{lo que } \theta \text{ se metió en el tope}
$$

con $$k_{tope} = 20$$ N m/rad y $$c_{tope} = 0.45$$ N m s/rad, ajustados a los rebotes reales que se vieron en +49.5°, +52.5° y −50° (restitución de ~0.3). Antes de los topes, un empujón fuerte en el gemelo hacía que el cabeceo diera la vuelta completa atravesando el cuerpo.

Los términos con $$J_c$$ salen del lagrangiano: los dos conjuntos de rotor están a $$D_t$$ del pivote, así que la inercia de guiñada baja cuando la nariz se inclina, y eso produce la fuerza centrífuga en el cabeceo y el término de Coriolis en la guiñada.

Encima de la dinámica: retardo de hasta 40 ms, fluctuación aleatoria del empuje, encoders de 2880 (cabeceo) y 4096 (guiñada) cuentas por vuelta con una cuenta de ruido, y velocidad estimada por diferencias, igual que en el bloque de Simulink. Integración con RK4 en 5 subpasos de 10 ms.

## De dónde salen los números

{% include tablas/2gdl_parametros.md %}

Los acoplamientos $$k_p$$ y $$k_y$$ se escalaron para reproducir los cocientes de la identificación lineal de Quanser para el helicóptero ($$K_{py}/K_{yy} = 0.22$$ y $$K_{yp}/K_{pp} = -0.99$$, archivo `aero2_parameters_id.m` del repositorio oficial). Los valores de Quanser están en V, así que no se usan directo: el gemelo trabaja con empuje cuadrático, que es lo que se midió.

## Lo que no se pudo medir y cómo se cubre

| Incógnita | Cómo se resolvió |
| --- | --- |
| Sentido del encoder de guiñada y hacia dónde empuja el rotor trasero con V1 > 0 | En el Aero del laboratorio, V1 > 0 hace crecer la guiñada que mide el encoder: `signo_guinada = 1` en el bloque. En el gemelo, la guiñada positiva es **siempre** hacia donde empuja V1 > 0. El bloque todavía puede detectar el signo solo si se pone `signo_guinada = 0` |
| Acoplamiento del rotor frontal sobre la guiñada ($$k_y$$) | Al principio se tomó de la identificación de Quanser ($$k_y < 0$$, de −1.7 a −0.6). La identificación del 17 nov con tramos limpios dio un efecto casi nulo, de −0.12 a 0; se sortea entre −0.4 y 0.3 |
| Si V1 > 0 es el sentido eficiente de la hélice trasera | Identificado el 17 nov: el empuje en reversa del rotor trasero es 0.79 del de adelante (se sortea entre 0.65 y 0.95) |
| Fricción seca de la guiñada | Identificada el 17 nov entre 0.0017 y 0.0039 N m; se sortea entre 0.0015 y 0.0045 |

## Aleatorización de dominio

Cada episodio usa una planta distinta. Con rangos muy anchos la red se volvía tímida (un compromiso entre plantas muy distintas), así que después de identificar la guiñada se estrecharon alrededor de lo medido. Además se descartan las plantas que no son físicamente posibles: inercia de guiñada que se vuelve negativa al inclinar la nariz, o pares de reacción entre los rotores que se alimentan solos.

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

El método se puede probar con datos sintéticos del mismo protocolo (`python python/recalibrar_2gdl.py ensayo`). Con una sola corrida de escalones, el cabeceo y la fricción de la guiñada se recuperan bien, pero el empuje del rotor trasero, su eficiencia en reversa y el acoplamiento del rotor frontal se compensan entre sí: varias combinaciones explican igual de bien los datos. Por eso la guiñada se volvió a identificar después con tramos limpios (abajo).

## Guiñada identificada (17 nov)

La primera calibración mezclaba tramos en que la guiñada se movía sola con tramos en que estaba atorada o la movía una mano, y daba dos explicaciones igual de buenas (acoplamiento fuerte con rotor trasero fuerte, o acoplamiento casi nulo con rotor trasero débil). Para separarlas se usaron **solo los tramos en que la guiñada se mueve sin manos** de EXP2_dqn_final_01 y EXP2_manual_dqn_01, con la inercia fija en el valor del manual (0.0238 kg m²), simulando ventanas de 1 s desde el estado medido:

| Parámetro | Rango que explica los datos | Nominal |
| --- | --- | --- |
| $$k_y$$ | −0.12 a 0 | −0.06 |
| $$g_1$$ | 0.64 a 0.72 | 0.68 |
| `rinv1` | — | 0.79 |
| $$\tau_{cy}$$ | 0.0017 a 0.0039 N m | 0.0028 N m |
| $$D_y$$ | 0.015 a 0.024 N m s/rad | 0.019 N m s/rad |

El error quedó en 2.6° en ventanas de 1 s. Con este gemelo, un LQR+I agresivo a ±12 V tarda de 3 a 3.5 s en regresar 35° de guiñada y unos 2 s en regresar el cabeceo después de un empujón: son los límites físicos contra los que se compara la red (`python/analisis/benchmark_ident.py`).

## Mismo código en Python, MATLAB y el bloque

`matlab/gemelo2/` tiene el gemelo en MATLAB y `simular_2gdl('red_dqn_2gdl', 'seguimiento')` lo corre con **el mismo archivo que va dentro del bloque de Simulink**. `verificar_gemelo2` compara contra Python:

{% include tablas/2gdl_verificacion.md %}
