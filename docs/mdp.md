---
title: Formulación del MDP
nav_order: 5
parent: "Etapa 1: cabeceo (1 GDL)"
---

# Formulación del problema como MDP
{: .no_toc }

1. TOC
{:toc}

## Resumen

| Elemento | Elección | Archivo |
| --- | --- | --- |
| Estado (observación) | $$s_k = \left[\dfrac{e_k}{30°},\ \dfrac{\hat{\dot\theta}_k}{1\ \text{rad/s}},\ \dfrac{\theta_{ref,k}}{30°},\ \dfrac{u_{k-1}}{24\ \text{V}}\right]^T$$ | `observacion_dqn.m` |
| Acción | Incremento de voltaje $$\Delta u_k \in \{-4, -1.5, -0.5, -0.1, 0, 0.1, 0.5, 1.5, 4\}$$ V, con $$u_k = \operatorname{sat}(u_{k-1} + \Delta u_k)$$ | `config_entrenamiento.m` |
| Recompensa | Gaussiana del error menos penalizaciones de error, velocidad y cambio de voltaje | `recompensa_dqn.m` |
| Terminación | $$\lvert\theta\rvert > 50°$$ con penalización de 200; el límite de 400 pasos es truncamiento, no terminal | `aero2_step.m` |
| Periodo | $$T_s = 0.05$$ s, episodios de 20 s (400 pasos) | `config_entrenamiento.m` |

## Estado

Es el estado sugerido por el enunciado, $$[e_k, \dot\theta_k, \theta_{ref,k}]$$, más el voltaje anterior. Ese cuarto elemento es **obligatorio** con acciones incrementales: la acción modifica $$u_{k-1}$$, así que sin él el proceso deja de ser markoviano (el agente no sabría desde qué voltaje está sumando).

- $$e_k = \theta_{ref,k} - \theta_k$$ es la variable que se quiere llevar a cero; $$\theta_{ref,k}$$ le dice al agente cuánto par restaurador $$K_{sp}\sin\theta$$ tiene que vencer.
- $$\hat{\dot\theta}_k$$ es la diferencia hacia atrás del ángulo cuantizado, igual que en la planta real.
- Todas las entradas se normalizan a un orden de 1 para que la red no tenga que aprender escalas muy distintas.

