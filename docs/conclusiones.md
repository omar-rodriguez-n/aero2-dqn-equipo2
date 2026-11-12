---
title: Conclusiones
nav_order: 12
---

# Conclusiones
{: .no_toc }

{: .nota }
Las conclusiones se apoyan en la corrida del 5 de noviembre sobre el modelo del **Cuadro 3** ([Simulación](resultados-simulacion), [Robustez](robustez), [estudio comparativo](agente#estudio-comparativo-en-matlab)). Lo marcado como **[completar]** necesita los datos del Aero real.

1. TOC
{:toc}

## Efecto de las variaciones de ±2 %

Con variaciones de ±2 % en $$J_p, D_p, K_{sp}, K_p$$ y $$V_{max}$$ los tres controladores siguen funcionando: en el peor de 232 casos el IAE del DQN nominal sube 4.9 % (93.5 → 98.0 deg·s) y su error estacionario máximo pasa de 0.39° a 0.51°; el del RE+I sube 1.9 % y su error queda en 0.06°. Ningún caso perdió el control.

El DQN es entre 2.5 y 3 veces más sensible que el RE+I por la forma de su política: es una función no lineal y discontinua (un $$\arg\max$$ sobre 9 acciones) aprendida sobre **una** planta. Un cambio pequeño en la planta mueve la trayectoria y el agente cruza fronteras de decisión en otros instantes, por eso su sensibilidad ni siquiera es monótona: con $$D_p$$ −2 % y +2 % el IAE del DQN nominal **baja** en ambos casos, mientras que en el RE+I los dos sentidos tienen efectos opuestos y pequeños, como en cualquier lazo lineal. Lo que no cambia es el estado estacionario, porque las acciones incrementales dan acción integral: el agente sigue subiendo o bajando el voltaje mientras haya error, sea $$K_p$$ 2 % mayor o menor.

El barrido de magnitud muestra dónde se pierde ese comportamiento. Hasta ±10 % el IAE medio de los tres casi no cambia y el peor error estacionario del RE+I sigue en 0.06°, mientras el del DQN nominal llega a 0.84°. Con ±20 % el peor IAE del DQN sube 37 % y el del RE+I 23 %. Con ±30 % los tres terminan con ~7° de error en la referencia de −30°, pero eso ya es un límite de la planta: sostener ese ángulo pide hasta ~32 V cuando solo hay 24. Ningún controlador perdió el control hasta ±30 %.

## Brecha simulación-realidad

En una planta con no linealidades que el agente no vio (zona muerta de 1 V, rotor 15 % más débil en reversa, curvatura, $$\tau_m = 0.15$$ s), el agente nominal pasa de IAE 93.5 a 150.1 y su error estacionario de 0.17° a 0.56°, y oscila con el voltaje entre saturaciones en el escalón a −15°; el RE+I solo pasa de 85.6 a 96.5. La razón es que el RE+I corrige el error con un integrador que no depende de conocer la planta, mientras el DQN aprendió **cuánto** voltaje poner en cada situación, y ese "cuánto" depende de la planta en la que entrenó.

La latencia también abre la brecha: un retardo de una muestra (50 ms) sube el IAE del agente nominal de 93.5 a 100.0 (+7 %), el del agente con aleatorización (que entrenó con retardos aleatorios) de 106.5 a 110.8 (+4 %) y el del RE+I de 85.6 a 88.4 (+3 %) ([Implementación](implementacion#rate-transition-sin-retardo)). Lo detectó la prueba en Simulink, donde un bloque *Rate Transition* con transferencia determinista agregaba justo ese retardo; con la configuración por defecto, el mismo retardo habría llegado a la planta real.

**[completar]** Con los datos del Aero real:

- diferencia de IAE y de error estacionario entre la corrida real y la simulada, para cada controlador;
- cuál síntoma de la [guía de análisis](resultados-experimentales#guía-para-analizar-la-brecha-simulación-realidad) aparece y con qué causa se explica;
- si el agente con aleatorización reduce la brecha y cuánto.

## Cómo se recupera el desempeño

### Formulación de la recompensa

Fue la decisión con más efecto. Con acciones incrementales, la recompensa cuadrática del enunciado termina en IAE de 146–155 deg·s, error estacionario de 1.3–1.4° y sobrepasos de 34–39 %; una penalización absoluta, en IAE 133–157 y hasta 3.5° de error; el término gaussiano de $$\sigma = 3°$$, en IAE 93.5–103 y 0.2–0.4°. Con voltajes absolutos el efecto es el mismo (IAE 109–119 con la absoluta, 80–87 con la gaussiana). La recompensa no solo dice qué es bueno: define dónde la señal de aprendizaje es fuerte. Una penalización cuadrática es casi plana cerca del objetivo, justo donde se decide la precisión; la gaussiana concentra la recompensa en los últimos grados.

### Discretización de las acciones

Con la recompensa gaussiana, 21 voltajes absolutos dan el menor IAE de todo el estudio (80–87 deg·s, por debajo del RE+I), pero el agente lo consigue conmutando entre niveles como una modulación: para sostener 10° salta entre +7 y −21 V, con una variación total de 4500–5100 V en 40 s (7000–8500 V si además ve la integral del error), contra 833–1545 V del agente incremental y 1403 V del RE+I. Esa señal no es aceptable para los motores del Aero. Con 9 incrementos se tiene resolución de 0.1 V, acción integral implícita y un voltaje que cambia a lo más 80 V/s, a cambio de 15–20 % más IAE. La conclusión no es que las acciones absolutas "no funcionen", sino que el criterio de desempeño (IAE) por sí solo elegiría al controlador equivocado: hay que medir también el esfuerzo de control, y discretizar la **variación** del voltaje es lo que hace práctico un DQN en esta planta.

### Aleatorización de dominio

Entrenar sobre una familia de plantas (±15 % en los parámetros, zona muerta, asimetría, curvatura, dinámica del rotor y retardo aleatorios) cerró la brecha **solo en parte**. Promediando las tres semillas, en la planta alterna el IAE bajó de 155 a 142 (−9 %), pero en la nominal subió de 101 a 114 (+13 %), con más castañeteo en el agente elegido (TV 1865 contra 1545 V). Con la selección robusta (promedio sobre cinco plantas sorteadas) se eligió el mismo agente que con el criterio nominal, así que el resultado no es un efecto de cómo se eligió el punto de control. Hay dos explicaciones, y las dos son parte de la conclusión:

1. **Una política sin memoria solo puede ser un compromiso.** La observación ($$e$$, $$\dot\theta$$, $$\theta_{ref}$$, $$u_{k-1}$$) no le dice al agente en qué planta está, así que aprende una acción promedio para todas. Para adaptarse tendría que ver historia (estados anteriores o una red recurrente).
2. **La planta alterna está en el borde de la distribución.** Combina a la vez zona muerta de 1 V (de 0–1.5), curvatura de 0.3 (de 0–0.4) y $$\tau_m$$ de 0.15 s (de 0–0.2): una combinación rara entre las ~600 plantas que ve el agente en 600 episodios.

Por eso, en este proyecto, la aleatorización no sustituye a la identificación: sirve para cubrir la **incertidumbre que queda** alrededor de un modelo identificado, con rangos centrados en él, y no para adivinar una planta desconocida.

### Contraste con la reubicación de autovalores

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

**[completar]** Un párrafo por objetivo del enunciado: trabajo en equipo (plan y bitácora), modelo no lineal identificado y validado, formulación del MDP, entrenamiento y transferencia a la planta, análisis crítico frente al control clásico y comunicación de resultados.
