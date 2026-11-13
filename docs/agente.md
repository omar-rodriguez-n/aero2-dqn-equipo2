---
title: Agente DQN
nav_order: 6
parent: "Etapa 1: cabeceo (1 GDL)"
---

# Agente DQN: arquitectura y entrenamiento
{: .no_toc }

1. TOC
{:toc}

## Arquitectura

La red aproxima $$Q(s,a;\phi)$$ para las 9 acciones a la vez (`rlVectorQValueFunction`):

```mermaid
flowchart LR
    S["s (4)"] --> F1["FC 64 + ReLU"] --> F2["FC 64 + ReLU"] --> Q["FC 9: Q(s, Δu)"]
```

Son 5 065 parámetros. Es una red pequeña a propósito: la política se evalúa cada 50 ms dentro de QUARC como tres productos matriz-vector, y en el prototipo una red de 128-128 no mejoró el resultado (IAE 101 contra 100).

## Algoritmo

Es el Algoritmo 1 del enunciado con tres cambios estándar, todos disponibles en `rlDQNAgentOptions`:

- **Doble DQN** (`UseDoubleDQN = true`): el objetivo usa la red en línea para elegir la acción y la red objetivo para evaluarla, $$y = r + \gamma\,Q(s', \arg\max_{a'} Q(s',a';\phi);\phi^-)$$, lo que reduce la sobreestimación de valores.
- **Red objetivo con actualización suave**: $$\phi^- \leftarrow \tau\phi + (1-\tau)\phi^-$$ en cada paso de aprendizaje, con $$\tau = 10^{-3}$$ (equivale a una copia cada ~1000 pasos, pero sin saltos).
- **Selección del punto de control**: cada 25 episodios `rlEvaluator` corre un episodio sin exploración y el agente se guarda; al final, `seleccionar_mejor_agente.m` evalúa cada punto guardado en el escenario de validación (±30°) y conserva el de menor $$J_{val} = \text{IAE} + 20\,e_{ss,max}$$ (más $$10^6$$ si el episodio no se completa).
- **Selección robusta con aleatorización de dominio**: para el agente `propuesto_dr`, $$J_{val}$$ es el promedio sobre la planta nominal y cuatro plantas sorteadas con los mismos rangos de la aleatorización (semilla fija 2024, iguales para todos los puntos de control). Elegir un agente robusto con un criterio evaluado solo en la planta nominal premia justo lo contrario de lo que se buscaba; ninguna de esas cinco plantas es la *planta alterna* con la que después se evalúa, así que la evaluación sigue siendo independiente.

## Hiperparámetros

| Hiperparámetro | Valor | Propiedad de MATLAB | Justificación |
| --- | --- | --- | --- |
| Descuento $$\gamma$$ | 0.99 | `DiscountFactor` | Horizonte de 100 pasos = 5 s, del orden del tiempo de establecimiento |
| Tasa de aprendizaje $$\eta$$ | 1e-3 (Adam) | `CriticOptimizerOptions.LearnRate` | Valor estándar para redes de este tamaño; el valor por defecto de MATLAB (1e-2) es demasiado alto |
| Umbral de gradiente | 1 | `GradientThreshold` | Evita pasos enormes cuando aparece una transición terminal (−200) |
| Regularización L2 | 1e-4 | `L2RegularizationFactor` | Valor por defecto |
| Memoria $$N$$ | 100 000 | `ExperienceBufferLength` | ≈ 250 episodios: mezcla experiencia vieja y nueva |
| Lote $$B$$ | 64 | `MiniBatchSize` | Valor por defecto; 1 actualización por paso |
| Calentamiento | 1000 pasos | `NumWarmStartSteps` | Llenar la memoria antes de aprender |
| Frecuencia de aprendizaje | cada paso, 1 lote | `LearningFrequency = 1`, `MaxMiniBatchPerEpoch = 1` | Igual que el Algoritmo 1; aprender cada 4 pasos empeoró el resultado en el prototipo (IAE 120) |
| Red objetivo $$\tau$$ | 1e-3 cada paso | `TargetSmoothFactor`, `TargetUpdateFrequency = 1` | Mejor que la copia dura en el prototipo |
| $$\varepsilon$$ | 1 → 0.02, decaimiento 5e-5 por paso | `EpsilonGreedyExploration` | Vida media de ~14 000 pasos (35 episodios); llega a 0.05 hacia el episodio 150 |
| Episodios | 600 × 400 pasos | `rlTrainingOptions` | El mejor punto de control apareció entre los episodios 450 y 600 en el prototipo |
| Semillas | 3 para los agentes principales, 2 por variante en el estudio | `entrenar_agente(nombre, semilla)` | Para medir la variación entre corridas; se conserva la mejor por $$J_{val}$$ |

