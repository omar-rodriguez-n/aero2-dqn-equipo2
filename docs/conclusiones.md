---
title: Conclusiones
nav_order: 8
---

# Conclusiones
{: .no_toc }

1. TOC
{:toc}

## Etapa 2: cabeceo y guiñada (2 GDL)

### Qué se logró

En el Aero 2 real, armado como helicóptero, **un solo agente DQN controla los dos ejes a la vez**. Con referencia [0° 0°] la red final r17 se quedó dentro de ±1° en cabeceo y guiñada, sin paros, en las dos corridas finales. Después de un empujón de −11° en cabeceo y −10° en guiñada al mismo tiempo, el cabeceo cruzó 0 en unos 2 s y quedó en ±1° en unos 4 s; la guiñada regresó a −2.3° en unos 2 s, pero se quedó entre −3° y −4° ([resultados en el Aero real](experimentos2)). El bloque que corrió en el laboratorio es idéntico al bit al que se probó en simulación: las cuentas grabadas, pasadas por la copia de Python, dan exactamente los voltajes que se mandaron.

### DQN contra LQR+I

En el gemelo, con el mismo bloque, la misma saturación y las mismas perturbaciones ([resultados de 2 GDL](resultados2)):

| | DQN r17 | LQR+I |
| --- | --- | --- |
| Cabeceo tras un empujón o tras soltarlo | 3.7 a 4.1 s | 5.6 a 6.0 s |
| Guiñada tras un empujón o tras soltarla | 4.0 a 4.2 s | 3.6 a 3.7 s |
| Error quieto θ / ψ | 0.40° / 0.53° | 0.98° / 0.01° |
| Paros en 30 plantas que ninguno vio | 0 | 6 |
| Cambio del IAE con ±2 % (medio / máximo) | 5.0 % / 13 % | 0.7 % / 1.9 % |
| Perturbaciones de voltaje (modo 2), IAE θ / ψ | 301 / 167 ° s | 107 / 117 ° s |

La red es mejor justo en lo que se le entrenó: regresar el cabeceo rápido después de una perturbación, usando los ±12 V completos sin castañetear, y no perder el control cuando la planta cambia mucho. El LQR+I es mejor en lo que da su estructura: su integrador sin fuga lleva la guiñada a 0 exacto, rechaza mejor una perturbación constante de voltaje y es mucho menos sensible a cambios pequeños de la planta. En la guiñada, los dos están cerca del límite físico de ±12 V (3 a 3.5 s para 35°).

### Efecto de las variaciones de ±2 %

Con ±2 % en $$J_p, K_{sp}, D_p, J_{y0}, D_y, g_0$$ y $$g_1$$ (54 casos), **ninguno de los dos controladores pierde el control**. El IAE del DQN en los cambios de referencia cambia entre −13 % y +12 % y la suma de sus tiempos de regreso con manos entre −5.5 y +3.1 s; los del LQR+I cambian menos de 2 % y de 0.4 s. Como en la etapa 1, la red es más sensible porque es una función discontinua (un $$\arg\max$$ sobre 49 acciones): un cambio pequeño en la planta hace que tome otra acción en algún instante y la trayectoria se separa, aunque el resultado final (regresar a [0 0]) se mantiene.

### Brecha simulación-realidad

