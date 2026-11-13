---
title: Controlador de referencia
nav_order: 7
parent: "Etapa 1: cabeceo (1 GDL)"
---

# Controlador de referencia: retroalimentación de estados con acción integral (RE+I)

El enunciado pide comparar contra un controlador clásico o moderno y sugiere usar lo de Control Avanzado. Se eligió una **retroalimentación de estados con integrador diseñada por reubicación de autovalores**, porque es justo el método con el que las conclusiones deben contrastar al DQN.

## Diseño

Se linealiza el modelo en $$\theta = 0$$ (ecuación 7 del enunciado) y se aumenta con la integral del error $$z = \int (\theta_{ref} - \theta)\,dt$$:

$$
\dot x_a = \begin{bmatrix} 0 & 1 & 0 \\ -a_0 & -a_1 & 0 \\ -1 & 0 & 0 \end{bmatrix} x_a + \begin{bmatrix} 0 \\ b \\ 0 \end{bmatrix} u, \qquad x_a = \begin{bmatrix}\theta \\ \dot\theta \\ z\end{bmatrix}, \quad a_0 = \frac{K_{sp}}{J_p},\ a_1 = \frac{D_p}{J_p},\ b = \frac{K_+ + K_-}{2J_p}
$$

El sistema se discretiza con retención de orden cero a $$T_s = 0.05$$ s (el mismo periodo que el agente) y la ganancia se obtiene con la fórmula de Ackermann para que los autovalores de $$A_d - B_dK$$ queden en $$z_i = e^{s_i T_s}$$, con

$$
s_{1,2,3} = \{-2,\ -2 \pm 1.2j\}\ \text{rad/s}
$$

La ley de control es

$$
u_k = \operatorname{sat}_{\pm V_{sat}}\!\Big(-K_1(\theta_k - \theta_{ref,k}) - K_2\hat{\dot\theta}_k - K_3 z_k\Big)
$$

con integración condicional como antiwindup: el integrador se congela si el actuador está saturado y la integración empujaría todavía más hacia la saturación. Con el Cuadro 3, $$K = [203.3,\ 102.6,\ -188.2]$$.

Los polos se escogieron en el prototipo, comparando cinco juegos (entre −1.2 y −3 rad/s): polos más rápidos bajan el IAE nominal pero saturan más y se degradan más en la planta con no linealidades. Con −2 rad/s el IAE nominal es 85.6 y en la planta alterna 96.5.

## Comparación justa

El RE+I y el DQN usan **las mismas condiciones**:

- el mismo periodo de 50 ms y la misma saturación;
- el mismo ángulo cuantizado y el mismo estimador de velocidad (diferencia hacia atrás);
- en QUARC, ambos son bloques MATLAB Function dentro del mismo modelo (`ctrl_rei_bloque.m` y `ctrl_dqn_bloque.m`) y se elige uno con `sel_ctrl`.

Si el equipo ya tiene ganancias de Control Avanzado para el Aero 2, basta con poner su vector $$K$$ en `rei_blq.K` en `preparar_despliegue.m`; el resto de la comparación no cambia.

## Lo que se espera de la comparación

El prototipo anticipa que el RE+I gana en precisión (error estacionario de 0.03° contra 0.2°) y en IAE (85.6 contra ~100), mientras que el DQN mueve el voltaje con menos castañeteo (variación total de 780 V contra 1400 V en el escenario de seguimiento): la ganancia derivativa de 103 V·s/rad amplifica el ruido de cuantización de la velocidad, y el DQN solo puede cambiar el voltaje en saltos acotados. El reporte final debe confirmar o corregir esto con los datos de MATLAB y de la planta real.