## Cómo se entrena

```matlab
salida = entrenar_agente('propuesto');       % 600 episodios, semilla 1
salida = entrenar_agente('propuesto', 2);    % otra semilla
salida = entrenar_agente('propuesto_dr');    % con aleatorización de dominio
```

`entrenar_agente.m` crea el entorno (`crear_entorno.m`), la red y el agente (`crear_agente_dqn.m`), entrena con el monitor de entrenamiento abierto, elige el mejor punto de control y guarda en `resultados/`:

- `agente_<config>_s<semilla>.mat`: el objeto `rlDQNAgent`, los pesos `pol` (W1, b1, W2, b2, W3, b3), la curva de aprendizaje y la tabla de puntos de control.
- `agente_<config>.mat`: copia de la mejor semilla. Es lo que usan la evaluación y el despliegue.

Requiere MATLAB R2023b o posterior (por `rlEvaluator`), con Reinforcement Learning Toolbox y Deep Learning Toolbox.

Ruta rápida: `entrenar_python('propuesto', [1 2 3])` hace lo mismo en Python, con las semillas en paralelo, y deja los resultados en el mismo formato ([Conexión Python ↔ MATLAB](python)).

### Agentes entrenados

Corrida del 5 de noviembre sobre el modelo del Cuadro 3, con `entrenar_python` (tres semillas en paralelo, ≈ 1.9 min cada una en la computadora del equipo):

| Configuración | Semilla | Episodio elegido | $$J_{val}$$ | Uso |
| --- | --- | --- | --- | --- |
| `propuesto` | 1 | 550 | 134.9 | **agente principal** |
| `propuesto` | 2 | 550 | 163.4 | estudio comparativo |
| `propuesto` | 3 | 525 | 166.5 | |
| `propuesto_dr` | 1 | 475 | 202.3 (5 plantas) | |
| `propuesto_dr` | 2 | 500 | 196.0 (5 plantas) | **agente principal con aleatorización** |
| `propuesto_dr` | 3 | 550 | 239.9 (5 plantas) | |

Los valores de $$J_{val}$$ del agente con aleatorización no se comparan con los del nominal: son el promedio sobre cinco plantas, una de ellas más difícil que la nominal.

Con la misma semilla, el entrenamiento se repite exactamente en la misma computadora: al reentrenar el agente con aleatorización, las curvas coincidieron episodio por episodio con la corrida anterior. En otra computadora puede cambiar por diferencias de redondeo de NumPy, por eso se reportan varias semillas y se guardan los pesos.

![Entrenamiento del agente propuesto](../assets/img/entrenamiento_propuesto.png)

La curva de $$J_{val}$$ muestra por qué hace falta elegir el punto de control: incluso después del episodio 400 hay puntos con $$J_{val} = 10^6$$, es decir, agentes que en el escenario de validación se salieron de ±50°. La recompensa promedio no lo deja ver.

![Entrenamiento del agente con aleatorización](../assets/img/entrenamiento_propuesto_dr.png)

Con aleatorización pasa lo mismo de otra forma: los puntos de los episodios 175, 350 y 425 tienen $$J_{val} \approx 2\times 10^5$$, porque perdieron el control en una de las cinco plantas. Un agente que se ve bien en la planta nominal puede fallar en una ligeramente distinta; por eso cada agente pasa por la simulación en Simulink antes de tocar el Aero y el bloque de QUARC tiene paro automático.

## Aleatorización de dominio

Con `config_entrenamiento('propuesto_dr')`, `muestrear_planta.m` sortea una planta distinta al inicio de cada episodio, centrada en el modelo nominal (el identificado, cuando existe):

| Parámetro | Rango por episodio |
| --- | --- |
| $$J_p, D_p, K_{sp}, K_+, K_-$$ | ±15 % uniforme, independientes |
| Asimetría adicional de $$K_-$$ | ±20 % |
| Zona muerta $$d_\pm$$ | intervalo de 1.5 V alrededor del nominal (desde 0 si el nominal es 0) |
| Curvatura $$c_\pm$$ | intervalo de 0.4 alrededor del nominal, acotado a [0, 1] |
| Constante del rotor $$\tau_m$$ | intervalo de 0.2 s alrededor del nominal |
| Fricción de Coulomb $$\tau_c$$ | intervalo de 0.5 mN m |
| Retardo de un periodo | probabilidad 0.3 |

Los rangos son mucho mayores que el ±2 % del análisis de robustez a propósito: cubren lo que **no** se sabe del Aero antes de identificarlo y lo que la identificación no captura (temperatura de los motores, desgaste, retardos de USB).

## Estudio comparativo en MATLAB

