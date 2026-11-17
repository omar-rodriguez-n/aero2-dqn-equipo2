---
title: MDP y agente DQN de 2 GDL
nav_order: 4
---

# Un solo agente DQN para cabeceo y guiñada
{: .no_toc }

1. TOC
{:toc}

## Decisiones

| Decisión | Elección | Por qué |
| --- | --- | --- |
| Número de agentes | **Uno** que decide los dos voltajes | Los ejes están acoplados: el voltaje que sostiene el cabeceo tuerce la guiñada. Un solo agente ve los dos errores y aprende la compensación; dos agentes separados se estorban |
| Acciones | Incrementos de voltaje por rotor, 7 niveles cada uno: −2, −0.6, −0.15, 0, +0.15, +0.6, +2 V. Juntos son **7 × 7 = 49 acciones** | Como en 1 GDL: los incrementos dan voltajes finos con pocas acciones y evitan saltos. Los pasos grandes llevan rápido a la zona de trabajo y los chicos ajustan |
| Saturación | **±12 V** por rotor | Con 3 V la guiñada no se movió y la fricción puede llegar a 0.005 N m: con 8 V el rotor trasero apenas la vence (0.005 N m). Con 12 V sobra para la guiñada, y el frontal alcanza a compensar el golpe que el trasero le da al cabeceo (0.0052 N m a 12 V contra 0.0073 N m del frontal en reversa) |
| Periodo | 50 ms (20 Hz) | Igual que en 1 GDL y que el bloque de Simulink |
| Error de guiñada | Envuelto a (−180°, 180°] | La guiñada gira sin tope; el agente toma el camino corto y no hay discontinuidad cuando da la vuelta |

## Estado (9 entradas)

$$
o_k = \left[\frac{e_{\theta}}{30°},\ \frac{\hat{\dot\theta}}{1\ \text{rad/s}},\ \frac{\theta_{ref}}{30°},\ \frac{e_{\psi}}{60°},\ \frac{\hat{\dot\psi}}{2\ \text{rad/s}},\ \frac{V_{0,k-1}}{24},\ \frac{V_{1,k-1}}{24},\ \frac{z_\theta}{0.25},\ \frac{z_\psi}{0.5}\right]
$$

- $$e_\theta = \theta_{ref} - \theta$$ y $$e_\psi = \mathrm{envolver}(\psi_{ref} - \psi)$$.
- $$\theta_{ref}$$ entra porque el voltaje que sostiene el cabeceo depende del ángulo (gravedad). La guiñada no tiene gravedad, así que $$\psi_{ref}$$ no hace falta.
- $$z_\theta$$ y $$z_\psi$$ son las integrales del error, saturadas en ±3 veces su escala. En 1 GDL la integral fue lo que quitó el error estacionario de 1° a 3°; aquí hay dos ejes con ganancia incierta.
- Los voltajes anteriores entran porque las acciones son incrementos y porque el par de reacción de un rotor depende de su voltaje.

## Recompensa

$$
r_k = \tfrac12 e^{-(e_\theta/3°)^2} + \tfrac12 e^{-(e_\psi/4°)^2} - 0.5\cdot\tfrac12\left(\frac{\lvert e_\theta\rvert}{30°} + \frac{\lvert e_\psi\rvert}{60°}\right) - 0.05\cdot\tfrac12\left(\hat{\dot\theta}^2 + \left(\frac{\hat{\dot\psi}}{2}\right)^2\right) - 0.5\cdot\tfrac12\left(\left(\frac{\Delta V_0}{24}\right)^2 + \left(\frac{\Delta V_1}{24}\right)^2\right)
$$

Es la misma forma que funcionó en 1 GDL, repartida entre los dos ejes: dos campanas para la precisión, un término lineal que empuja a acercarse desde lejos, uno que pide amortiguar y uno que castiga los cambios bruscos de voltaje. Si el cabeceo pasa de 40° el episodio termina con −200.

## Episodios