1. **El armado físico fue la brecha más grande.** Del 17 al 24 de noviembre los motores estuvieron volteados. Con ellos, la red r17 dejó oscilar el cabeceo de −13° a +5°; con los motores en su lugar, la misma red se quedó en ±1°. Como el gemelo se identificó con el Aero mal armado, su guiñada y su acoplamiento entre rotores no son los del Aero bien armado. La lección: revisar el armado contra el manual y con una prueba de signos antes de identificar, y repetirla al inicio de cada sesión.
2. **Separar el código de la planta.** Repetir las cuentas grabadas en la copia de Python del bloque mostró en minutos que el código y el modelo de Simulink estaban bien, y que el problema estaba en la planta. Sin esa prueba, la sospecha natural habría sido la red.
3. **La identificación importa más que la aleatorización.** Con rangos de aleatorización anchos la red se volvía tímida, porque sin memoria solo puede aprender un compromiso entre plantas muy distintas. Identificar la guiñada con tramos limpios y estrechar los rangos alrededor de lo medido fue lo que hizo que la red regresara rápido.
4. **Lo que el gemelo no tenía.** Los topes mecánicos del cabeceo (sin ellos, el gemelo dejaba que el Aero se atravesara), la fricción seca de la guiñada que deja un residuo de unos grados, y el hecho de que los dos rotores pueden trabajar uno contra otro con muchas combinaciones de voltaje que dejan quieto al Aero.
5. **Probar como se corre en el laboratorio.** Redes que en el gemelo regresaban rápido oscilaban al arrancar desde el reposo con el signo de la guiñada fijo, que es como se arranca en el laboratorio. Desde entonces toda la validación se hace así.

### Qué falta para mejorar

- Volver a identificar el gemelo con los motores bien armados (escalones de ±4 V en cada motor) y comprobar que reproduzca en lazo cerrado las corridas reales del 24 nov.
- Quitar el residuo de guiñada después de un empujón: antiwindup en el bloque o reentrenar con el gemelo nuevo.
- Correr el LQR+I en el Aero real para tener la comparación también en la planta.

## Etapa 1: cabeceo (1 GDL)

