---
title: Análisis de robustez
nav_order: 11
parent: "Etapa 1: cabeceo (1 GDL)"
---

# Robustez ante variaciones de ±2 % en los parámetros
{: .no_toc }

1. TOC
{:toc}

## Método

El enunciado pide evaluar el agente **entrenado con los parámetros nominales** ante variaciones de hasta ±2 % en los parámetros del Cuadro 3. `analisis_robustez.m` lo hace sobre el escenario de seguimiento y para los tres controladores (DQN nominal, DQN con aleatorización de dominio y RE+I, este último con sus ganancias fijas del diseño nominal):

1. **Esquinas del hipercubo**: las $$2^5 = 32$$ combinaciones de $$\pm 2\%$$ en $$J_p, D_p, K_{sp}, K_p, V_{max}$$ ($$K_p$$ escala ambos sentidos del rotor). Las peores combinaciones suelen estar en las esquinas.
2. **Monte Carlo**: 200 plantas con cada parámetro uniforme en ±2 %.
3. **Sensibilidad uno a uno**: cada parámetro a −2 % y +2 % con los demás nominales, reportando el cambio del IAE.
4. **Barrido de magnitud**: 60 plantas aleatorias para variaciones de 2, 5, 10, 20 y 30 %, para ver **dónde se rompe** cada controlador, porque ±2 % es una variación muy pequeña para un controlador con acción integral.

## Resultados del proyecto

{: .nota }
Corrida del 5 de noviembre sobre el modelo del **Cuadro 3**, con los agentes principales entrenados en Python (DQN nominal: semilla 1, episodio 550; DQN con aleatorización: semilla 2, episodio 500) y el RE+I con sus ganancias del diseño nominal.

{% include tablas/robustez_2pct.md %}

![Robustez ±2 %](../assets/img/rob_2pct.png)
![Trayectorias en las 32 esquinas](../assets/img/rob_trayectorias.png)

### Sensibilidad uno a uno

Cambio del IAE, en %, al mover un solo parámetro con los demás en su valor nominal:

| Parámetro | DQN nominal −2 % | DQN nominal +2 % | DQN con aleat. −2 % | DQN con aleat. +2 % | RE+I −2 % | RE+I +2 % |
| --- | --- | --- | --- | --- | --- | --- |
| $$J_p$$ | −0.07 | +1.81 | −0.08 | +1.58 | −0.17 | +0.78 |
| $$D_p$$ | −0.57 | −0.75 | +1.88 | +1.41 | −0.15 | +0.25 |
| $$K_{sp}$$ | +0.51 | +0.31 | −0.04 | +2.57 | +0.42 | −0.34 |
| $$K_p$$ | +0.31 | +1.98 | −1.20 | +3.89 | +0.39 | +0.03 |
| $$V_{max}$$ | −0.20 | 0.00 | +0.73 | 0.00 | +0.84 | 0.00 |

![Sensibilidad por parámetro](../assets/img/rob_sensibilidad.png)

### Barrido de magnitud

{% include tablas/robustez_barrido.md %}

![Barrido de magnitud](../assets/img/rob_barrido.png)

### Lectura

- **Con ±2 % ningún controlador pierde el desempeño.** En los 232 casos (32 esquinas y 200 de Monte Carlo) el peor IAE del DQN nominal es 4.9 % mayor que el nominal (98.0 contra 93.5 deg·s) y su peor error estacionario es de 0.51°; el del DQN con aleatorización sube 6.1 % (113.0) con 0.83°, y el del RE+I 1.9 % (87.2) con 0.06°. Todos los episodios se completaron y las trayectorias de las 32 esquinas casi se enciman.
- **El DQN es entre 2.5 y 3 veces más sensible que el RE+I, y no de la misma forma.** En el RE+I el IAE se mueve en sentidos opuestos con −2 % y +2 % del mismo parámetro (por ejemplo, $$K_{sp}$$: +0.42 % y −0.34 %), como se espera de un controlador lineal cuyo desempeño varía suavemente con la planta. En el DQN, en cambio, los dos sentidos pueden empeorar o mejorar a la vez ($$D_p$$ en el agente con aleatorización: +1.88 % y +1.41 %) y los cambios no son proporcionales: su política es un $$\arg\max$$ sobre 9 acciones, y una planta un poco distinta hace que cruce las fronteras de decisión en otros instantes.
- **Los parámetros que más importan son $$K_p$$ y $$J_p$$.** $$K_p$$ fija cuánto voltaje hace falta para sostener cada ángulo y $$J_p$$ cuánto tarda la planta en responder; con +2 % en cualquiera de los dos el DQN nominal sobrepasa más y su IAE sube ~2 %. Son los parámetros que la identificación debe estimar con más cuidado (E2 y E1). $$V_{max}$$ +2 % no cambia nada porque los tres controladores saturan su salida a 24 V.
- **La aleatorización de dominio no hace al agente más robusto a estas variaciones.** Sus rangos (±15 %, zona muerta, asimetría, dinámica del rotor) apuntan a lo que el Cuadro 3 no modela; el resultado es una política más conservadora, con IAE base mayor y una sensibilidad parecida o mayor ante ±2 %.
- **El barrido muestra dónde está el margen.** Hasta ±10 % el IAE medio casi no cambia en ninguno de los tres; el peor caso crece 12 % en el DQN nominal (105.2), 10 % en el DQN con aleatorización (116.7) y 7 % en el RE+I (91.4). Con ±20 % el peor caso del DQN nominal sube 37 % y su error estacionario llega a 2.45°, contra 0.81° del RE+I.
- **El renglón de ±30 % mide a la planta, no a los controladores.** Los tres terminan con un peor error estacionario de 7.2–7.6°. Sostener −30° exige un voltaje de $$K_{sp}\sin 30°/K_p \approx 17$$ V con los parámetros nominales; con $$K_{sp}$$ +30 % y $$K_p$$ −30 % harían falta ~32 V, más de los 24 V disponibles (y con $$V_{max}$$ −30 % solo hay 16.8 V). Con ±20 % la combinación más desfavorable ya pide ~26 V. Ningún controlador puede sostener esa referencia; lo notable es que ninguno perdió el control.

## Vista previa con el prototipo

{: .prototipo }
Mismo script con los pesos del prototipo, sobre el modelo del Cuadro 3.

{% include tablas/proto_robustez_2pct.md %}

![Prototipo: robustez ±2 %](../assets/img/proto_rob_2pct.png)
![Prototipo: sensibilidad](../assets/img/proto_rob_sensibilidad.png)

{% include tablas/proto_robustez_barrido.md %}

![Prototipo: barrido](../assets/img/proto_rob_barrido.png)

## Cómo leer los resultados

- Con ±2 % el IAE cambia unos pocos por ciento y el error estacionario sigue siendo pequeño. En el DQN eso se debe a la acción integral implícita de las acciones incrementales: el voltaje se ajusta hasta que el error desaparece, sin importar si $$K_p$$ es 2 % mayor o menor.
- La sensibilidad indica qué parámetro conviene identificar con más cuidado.
- El barrido muestra el margen real: el punto donde el peor caso empieza a crecer rápido es más informativo que el resultado a ±2 %.
