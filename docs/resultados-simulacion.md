---
title: Resultados en simulación
nav_order: 8
parent: "Etapa 1: cabeceo (1 GDL)"
---

# Resultados en simulación
{: .no_toc }

1. TOC
{:toc}

## Escenarios

Todos los controladores se evalúan con el mismo simulador (`simular_lazo.m`), la misma cuantización del encoder y el mismo estimador de velocidad. Los escenarios están en `escenarios.m`:

| Escenario | Referencia | Perturbación | Se puede repetir en la planta real |
| --- | --- | --- | --- |
| `seguimiento` | 10° → 25° → −15° → −30° → 0°, cada 8 s (40 s) | — | Sí, con `hw.Vsat = 24` |
| `perturbacion_par` | 15° | Par de 4 mN m entre 8 y 16 s y pulso de 30 mN m durante 0.2 s a los 20 s | Aproximado: golpe controlado o masa pegada al cuerpo |
| `perturbacion_voltaje` | 15° | +4 V sumados a la entrada entre 8 y 16 s y −12 V durante 0.5 s a los 20 s | Sí, idéntico: se suma por software |
| `seguimiento_suave` | 8° → 15° → −10° → 0° (30 s) | — | Sí, con `hw.Vsat = 15` (primeras pruebas) |

Cada escenario se corre sobre dos plantas:

- **Modelo de entrenamiento**: el que usó el agente (el identificado, o el Cuadro 3 si todavía no hay datos).
- **Modelo con no linealidades no modeladas**: el mismo, pero con zona muerta de al menos 1 V, rotor 15 % más débil en reversa, curvatura de 0.3, $$\tau_m \ge 0.15$$ s y fricción de Coulomb. Es un anticipo de la brecha simulación-realidad.

Métricas (`metricas.m`): IAE en deg·s; error estacionario promedio y máximo (promedio de $$\lvert e\rvert$$ en los últimos 2 s antes de cada cambio de referencia); sobrepaso máximo $$M_p$$; tiempo de establecimiento promedio (banda de 5 % del escalón o 0.5°); desviación máxima durante una perturbación y los 3 s siguientes; variación total del voltaje $$TV = \sum\lvert u_k - u_{k-1}\rvert$$, que mide el castañeteo.

## Resultados del proyecto

{: .nota }
Corrida del 5 de noviembre sobre el modelo del **Cuadro 3** (todavía sin identificación). Agentes entrenados con `entrenar_python`, tres semillas por configuración; se conserva la de menor $$J_{val}$$ (DQN nominal: semilla 1, episodio 550; DQN con aleatorización: semilla 2, episodio 500, elegido con el criterio robusto de cinco plantas). Evaluación con `evaluar_controladores.m` en MATLAB. Después de identificar el Aero se repite todo con el modelo identificado.

{% include tablas/sim_metricas.md %}

En los escenarios de perturbación, $$M_p$$ y $$t_s$$ se miden solo en el escalón inicial (de 1 a 8 s, antes de la primera perturbación); lo que pasa durante la perturbación lo resume la desviación máxima. Un $$t_s$$ de 7.00 s significa que el ángulo no entró a la banda de establecimiento antes de la perturbación.

### Lectura

- **El DQN nominal responde más rápido y con menos sobrepaso que el RE+I**: tiempo de establecimiento promedio de 1.3 s contra 2.6 s y sobrepaso máximo de 4.9 % contra 12.4 %. El agente aprendió a usar la saturación de forma no lineal (voltaje máximo y frenado justo a tiempo), algo que una ganancia lineal no puede hacer.
- **El RE+I sigue ganando en IAE y en precisión**: 85.6 contra 93.5 deg·s y error estacionario de 0.03° contra 0.17°. La diferencia está casi toda en el estado estacionario: con incrementos mínimos de 0.1 V el agente oscila un poco alrededor de la referencia, y ese error pequeño acumulado durante 40 s pesa en el IAE.
- **Castañeteo**: el DQN mueve más el voltaje (variación total de 1545 V contra 1403 V). El RE+I también castañetea, y la causa es la cuantización del encoder: un conteo (0.125°) en un periodo es un salto de 2.5 °/s en la velocidad estimada, que la ganancia de velocidad (102.65 V·s/rad) convierte en ~4.5 V.
- **Perturbaciones**: los tres controladores regresan a la referencia gracias a su acción integral (explícita en el RE+I, implícita en las acciones incrementales del DQN). El RE+I se desvía menos (2.0–2.1° contra 2.3–2.9°) y acumula un IAE 30 % menor (15.7 contra 23.1 con el par externo).
- **Con no linealidades no modeladas** el DQN nominal sube a IAE 150 (+60 %) y el RE+I solo a 96.5 (+13 %). El DQN nominal además oscila en el escalón a −15° (de 17 a 20 s): el voltaje va de +24 a −24 V porque el agente espera una respuesta del rotor que la zona muerta y la asimetría ya no le dan. Es la brecha simulación-realidad que hay que cerrar identificando el Aero antes de reentrenar.
- **La aleatorización de dominio cierra esa brecha solo en parte**: el agente elegido queda en IAE 145 en la planta alterna (−3 % respecto al nominal) y pierde 14 % en la nominal (106.5). Promediando las tres semillas de cada configuración, la aleatorización baja el IAE en la planta alterna de 155 a 142 (−9 %) y lo sube en la nominal de 101 a 114 (+13 %). No es un efecto de la selección del punto de control: con el criterio robusto se eligió el mismo agente (semilla 2, episodio 500) que con el criterio nominal. La discusión está en [Conclusiones](conclusiones#aleatorización-de-dominio).

### Seguimiento

![Seguimiento](../assets/img/sim_seguimiento.png)
![Seguimiento con no linealidades no modeladas](../assets/img/sim_seguimiento_alterno.png)

### Perturbación de par

![Perturbación de par](../assets/img/sim_perturbacion_par.png)
![Perturbación de par con no linealidades no modeladas](../assets/img/sim_perturbacion_par_alterno.png)

### Perturbación de voltaje

![Perturbación de voltaje](../assets/img/sim_perturbacion_voltaje.png)
![Perturbación de voltaje con no linealidades no modeladas](../assets/img/sim_perturbacion_voltaje_alterno.png)

## Vista previa con el prototipo

{: .prototipo }
Mismo script (`evaluar_controladores.m`), pero con los pesos del prototipo en Python y sobre el modelo del Cuadro 3. Sirve para saber qué esperar y para revisar que las gráficas salen bien.

{% include tablas/proto_sim_metricas.md %}

![Prototipo: seguimiento](../assets/img/proto_sim_seguimiento.png)
![Prototipo: seguimiento con no linealidades](../assets/img/proto_sim_seguimiento_alterno.png)
![Prototipo: perturbación de voltaje](../assets/img/proto_sim_perturbacion_voltaje.png)

### Lectura de la vista previa

- En el modelo de entrenamiento el RE+I gana en IAE (85.6 contra 100.2) y en error estacionario (0.03° contra 0.18°); el DQN usa la mitad de variación de voltaje (778 V contra 1403 V).
- Con no linealidades no modeladas, el DQN nominal sube a IAE 166.6 y el DQN con aleatorización de dominio se queda en 135.1 y con menos sobrepaso (9 % contra 28 %). La aleatorización recupera parte del desempeño, a cambio de más castañeteo (TV ≈ 1700 V).
- Ante la perturbación de voltaje de +4 V, los tres controladores regresan a la referencia gracias a su acción integral (explícita en el RE+I, implícita en las acciones incrementales del DQN).