{: .nota }
Estas conclusiones se apoyan en la corrida del 5 de noviembre sobre el modelo del **Cuadro 3** ([Simulación](resultados-simulacion), [Robustez](robustez), [estudio comparativo](agente#estudio-comparativo-en-matlab)).

### Efecto de las variaciones de ±2 %

Con variaciones de ±2 % en $$J_p, D_p, K_{sp}, K_p$$ y $$V_{max}$$ los tres controladores siguen funcionando: en el peor de 232 casos el IAE del DQN nominal sube 4.9 % (93.5 → 98.0 deg·s) y su error estacionario máximo pasa de 0.39° a 0.51°; el del RE+I sube 1.9 % y su error queda en 0.06°. Ningún caso perdió el control.

El DQN es entre 2.5 y 3 veces más sensible que el RE+I por la forma de su política: es una función no lineal y discontinua (un $$\arg\max$$ sobre 9 acciones) aprendida sobre **una** planta. Un cambio pequeño en la planta mueve la trayectoria y el agente cruza fronteras de decisión en otros instantes, por eso su sensibilidad ni siquiera es monótona: con $$D_p$$ −2 % y +2 % el IAE del DQN nominal **baja** en ambos casos, mientras que en el RE+I los dos sentidos tienen efectos opuestos y pequeños, como en cualquier lazo lineal. Lo que no cambia es el estado estacionario, porque las acciones incrementales dan acción integral: el agente sigue subiendo o bajando el voltaje mientras haya error, sea $$K_p$$ 2 % mayor o menor.

El barrido de magnitud muestra dónde se pierde ese comportamiento. Hasta ±10 % el IAE medio de los tres casi no cambia y el peor error estacionario del RE+I sigue en 0.06°, mientras el del DQN nominal llega a 0.84°. Con ±20 % el peor IAE del DQN sube 37 % y el del RE+I 23 %. Con ±30 % los tres terminan con ~7° de error en la referencia de −30°, pero eso ya es un límite de la planta: sostener ese ángulo pide hasta ~32 V cuando solo hay 24. Ningún controlador perdió el control hasta ±30 %.

### Brecha simulación-realidad

En una planta con no linealidades que el agente no vio (zona muerta de 1 V, rotor 15 % más débil en reversa, curvatura, $$\tau_m = 0.15$$ s), el agente nominal pasa de IAE 93.5 a 150.1 y su error estacionario de 0.17° a 0.56°, y oscila con el voltaje entre saturaciones en el escalón a −15°; el RE+I solo pasa de 85.6 a 96.5. La razón es que el RE+I corrige el error con un integrador que no depende de conocer la planta, mientras el DQN aprendió **cuánto** voltaje poner en cada situación, y ese "cuánto" depende de la planta en la que entrenó.

La latencia también abre la brecha: un retardo de una muestra (50 ms) sube el IAE del agente nominal de 93.5 a 100.0 (+7 %), el del agente con aleatorización (que entrenó con retardos aleatorios) de 106.5 a 110.8 (+4 %) y el del RE+I de 85.6 a 88.4 (+3 %) ([Implementación](implementacion#rate-transition-sin-retardo)). Lo detectó la prueba en Simulink, donde un bloque *Rate Transition* con transferencia determinista agregaba justo ese retardo; con la configuración por defecto, el mismo retardo habría llegado a la planta real.

En el Aero real, la red de 24 V controló el cabeceo sin reentrenar y sin paros ([resultados de la etapa 1](resultados-experimentales)). Esa prueba fue la base para pasar a 2 GDL.

### Cómo se recupera el desempeño

#### Formulación de la recompensa

Fue la decisión con más efecto. Con acciones incrementales, la recompensa cuadrática del enunciado termina en IAE de 146–155 deg·s, error estacionario de 1.3–1.4° y sobrepasos de 34–39 %; una penalización absoluta, en IAE 133–157 y hasta 3.5° de error; el término gaussiano de $$\sigma = 3°$$, en IAE 93.5–103 y 0.2–0.4°. Con voltajes absolutos el efecto es el mismo (IAE 109–119 con la absoluta, 80–87 con la gaussiana). La recompensa no solo dice qué es bueno: define dónde la señal de aprendizaje es fuerte. Una penalización cuadrática es casi plana cerca del objetivo, justo donde se decide la precisión; la gaussiana concentra la recompensa en los últimos grados.

#### Discretización de las acciones

Con la recompensa gaussiana, 21 voltajes absolutos dan el menor IAE de todo el estudio (80–87 deg·s, por debajo del RE+I), pero el agente lo consigue conmutando entre niveles como una modulación: para sostener 10° salta entre +7 y −21 V, con una variación total de 4500–5100 V en 40 s (7000–8500 V si además ve la integral del error), contra 833–1545 V del agente incremental y 1403 V del RE+I. Esa señal no es aceptable para los motores del Aero. Con 9 incrementos se tiene resolución de 0.1 V, acción integral implícita y un voltaje que cambia a lo más 80 V/s, a cambio de 15–20 % más IAE. La conclusión no es que las acciones absolutas "no funcionen", sino que el criterio de desempeño (IAE) por sí solo elegiría al controlador equivocado: hay que medir también el esfuerzo de control, y discretizar la **variación** del voltaje es lo que hace práctico un DQN en esta planta.

#### Aleatorización de dominio

Entrenar sobre una familia de plantas (±15 % en los parámetros, zona muerta, asimetría, curvatura, dinámica del rotor y retardo aleatorios) cerró la brecha **solo en parte**. Promediando las tres semillas, en la planta alterna el IAE bajó de 155 a 142 (−9 %), pero en la nominal subió de 101 a 114 (+13 %), con más castañeteo en el agente elegido (TV 1865 contra 1545 V). Con la selección robusta (promedio sobre cinco plantas sorteadas) se eligió el mismo agente que con el criterio nominal, así que el resultado no es un efecto de cómo se eligió el punto de control. Hay dos explicaciones, y las dos son parte de la conclusión:

1. **Una política sin memoria solo puede ser un compromiso.** La observación ($$e$$, $$\dot\theta$$, $$\theta_{ref}$$, $$u_{k-1}$$) no le dice al agente en qué planta está, así que aprende una acción promedio para todas. Para adaptarse tendría que ver historia (estados anteriores o una red recurrente).
2. **La planta alterna está en el borde de la distribución.** Combina a la vez zona muerta de 1 V (de 0–1.5), curvatura de 0.3 (de 0–0.4) y $$\tau_m$$ de 0.15 s (de 0–0.2): una combinación rara entre las ~600 plantas que ve el agente en 600 episodios.

Por eso, en este proyecto, la aleatorización no sustituye a la identificación: sirve para cubrir la **incertidumbre que queda** alrededor de un modelo identificado, con rangos centrados en él, y no para adivinar una planta desconocida.

#### Contraste con la reubicación de autovalores

| | RE+I por reubicación de autovalores | DQN |
| --- | --- | --- |
| De dónde sale el controlador | De un modelo lineal y de la ubicación elegida de los polos | De la interacción con un simulador, guiada por la recompensa |
| Qué garantiza | Estabilidad y dinámica del lazo **lineal** de manera analítica; el integrador garantiza error nulo ante cambios constantes | Nada de forma analítica: el desempeño se verifica con simulaciones y pruebas |
| Cómo se recupera desempeño ante un cambio de planta | Se recalculan las ganancias con el nuevo modelo: inmediato | Se reentrena (2 min en Python, ~1 h con el toolbox por semilla) o se entrena desde el principio sobre una familia de plantas |
| Qué puede aprovechar | Solo lo que se ve en la linealización | Saturación, asimetría, zona muerta y cualquier no linealidad que esté en el simulador |
| Resultado en el modelo del Cuadro 3 | IAE 85.6, error 0.03°, sobrepaso 12 %, $$t_s$$ 2.6 s | IAE 93.5, error 0.17°, sobrepaso 5 %, $$t_s$$ 1.3 s |
| Resultado con no linealidades no modeladas | IAE 96.5 (+13 %) | IAE 150.1 (+60 %); 145.4 con aleatorización |

En el control por variables de estado, la robustez se **diseña**: los polos se colocan donde dan margen y el integrador se encarga de lo constante. En el aprendizaje por refuerzo, la robustez se **entrena**: hay que exponer al agente a las variaciones (aleatorización), premiar lo que se quiere (recompensa) y darle acciones con las que pueda hacerlo (discretización incremental). Ninguna de las tres cosas viene gratis, y las tres dependen de que el simulador sea fiel; por eso en este proyecto la identificación del Aero real es parte del diseño del agente, no un paso previo.

## Relación con los objetivos del curso

- **Trabajo en equipo.** El [plan](plan) reparte roles con responsable y revisor, y la [bitácora](bitacora) registra quién hizo qué. Las sesiones de laboratorio se hicieron en equipo: armado, pruebas, perturbaciones con la mano y registro de cada corrida.
- **Modelo no lineal identificado y validado.** Gemelo de 2 GDL con rotores, pares de reacción cruzados, efectos centrífugo y giroscópico, fricción y topes, identificado con corridas del Aero y verificado al bit entre Python, MATLAB y el bloque de Simulink ([gemelo](gemelo2)).
- **Formulación del MDP.** Estado con integrales del error (y fuga en la guiñada), acciones incrementales 7 × 7, recompensa con campanas, términos de esfuerzo y recompensa por avanzar ([agente](agente2)).
- **Entrenamiento y transferencia a la planta.** DQN doble con aleatorización de dominio, perturbaciones con la mano y selección en plantas nuevas; la red transfirió al Aero real sin reentrenar ([resultados reales](experimentos2)).
- **Análisis crítico frente al control clásico.** Comparación con un LQR+I con modelo en manos, escalones, perturbaciones, ±2 % y plantas nuevas, con las ventajas y desventajas de cada uno ([resultados de 2 GDL](resultados2)).
- **Comunicación de resultados.** Este sitio, el [manual de usuario](manual), la vista 3D en vivo y los scripts que regeneran cada tabla y figura.