- 30 s (600 pasos). Referencias de cabeceo entre −20° y 20° que cambian cada 4 a 8 s; referencias de guiñada entre −60° y 60° que cambian cada 5 a 10 s, en momentos distintos.
- Ángulo inicial aleatorio (±15° de cabeceo, ±30° de guiñada) y voltajes iniciales cerca del equilibrio.
- En la mitad de los episodios hay un par de perturbación de hasta 0.004 N m en cada eje, de 1 a 7 s.
- Cada episodio usa una planta sorteada del rango de aleatorización ([gemelo de 2 GDL](gemelo2#aleatorización-de-dominio)).

## Red y entrenamiento

| Hiperparámetro | Valor |
| --- | --- |
| Red | 9 → 128 → 128 → 49, ReLU (23 345 parámetros). Parte de los pesos de la red de ±8 V |
| Algoritmo | DQN doble con red objetivo suave (τ = 0.001 por paso) y promedio de Polyak de los pesos |
| Episodios | 2000 por semilla; 25 % arrancan como arranca el control en el Aero, justo después de la detección del signo |
| Exploración ε | De 1 a 0.03, multiplicando por (1 − 10⁻⁵) en cada paso |
| Tasa de aprendizaje | Adam, de 5×10⁻⁴ a 10⁻⁴ |
| γ | 0.99 |
| Memoria | 200 000 transiciones, lotes de 64, empieza tras 2000 |
| Selección | Cada 25 episodios se corre **el bloque completo** (detección del signo y modo 1, 82 s) con la red y con su promedio de Polyak, en 8 casos: la planta nominal con el encoder de guiñada en los dos sentidos y 6 plantas sorteadas; se guarda la de menor costo. Entre semillas se elige con 90 plantas sorteadas y 32 esquinas del rango |

$$J = \mathrm{IAE}_\theta + \tfrac13\mathrm{IAE}_\psi + 20\,e_{ss,\theta}^{max} + 10\,e_{ss,\psi}^{max}$$ (en grados). La guiñada pesa un tercio porque sus escalones son tres veces más grandes.

![Entrenamiento](../assets/img/2gdl_entrenamiento.png)

La semilla 1 tuvo el costo de validación más bajo, pero en la prueba de selección tuvo 3 paros de cabeceo en 60 plantas sorteadas. La semilla 2 tuvo 1 paro en 90 plantas y ninguno en las 32 esquinas del rango (fricción, eficiencia del rotor trasero, acoplamiento, rigidez y empuje en sus extremos, con el encoder en los dos sentidos), así que es la que se entrega.

{% include tablas/2gdl_agente.md %}

## Ajustes que hicieron falta

| Problema | Qué se vio | Cambio |
| --- | --- | --- |
| Episodios de 3 s | Con acciones al azar y saturación de 18 V, el voltaje deambulaba y la guiñada se iba a girar o el cabeceo pasaba de 40°: el 80 % de los episodios terminaba por la guiñada | Saturación de ±12 V, pasos de voltaje más chicos y error de guiñada envuelto sin terminar el episodio. Los episodios al azar pasaron de 144 a 416 pasos en promedio y el agente empezó a aprender |
| Planta más floja de lo previsto | En el Aero real el periodo libre del cabeceo como helicóptero fue de 10.4 s (6.15 s en 1 GDL) y la guiñada no se movió con 3 V en un solo rotor. El primer agente se había entrenado con una rigidez tres veces mayor | Rigidez y fricción de guiñada medidas en el gemelo, saturación de ±8 V y reentrenamiento |
| Fricción de guiñada mayor que el empuje a 8 V | Con 3 V en el rotor trasero (0.0007 N m) la guiñada no se movió; la literatura da hasta 0.005 N m | Saturación de ±12 V y fricción sorteada entre 0.0008 y 0.005 N m |
| Lo que no se pudo medir de la guiñada | Ni el sentido del encoder, ni hacia dónde empuja el rotor trasero con V1 > 0, ni si ese es el sentido eficiente de su hélice | El bloque detecta el signo solo; el entrenamiento sortea la eficiencia del rotor trasero en cada sentido (`rinv1` de 0.5 a 1.5) y arranca 25 % de los episodios en el estado en que el bloque entrega el control después de detectar el signo |
| Entrenar desde cero con todo eso | Con ±12 V y los rangos nuevos, 750 episodios desde cero no aprendieron: la red de 8 V ya no servía si el acoplamiento cambiaba de signo | El signo del acoplamiento se fijó con la identificación de Quanser (ver gemelo) y la red de ±12 V se entrenó partiendo de la de ±8 V, con ε inicial de 0.25 |
