---
title: Modelo y gemelo digital
nav_order: 4
---

# Modelo y gemelo digital
{: .no_toc }

1. TOC
{:toc}

## Por qué un modelo propio

El enunciado permite usar el gemelo de Quanser o un modelo propio. Usamos uno propio, el mismo en Python y en MATLAB, porque entrena miles de episodios fuera del laboratorio y cada parámetro se puede ajustar con corridas del Aero.

Como helicóptero, el Aero tiene los dos ejes acoplados:

- El rotor frontal levanta la nariz y, con su par de reacción, también tuerce la guiñada.
- El rotor trasero gira la guiñada y, con su par de reacción, también empuja el cabeceo.
- Cuando la guiñada gira rápido, la fuerza centrífuga baja la nariz.

{: .nota }
Los parámetros de la guiñada se identificaron con corridas del 17 de noviembre, cuando los motores estaban volteados. Aun así, la red entrenada con este gemelo funcionó en el Aero bien armado ([resultados en el Aero real](experimentos2)).

## Ecuaciones

Estado $$x = [\theta,\ \dot\theta,\ \psi,\ \dot\psi,\ \omega_0,\ \omega_1]$$; entradas $$V_0$$ (rotor frontal) y $$V_1$$ (rotor trasero).

Rotores, con zona muerta $$\mathrm{dz}$$, empuje cuadrático (más débil en reversa) y par de reacción $$Q_i$$:

$$
J_{eq}\dot\omega_i = \frac{k_t}{R_m}\big(\mathrm{dz}(V_i) - k_m\omega_i\big) - k_v\omega_i - \rho k_q\,\omega_i\lvert\omega_i\rvert, \qquad F_i = \rho k_f g_i\,\omega_i\lvert\omega_i\rvert\ (\times r_{inv}\text{ en reversa}), \qquad Q_i = J_{eq}\dot\omega_i + \rho k_q\,\omega_i\lvert\omega_i\rvert
$$

Cabeceo:

$$
J_p\ddot\theta = D_t F_0 + k_p Q_1 - \big[D_p + k_a(\lvert\omega_0\rvert + \lvert\omega_1\rvert)\big]\dot\theta - K_{sp}\sin(\theta - \theta_0) - \tau_c\tanh(50\dot\theta) - J_c\sin\theta\cos\theta\,\dot\psi^2 - c_g\,\omega_0\dot\psi\sin\theta + \tau_{tope}
$$

Guiñada:

$$
\big(J_{y0} - J_c\sin^2\theta\big)\ddot\psi = \big(D_t F_1 + k_y Q_0\big)\cos\theta - \big[D_y + k_{ay}(\lvert\omega_0\rvert + \lvert\omega_1\rvert)\big]\dot\psi - \tau_{cy}\tanh(50\dot\psi) + 2J_c\sin\theta\cos\theta\,\dot\theta\dot\psi + c_g\,\omega_0\dot\theta\sin\theta
$$

$$\tau_{tope}$$ es un resorte-amortiguador que solo actúa cuando el cabeceo pasa de ±50°, donde el cuerpo choca. Además, el gemelo tiene retardo, fluctuación del empuje y encoders con la misma resolución que el Aero, y se integra con RK4 en pasos de 10 ms.

## Parámetros

{% include tablas/2gdl_parametros.md %}

## Identificación con el Aero

13 de noviembre: corrida de 254 s con 3 V en cada rotor y oscilaciones libres. Con ella se ajustaron rigidez, amortiguamiento, fricción y empuje del cabeceo. La guiñada no se movió con 3 V: su fricción seca es mayor que eso.

![Cabeceo medido contra el gemelo](../assets/img/2gdl_calibracion.png)

{% include tablas/2gdl_calibracion.md %}

17 de noviembre: la guiñada se identificó solo con los tramos en que se movía sin que nadie la tocara, con la inercia fija en el valor del manual. Error de 2.6° en ventanas de 1 s:

| Parámetro | Rango que explica los datos | Valor usado |
| --- | --- | --- |
| $$k_y$$ (rotor frontal sobre la guiñada) | −0.12 a 0 | −0.06 |
| $$g_1$$ (empuje del rotor trasero) | 0.64 a 0.72 | 0.68 |
| $$\tau_{cy}$$ (fricción seca) | 0.0017 a 0.0039 N m | 0.0028 N m |
| $$D_y$$ (amortiguamiento) | 0.015 a 0.024 N m s/rad | 0.019 N m s/rad |

Con este gemelo, un LQR+I agresivo a ±12 V tarda de 3 a 3.5 s en regresar 35° de guiñada y unos 2 s en regresar el cabeceo después de un empujón. Lo usamos como referencia de qué tan rápido se puede ir con ±12 V.

## Aleatorización de dominio

En cada episodio de entrenamiento la planta cambia dentro de estos rangos, para que la red no dependa de un solo juego de parámetros. Al principio usamos rangos muy anchos y la red se volvía tímida; después de identificar la guiñada los angostamos alrededor de lo medido.

{% include tablas/2gdl_dr.md %}

## Validación del código

El gemelo y el código del bloque de Simulink existen en Python y en MATLAB. Corrimos los dos con las mismas entradas y dan lo mismo, hasta el error de redondeo:

{% include tablas/2gdl_verificacion.md %}