{: .importante }
Los agentes entrenados con el [gemelo digital](gemelo#cambio-en-el-mdp-observación-con-integral) usan una quinta observación, la integral del error $$z_k$$. Con cuatro observaciones el agente no puede amortiguar e integrar a la vez, y con una planta de ganancia incierta queda un error estacionario de 1° a 3°.

## Acciones: incrementales en lugar de absolutas

El enunciado sugiere un conjunto discreto de voltajes absolutos y, para el error estacionario, dos opciones: integral del error en el estado o acciones incrementales. Se eligieron **acciones incrementales** por tres razones:

1. **Acción integral implícita.** $$u_k = u_{k-1} + \Delta u_k$$ es un integrador: en estado estacionario la mejor acción es $$\Delta u = 0$$, y eso solo ocurre cuando el error es nulo. Rechaza perturbaciones constantes y errores de modelo sin que el agente tenga que "adivinar" el voltaje de sostén.
2. **Resolución fina con pocas acciones.** Con 9 acciones se tiene resolución de 0.1 V (≈ 0.17° de ángulo estático) y también saltos de 4 V para transitorios rápidos (80 V/s). Para la misma resolución con voltajes absolutos harían falta 481 niveles.
3. **Voltaje suave.** La señal $$u$$ no puede brincar de −24 a +24 V entre muestras, así que hay menos castañeteo en los motores.

Las notas del curso (sección 4.14.1) llegan a la misma conclusión para el péndulo: la granularidad del espacio de acción decide si el control es suave o tipo bang-bang.

## Recompensa

$$
r_k = \underbrace{\exp\!\left(-\frac{e_k^2}{\sigma^2}\right)}_{\text{precisión}} \;-\; \underbrace{0.5\left\lvert\frac{e_k}{30°}\right\rvert}_{\text{acercarse}} \;-\; \underbrace{0.05\left(\frac{\hat{\dot\theta}_k}{1\ \text{rad/s}}\right)^2}_{\text{amortiguar}} \;-\; \underbrace{0.05\left(\frac{\Delta u_k}{24\ \text{V}}\right)^2}_{\text{esfuerzo}}, \qquad \sigma = 3°
$$

- **Término gaussiano**: vale 1 con error nulo y casi 0 a partir de unos 6°. Da una señal fuerte justo donde se decide el error estacionario, que es donde una penalización cuadrática casi no distingue entre 0.5° y 0°.
- **Término absoluto**: da gradiente lejos de la referencia, donde la gaussiana es plana.
- **Velocidad**: inyecta amortiguamiento en una planta con $$\zeta = 0.12$$.
- **Esfuerzo**: se penaliza el cambio de voltaje y no el voltaje. Penalizar $$u^2$$ haría que el óptimo aceptara un error estacionario a cambio de menos voltaje, porque sostener 30° *requiere* 17 V.
- **Terminación**: −200 si $$\lvert\theta\rvert > 50°$$. Como la recompensa por paso puede ser positiva, el agente no tiene incentivo para terminar el episodio a propósito.

## Periodo de muestreo

$$T_s = 0.05$$ s porque:

- Con el Cuadro 3 la planta tiene $$\omega_n = 1.31$$ rad/s (periodo de 4.8 s); según Quanser, el Aero 2 tiene ~0.94 rad/s (6.7 s). Se busca un lazo cerrado de ~2 rad/s: son unas 60 muestras por periodo de lazo cerrado en ambos casos.
- La constante del rotor esperada es de 0.1–0.2 s (en el ensayo, 0.12 s), es decir, 2–4 muestras: el agente alcanza a ver la dinámica del actuador.
- Con $$\gamma = 0.99$$ el horizonte efectivo es $$1/(1-\gamma) = 100$$ pasos = 5 s, comparable al tiempo de establecimiento. Un $$T_s$$ más chico obligaría a subir $$\gamma$$ y haría más difícil la asignación de crédito.
- La cuantización del encoder (0.125°) produce un ruido de velocidad de $$q/T_s = 2.5$$ °/s; con $$T_s$$ más chico ese ruido crece.

## Episodios

Cada episodio dura 20 s y empieza en un ángulo uniforme en ±30° y un voltaje inicial uniforme en ±0.6·24 V (para que el agente vea estados con voltajes "equivocados"). La referencia cambia a un valor uniforme en ±30° cada 4–8 s. Con probabilidad 0.5 aparece un par de perturbación de hasta ±4 mN m durante 1–8 s. Con aleatorización de dominio, además, cada episodio usa una planta distinta ([Agente](agente#aleatorización-de-dominio)).

## Estudio preliminar con el prototipo

Antes de escribir el código de MATLAB, el MDP se probó con un prototipo en Python/NumPy (`prototipo/`) que implementa **el mismo modelo, el mismo entorno y un DQN equivalente** (doble DQN, red 64-64, Adam, actualización suave de la red objetivo). El código de MATLAB reproduce al prototipo exactamente: con los mismos pesos, ambos dan el mismo IAE hasta el tercer decimal (100.247 deg s en el escenario de seguimiento).

{: .prototipo }
Las cifras de esta sección son del prototipo sobre el modelo del Cuadro 3. Sirven para justificar el diseño; los resultados del proyecto salen de la corrida en MATLAB (`estudio_comparativo.m`) y de la planta real.

![Curvas de aprendizaje del prototipo](../assets/img/proto_curvas.png)

### Variantes de acción y recompensa

Las cinco variantes del prototipo se evaluaron con el código de MATLAB sobre el escenario de seguimiento (escalones de 10°, 25°, −15°, −30° y 0°). En el prototipo, las variantes con voltajes absolutos usan la recompensa absoluta; el [estudio comparativo del proyecto](agente#estudio-comparativo-en-matlab) agrega las combinaciones que faltaban (voltajes absolutos con la recompensa gaussiana) para separar el efecto de las acciones del de la recompensa.

{% include tablas/proto_variantes.md %}

![Respuesta de las variantes](../assets/img/proto_variantes.png)

### Todas las corridas del prototipo

{% include tablas/proto_corridas.md %}

### Lo que se aprendió

1. **La recompensa cuadrática no sirve para precisión.** Con la forma del enunciado ($$-q e^2 - \dots$$) el agente se queda a ~10° de la referencia: cerca del objetivo la penalización es tan pequeña comparada con los transitorios que la red no la distingue. El término gaussiano la resuelve.
2. **Las acciones absolutas dejan error estacionario** de 1.4° (escalón de voltaje de 2.4 V ≈ 4° de ángulo) y castañetean entre niveles: variación total del voltaje de 6350 V en 40 s, contra 778 V con acciones incrementales. Agregar la integral del error al estado no lo arregló en el mismo presupuesto de entrenamiento. Las incrementales bajan el error a 0.2°.
3. **Elegir el punto de control por validación es indispensable.** Con la misma configuración, una semilla terminó con un agente que fallaba en −30° (IAE 368). Ahora cada 25 episodios se guarda el agente, se evalúa sin exploración en un escenario de validación que cubre ±30° y se elige el de menor $$\text{IAE} + 20\,e_{ss,max}$$. Con esa regla, dos semillas distintas quedaron en IAE 100 y 105.
4. **Red objetivo**: la actualización suave ($$\tau = 10^{-3}$$ por paso, opción por defecto de MATLAB) superó a la copia dura cada 1000 pasos del Algoritmo 1 (IAE 100 contra 144).
5. **Brecha simulación-realidad**: en la *planta alterna* (zona muerta de 1 V, rotor 15 % más débil en reversa, curvatura 0.3, $$\tau_m$$ = 0.15 s) el agente nominal sube a IAE 160–167 y su error estacionario a ~1°; con aleatorización de dominio queda en IAE 135 y 0.57°. El controlador por variables de estado (RE+I) casi no se degrada (IAE 85.6 → 96.5) porque su integrador no depende de haber visto esas no linealidades.

{: .nota }
**Qué confirmó el proyecto** ([estudio comparativo](agente#estudio-comparativo-en-matlab), corrida del 5 de noviembre): (1) la recompensa sigue siendo lo que más pesa; (3) sin selección por validación habrían quedado agentes que se salen de ±50° incluso después del episodio 400; (5) la brecha con la planta alterna se repite (IAE 93.5 → 150.1 contra 85.6 → 96.5 del RE+I). Lo que **cambió** es (2): con la recompensa gaussiana, los voltajes absolutos logran el menor IAE (80–87) y poco error estacionario, porque el agente aprende a conmutar entre niveles; el costo es una variación total del voltaje 3 a 6 veces mayor. La razón para quedarse con acciones incrementales ya no es la precisión sino el esfuerzo de control.