`estudio_comparativo.m` evalúa siete variantes de la [formulación del MDP](mdp#variantes-de-acción-y-recompensa) con dos semillas cada una, en el escenario de seguimiento y con la perturbación de voltaje. Las tres primeras cambian solo la recompensa (con acciones incrementales); las otras cuatro usan 21 voltajes absolutos, con y sin la integral del error en el estado, cada una con la recompensa gaussiana propuesta y con la absoluta. Así el efecto de las acciones se compara con la misma recompensa y el de la recompensa con las mismas acciones. Con `usar_python = true` entrena en Python las que falten (12 entrenamientos, ≈ 15 min); la variante propuesta reutiliza las semillas 1 y 2 del agente principal.

{% include tablas/estudio_comparativo.md %}

![Efecto de la recompensa](../assets/img/estudio_recompensa.png)
![Efecto de las acciones](../assets/img/estudio_acciones.png)
![Curvas del estudio comparativo](../assets/img/estudio_curvas.png)

La figura con las siete variantes juntas está en `assets/img/estudio_respuestas.png`. Además del modelo nominal, cada agente se probó con `simular_lazo` en la planta con no linealidades no modeladas y con un retardo de una muestra (IAE en deg·s, mejor semilla de cada variante):

| Variante | Nominal | No linealidades no modeladas | Retardo de 50 ms | TV nominal [V] |
| --- | --- | --- | --- | --- |
| Incremental + gaussiana (propuesto) | 93.5 | 150.1 | 100.0 | 1545 |
| Incremental + cuadrática | 145.9 | 181.8 | 148.0 | 2672 |
| Incremental + absoluta | 133.3 | 177.6 | 136.6 | 1145 |
| 21 niveles + gaussiana | 80.4 | 166.5 | 89.1 | 5100 |
| 21 niveles con integral + gaussiana | 81.8 | 152.0 | 93.7 | 7037 |
| 21 niveles + absoluta | 108.8 | 121.4 | 111.8 | 4954 |
| 21 niveles con integral + absoluta | 96.2 | 136.8 | 109.3 | 6425 |
| RE+I (referencia) | 85.6 | 96.5 | 88.4 | 1403 |

### Lectura

- **La recompensa es el factor que más pesa.** Con las mismas acciones incrementales, la cuadrática del enunciado termina en IAE 146–155, 1.3–1.4° de error y sobrepasos de 34–39 %; la absoluta, en IAE 133–157 y hasta 3.5° de error en el escalón a −30°. Con los voltajes absolutos pasa lo mismo: la recompensa gaussiana baja el IAE de 109–119 a 80–87. La cuadrática y la absoluta son casi planas cerca de $$e = 0$$ comparadas con lo que pesan los transitorios; el término gaussiano concentra la recompensa en los últimos 3°.
- **Con la recompensa gaussiana, los voltajes absolutos dan el menor IAE del estudio** (80.4–87.3, incluso por debajo del RE+I) **y el peor voltaje.** El agente aprendió a sostener ángulos intermedios conmutando entre niveles separados por 2.4 V o más, como una modulación: en la gráfica salta entre +7 y −21 V para sostener 10°. La variación total del voltaje es de 4488–5100 V (3 a 6 veces la del agente propuesto) y de 7037–8522 V con la integral del error en el estado. Esa señal no se puede mandar a los motores del Aero: es justo lo que el enunciado pide evitar al cuidar el esfuerzo de control.
- **Las acciones incrementales sacrifican ~15–20 % de IAE a cambio de un voltaje suave** (TV de 833–1545 V, del orden de los 1403 V del RE+I) y de una pendiente acotada: el voltaje cambia a lo más 4 V cada 50 ms (80 V/s), lo que protege al actuador ante cualquier decisión errónea del agente. Por eso son las del agente que se despliega.
- **Ninguna variante cierra la brecha con la planta alterna.** En la planta con no linealidades no modeladas todas quedan entre 121 y 182 deg·s, contra 96.5 del RE+I; la de 21 niveles con integral y recompensa gaussiana incluso pierde la referencia en su otra semilla (error de 20° en un escalón). El mejor desempeño nominal no se traduce en robustez.
- **Las curvas de aprendizaje** no se comparan en magnitud (cada recompensa tiene otra escala), pero sí en forma: con voltajes absolutos y recompensa gaussiana el agente aprende en ~80 episodios, porque la relación entre estado y voltaje es directa; con acciones incrementales tarda ~400, porque además tiene que aprender a integrar. Con la recompensa absoluta, las variantes de 21 niveles se estancan desde el episodio 60 y sus mejores puntos de control aparecen entre los episodios 100 y 300.
- **La semilla importa.** Con la misma configuración, la semilla cambia el IAE en ~10 % y la variación total del voltaje casi al doble (1545 contra 833 V en la propuesta). Por eso se entrenan varias semillas, se elige por validación y se reportan todas.
