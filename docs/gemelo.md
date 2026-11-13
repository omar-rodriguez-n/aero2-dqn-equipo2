---
title: Gemelo digital
nav_order: 3.5
parent: "Etapa 1: cabeceo (1 GDL)"
---

# Gemelo digital del Aero 2
{: .no_toc }

1. TOC
{:toc}

## Qué es y por qué se hizo

El gemelo digital de Quanser no funcionó en el laboratorio y el tiempo de máquina con el Aero real es poco. Para poder entrenar sin esperar a la identificación completa se construyó un **gemelo propio**: una simulación del cabeceo de 1 GDL con la misma mezcla que usa el proyecto ($$V_0 = u$$, $$V_1 = -u$$), escrita dos veces con las mismas ecuaciones:

- `python/aero2_gemelo.py`: rápida, con entorno de Gymnasium, es donde se entrena.
- `matlab/modelo/gemelo_*.m`: la misma dinámica para evaluar, diseñar el RE+I y verificar el bloque de QUARC.

Las dos leen **un solo archivo de parámetros**, `config/gemelo_aero2.json`, que guarda cada valor con su fuente y su nivel de certeza.

{: .importante }
El gemelo está ajustado a mediciones de **otro Aero 2 real** (datos públicos del Politecnico di Milano) y a la documentación de Quanser. Falta calibrarlo con datos de **nuestro** equipo; para eso está `python/recalibrar_gemelo.py`, que lee las corridas P1, P2 y E1 a E4 del laboratorio.

## Gemelo visual

```
python python/gemelo_visual.py
```

![Gemelo visual](../assets/img/gemelo_visual.png)

Abre una ventana con el Aero animado en tiempo real (cuerpo, rotores, flechas de empuje, línea de referencia y límites del paro) y tres gráficas en vivo: ángulo, voltaje y velocidad de los rotores. Se puede elegir el controlador (DQN de 15 V, DQN de 24 V, RE+I o voltaje manual), mover la referencia, darle un empujón, quitar el ruido y cambiar entre la planta nominal y una sorteada. Usa la misma dinámica y los mismos agentes que el entrenamiento; solo necesita `numpy`, `scipy` y `matplotlib`.

### Ver el entrenamiento

```
python python/entrenar_visual.py gemelo_15V
```

![Entrenamiento visual](../assets/img/gemelo_entrenamiento_visual.png)

Entrena una semilla (la 7, para no tocar los agentes principales) y muestra en vivo la recompensa por episodio, el examen de cada 25 episodios sobre 11 plantas, y la prueba del agente de ese momento con el Aero animado. Opciones: `--episodios 600` para una corrida corta y `--sin-animacion` para que tarde menos.

## De dónde salen los números

Hay tres fuentes, en este orden de prioridad:

1. **Datos de nuestro Aero** (P1, P2, E1 a E4). Todavía no hay; cuando lleguen sustituyen a todo lo demás.
2. **Mediciones de un Aero 2 real a 500 Hz**, publicadas por el Politecnico di Milano dentro del repositorio oficial de Quanser ([contenido de usuarios](https://github.com/quanser/Quanser_Academic_Resources), proyecto [QuanserAereo-Control-Lab-Project](https://github.com/Lmarzi/QuanserAereo-Control-Lab-Project)): escalones de voltaje de −24 a 24 V con la velocidad del rotor y la corriente, y 40 minutos de cabeceo con un rotor.
3. **Documentación de Quanser**: manual del Aero 2 (V3, marzo 2024) y laboratorios de control (`6_teaching/1_Controls/Aero_2`).

{% include tablas/gemelo_parametros.md %}

### Lo que no cuadra en la documentación

- El laboratorio de control de velocidad de Quanser usa $$K = 19$$ rad/s por volt para el rotor, pero su propio laboratorio de interfaz dice «aproximadamente 1800 RPM con 15 V», que son 12.6 rad/s por volt. Los datos reales de Milán dan 187.5 rad/s con 15 V (12.5). El gemelo usa lo medido.
- Quanser modela el empuje como proporcional a la velocidad del rotor. Los datos reales siguen una ley **cuadrática** ($$F = k_f\,\omega^2$$) con error menor de 0.3° en el ángulo de equilibrio entre 3 y 11 V.
- El amortiguamiento medido en Milán ($$\zeta = 0.010$$) es todavía menor que el de la muestra de Quanser (0.024) y doce veces menor que el del Cuadro 3 (0.124).
- La IBERO Santa Fe está a ~2450 m y el manual especifica operación hasta 2000 m. Con 24 % menos densidad de aire la hélice empuja menos y gira más rápido; el gemelo escala el empuje y el arrastre con `rho`. También hay menos enfriamiento: hay que vigilar la temperatura de los motores.

## Ecuaciones

Estado: $$x = [\theta,\ \dot\theta,\ \omega_0,\ \omega_1]$$ (cabeceo y velocidad de cada rotor).

**Rotores** (motor de CD con fuerza contraelectromotriz, arrastre viscoso y arrastre cuadrático de la hélice), con $$V_0 = u$$, $$V_1 = -u$$ y voltaje muerto $$V_d$$:

$$
J_{eq}\,\dot\omega_i = \frac{k_t}{R_m}\left(\operatorname{dz}_{V_d}(V_i) - k_m\,\omega_i\right) - k_v\,\omega_i - \rho\,k_q\,\omega_i|\omega_i|
$$

**Empuje** de cada hélice, menor cuando gira en reversa ($$r < 1$$):

$$
F_i = \rho\,k_f\,g_i\;\omega_i^2 \times \begin{cases} 1 & \omega_i > 0 \\ -r & \omega_i < 0 \end{cases}
$$

**Cabeceo**, con el péndulo no lineal, amortiguamiento que crece cuando los rotores giran y fricción de Coulomb:

$$
J_p\,\ddot\theta = D_t\,(F_0 - F_1) + \tau_d + \tau_n - \left[D_p + k_a(|\omega_0| + |\omega_1|)\right]\dot\theta - K_{sp}\sin(\theta - \theta_0) - \tau_c\tanh(50\,\dot\theta)
$$

**Fluctuación del empuje** $$\tau_n$$: cada rotor empuja $$F_i(1 + n_i)$$, con $$n_i$$ un ruido de Ornstein-Uhlenbeck de desviación `sigF` y correlación `tauF`. Sale de los datos reales: con un rotor a voltaje constante el Aero no se queda quieto, oscila entre 0.5° y 2° (a veces 10°) a su frecuencia natural.

**Medición y lazo**: encoder de 2880 cuentas por vuelta con ruido de ±1 cuenta, velocidad por diferencia hacia atrás a 20 Hz, retardo entre el cálculo y el voltaje aplicado, saturación en `Vsat` y paro a 50°. La integración es Runge-Kutta 4 con 5 subpasos de 10 ms por periodo de control.

El cero del encoder es la pose con la que arranca QUARC: $$\theta_0$$ modela arrancar sin estar exactamente en el equilibrio. Las convenciones de signo (qué rotor empuja hacia dónde, signo del encoder) viven en `convenciones` dentro del mismo JSON y se corrigen en `hw.signo` y `hw.mezcla`, no en el gemelo.

## Validación con mediciones reales

`python/calibrar_con_datos_publicos.py` ajusta el rotor, el péndulo y el empuje a los datos de Milán y valida con una corrida que no usa para ajustar.

![Gemelo contra mediciones reales](../assets/img/gemelo_datos_reales.png)

{% include tablas/gemelo_datos_reales.md %}

![Validación con una corrida no usada en el ajuste](../assets/img/gemelo_validacion_real.png)

- **Rotor**: FIT de 98.8 % en 500 s de escalones entre −24 y 24 V. La velocidad es simétrica en los dos sentidos (diferencia de 1.3 %).
- **Cabeceo en equilibrio**: error menor de 0.3° entre 3 y 11 V.
- **Dinámica**: FIT de 84 % en lazo abierto durante 40 minutos, y 84 % en la corrida de validación (hasta 15 V y 48°). Lo que falta para 100 % es justo la oscilación aleatoria por la fluctuación del empuje, que el gemelo reproduce en estadística pero no punto por punto.
- **Corriente**: el sensor del amplificador marca 0.38, 0.52 y 0.84 A con 15, 18 y 24 V. El amplificador soporta 0.5 A continuos: por eso Quanser recomienda ±18 V.

Los datos de Milán usan un solo rotor empujando hacia adelante. Lo que **no** se pudo validar con ellos es el empuje en reversa del segundo rotor (`rinv`), que en nuestra mezcla diferencial aporta casi la mitad del par. Es la mayor incertidumbre del gemelo y lo primero que fijan P2 y E2.

## El Aero 2 visto desde el gemelo

![Mapa estático y respuestas del gemelo](../assets/img/gemelo_mapa.png)

{% include tablas/gemelo_mapa.md %}

| Cantidad | Cuadro 3 | Gemelo (IBERO, mezcla diferencial) |
| --- | --- | --- |
| Periodo natural | 4.8 s | 6.1 s |
| Amortiguamiento $$\zeta$$ | 0.124 | 0.010 con los rotores apagados |
| Par contra voltaje | lineal, 1.1 mN m/V | cuadrático: 1.4 mN m con 3 V, 12.8 mN m con 9 V |
| Voltaje para sostener 30° | 17 V | 8.8 V |
| Voltaje sostenido que rebasa el paro de 50° | no hay | más de ~11 V (sin equilibrio por arriba de ~13 V) |
| Constante de tiempo del rotor | 0 | ~0.17 s |

Consecuencias para el control:

- Cerca de 0 V el actuador casi no tiene autoridad y cerca de 9 V tiene mucha: la pendiente del par cambia casi diez veces dentro del rango de trabajo.
- Con 15 V sostenidos el Aero pasa de 50° en 1.6 s (con 24 V, en 1 s). El agente tiene que aprender a no quedarse en la saturación.
- El cuerpo casi no se amortigua solo y además lo sacude el propio empuje: sin control oscila durante minutos.

## Aleatorización de dominio

Cada episodio usa una planta distinta, sorteada dentro de estos rangos. Son anchos a propósito porque el gemelo todavía no está calibrado con nuestro equipo; `recalibrar_gemelo.py` los estrecha alrededor de lo identificado.

{% include tablas/gemelo_dr.md %}

## Cambio en el MDP: observación con integral

Con el gemelo apareció un límite del MDP original. Con cuatro observaciones $$[e,\ \hat{\dot\theta},\ \theta_{ref},\ u_{k-1}]$$ y acciones incrementales, el agente puede amortiguar (necesita que $$u$$ dependa de la velocidad) o puede integrar el error, pero no las dos cosas: para sostener un ángulo termina memorizando qué voltaje le corresponde, y ese voltaje depende de la ganancia de la planta. Con aleatorización de dominio quedaba un error estacionario de 1° a 3° que ni más episodios ni otros hiperparámetros quitaron.

La solución fue agregar una quinta observación, la integral del error, saturada en $$\pm 3 z_n$$:

$$
o_k = \left[\frac{e_k}{30°},\ \frac{\hat{\dot\theta}_k}{1\ \text{rad/s}},\ \frac{\theta_{ref,k}}{30°},\ \frac{u_{k-1}}{24\ \text{V}},\ \frac{z_k}{z_n}\right], \qquad z_k = \operatorname{sat}\left(z_{k-1} + e_k T_s\right), \quad z_n = 0.25\ \text{rad s}
$$

La red pasa de 4-64-64-9 a **5-64-64-9**; las acciones (nueve incrementos de voltaje), la recompensa gaussiana y el DQN doble no cambian. El peso de la penalización por cambios de voltaje sube de 0.05 a 0.5, porque sin ella el agente conmutaba ±4 V en cada paso.

| Variante (una semilla, 900 episodios) | $$J_{val}$$ medio en 7 plantas |
| --- | --- |
| Observación original de 4 entradas | 257 |
| Con integral del error | 243 |
| Con integral y red en duelo | 230 |
| Con integral y penalización de cambios 2.0 | 224 |
| **Con integral y penalización de cambios 0.5** | **204** |
| RE+I (referencia) | 172 |

El bloque de QUARC (`ctrl_dqn_bloque.m`) ahora siempre arma las cinco observaciones. Los agentes anteriores de cuatro entradas se cargan con una columna de ceros (`bloque_dqn.m`) y se comportan exactamente igual: `verificar` lo comprueba con diferencia de 0 V.

## Mismo código en el gemelo y en el despliegue

`matlab/modelo/verificar_gemelo.m` corre los mismos casos en MATLAB y los compara con Python: lazo abierto, lazo cerrado con el RE+I, con el DQN en el simulador y con el DQN dentro de `ctrl_dqn_bloque.m`, que es el código que se pega en el bloque de Simulink.

{% include tablas/gemelo_verificacion.md %}

![Verificación cruzada](../assets/img/gemelo_verificacion.png)

## Agentes entrenados

Se entrenan dos agentes, cada uno con tres semillas de 1200 episodios (≈ 5 min por semilla). Cada 25 episodios se evalúan la red en línea y su promedio de Polyak sobre la planta nominal y diez plantas sorteadas, y se guarda el punto de control con menor $$J_{val}$$ medio:

| Agente | Uso | Semilla y episodio elegidos | $$J_{val}$$ medio en 11 plantas |
| --- | --- | --- | --- |
| `agente_gemelo_15V.mat` | Saturación de 15 V, primeras pruebas | semilla 2, episodio 900 | 214.8 (las otras semillas: 222.0 y 223.8) |
| `agente_gemelo_24V.mat` | Saturación de 24 V, prueba final | semilla 1, episodio 750 | 205.7 (las otras: 239.3 y 267.9) |

![Curvas de entrenamiento](../assets/img/gemelo_entrenamiento.png)

### Comparación en el gemelo nominal

{% include tablas/gemelo_metricas.md %}

![Seguimiento con 15 V](../assets/img/gemelo_seguimiento_15V.png)
![Seguimiento con 24 V](../assets/img/gemelo_seguimiento_24V.png)
![Perturbación de par con 15 V](../assets/img/gemelo_perturbacion_par_15V.png)

Lectura de la tabla, con el gemelo nominal:

- **El RE+I sigue mejor la referencia.** En seguimiento su IAE es 15 a 17 % menor (108.5 contra 127.4 con 15 V; 101.6 contra 123.0 con 24 V), su error estacionario es de 0.2° a 0.4° contra 0.5° del DQN, y rechaza las perturbaciones con 40 a 60 % menos IAE.
- **El DQN sobrepasa menos y gasta menos.** Sobrepaso de 18 a 21 % contra 26 a 28 %; esfuerzo de control 23 % menor con 15 V y 70 % menor con 24 V.
- **El DQN cuida los motores.** La corriente RMS estimada por motor es 0.45 A con 15 V y 0.37 A con 24 V. El RE+I pide 0.59 A con 15 V y 1.07 A con 24 V, el doble de los 0.5 A continuos del amplificador: su ganancia de velocidad (106 V s/rad) convierte cada cuenta del encoder en un salto de 4.6 V y con 24 V conmuta de tope a tope.
- **Los agentes anteriores no sirven para el Aero 2.** Entrenados con el Cuadro 3, en el gemelo quedan con 1.4° a 1.6° de error y 45 a 60 % de sobrepaso con 15 V, y con 24 V oscilan sin asentarse (10° de error, 185 % de sobrepaso). No hay que desplegarlos con 24 V.

{: .nota }
La corriente es una estimación con el modelo del sensor ajustado en estado estable; sirve para comparar controladores, no como valor exacto. En la planta real se mide con la gráfica `Corriente_motores`.

### Robustez de ±2 %

Variación de ±2 % en $$J_p$$, $$D_p$$, $$K_{sp}$$ y el coeficiente de empuje (las 81 combinaciones), como pide el enunciado.

{% include tablas/gemelo_robustez_2pct.md %}

![Robustez de ±2 %](../assets/img/gemelo_rob_2pct.png)

### Plantas que el agente no vio

40 plantas sorteadas con otra semilla dentro de los rangos de entrenamiento y 40 con rangos 30 % más anchos.

{% include tablas/gemelo_robustez_plantas.md %}

![Plantas no vistas](../assets/img/gemelo_rob_plantas.png)

- **±2 %**: el IAE del DQN cambia entre −2.3 % y +4.0 % con 15 V y entre −5.9 % y +2.2 % con 24 V; el del RE+I, entre −2.1 % y +2.7 %. Ninguno de los dos activa el paro. El peor error estacionario del DQN sube a 1.4° (15 V) y 2.0° (24 V).
- **Plantas no vistas con 15 V**: el RE+I es mejor en mediana (55 contra 69) y en el peor caso (73 contra 83).
- **Plantas no vistas con 24 V**: las medianas son parecidas (67 contra 64), pero la cola del DQN es más corta: percentil 90 de 77 contra 97 y peor caso de 88 contra 102. Con rangos 30 % más anchos la diferencia crece (peor caso 91 contra 137).
- Ni el DQN del gemelo ni el RE+I activan el paro en ninguna corrida. Los agentes anteriores sí, con 24 V.

En resumen: con el gemelo sin calibrar, el DQN es un controlador seguro y suave pero menos preciso que el RE+I. La diferencia de precisión debería reducirse al recalibrar, porque los rangos de aleatorización se estrechan y el agente deja de entrenar para plantas que no existen.

## Recalibrar con los datos del laboratorio

```
python python/recalibrar_gemelo.py datos
python python/aero2_gemelo.py entrenar gemelo_15V 1 2 3
python python/aero2_gemelo.py entrenar gemelo_24V 1 2 3
python python/evaluar_gemelo.py todo
```

`recalibrar_gemelo.py` lee los `.mat` que escribe `guardar_corrida` y ajusta por etapas:

| Etapa | Datos | Parámetros |
| --- | --- | --- |
| Oscilación libre (ventanas de 7 s con los motores apagados) | E1, E4, P1 | $$K_{sp}$$, $$D_p$$, $$\tau_c$$ |
| Mapa estático (promedio por nivel) | E2, P2 | empuje por sentido ($$g_0$$, $$g_1$$), $$V_d$$ |
| Ventanas de 4 s alrededor de cada cambio de voltaje | E3, E1, E2 | $$J_{eq}$$, retardo, $$k_a$$ |
| Reposo | R0 o el inicio de cada corrida | ruido del encoder |
| Validación (no entra al ajuste) | E4 | FIT libre y en ventanas de 5 s |

Con solo P1 y P2 ajusta el péndulo y la ganancia total; lo demás se queda con el valor actual. La primera vez guarda la configuración anterior en `config/gemelo_aero2_documentacion.json`, escribe la nueva con rangos de aleatorización más estrechos y deja figuras `gemelo_recal_*.png`.

Ensayo con datos sintéticos (`python python/recalibrar_gemelo.py ensayo`): una planta «verdadera» distinta de la nominal, con ruido de empuje y de encoder, pasa por el mismo protocolo P1 a E4.

{% include tablas/ensayo_gemelo_recalibracion.md %}

![Ensayo: validación](../assets/img/ensayo_gemelo_recal_validacion.png)
![Ensayo: mapa estático](../assets/img/ensayo_gemelo_recal_mapa.png)

El empuje total por sentido se recupera con error de 2 %; `g0`, `g1` y `rinv` no se distinguen por separado con esta mezcla (solo importa su combinación). El retardo es el parámetro peor identificado porque el registro es de 10 ms.

### Escala de las señales de identificación

El empuje cuadrático también cambia la identificación: la pendiente a 8 V es varias veces la de 3 V. La regla lineal de `calibrar_senales` elegía una escala con la que E2 activaba el paro de 50° en el gemelo. La regla nueva usa el ángulo medido con 3 V y la curva del rotor para predecir el nivel más alto de E2 (máximo 28°) y el sobrepaso de E1 (máximo 40°).

## Bloque suelto de la red para Simulink

`python python/exportar_bloque.py` escribe cada red como una función de MATLAB con los pesos adentro (`matlab/bloque_red/red_dqn_15V.m` y `red_dqn_24V.m`). `crear_bloque_red` las convierte en bloques de Simulink (`bloque_red_dqn.slx`) que entran con las cuentas del encoder y la referencia en grados y salen con los dos voltajes; incluyen el paro a 50° y deciden cada 50 ms con un reloj interno. Sirven para pegarlos en cualquier modelo que ya corra en el Aero, sin el resto del repositorio. `probar_red` comprueba que la función da el mismo voltaje que el gemelo en 800 pasos (diferencia de 0 V). Los pasos están en `matlab/bloque_red/LEEME.md`.

## Primera prueba en el Aero real

{: .seguridad }
El agente nunca ha visto el Aero real. La primera corrida es para comprobar signos y paro, no para medir desempeño.

Antes de habilitar los motores:

1. Aero balanceado y **quieto** antes de arrancar QUARC: el encoder toma esa pose como cero.
2. `agente_desplegar = 'gemelo_15V'; modelo_despliegue = 'gemelo'; preparar_despliegue`. Debe decir «Saturación en hardware: 15 V».
3. Prueba de signos con `habilitar = 0`: al subir el frente con la mano, θ debe ser positivo.
4. Prueba del paro con `habilitar = 0`: al pasar de 50° la señal `paro` cambia a 1 y se queda.
5. Gráfica `Corriente_motores` abierta y 0.5 m libres alrededor.

Orden de las corridas con 15 V:

| Corrida | Qué mirar | Criterio para seguir |
| --- | --- | --- |
| RE+I, `seguimiento_suave` | Que +u suba el ángulo y el paro funcione con el lazo cerrado | Sigue los escalones sin paro |
| DQN 15 V, `seguimiento_suave` | Error estacionario, sobrepaso y forma del voltaje | Error menor de 2° al final de cada escalón, sin paro |
| DQN 15 V, `perturbacion_voltaje` | Que regrese después del empujón | Regresa en menos de 5 s |
| DQN 15 V, `seguimiento` (±30°) | Voltaje al sostener ±30° | Se sostiene sin saturar |

Criterios de paro (apagar con `habilitar = 0` o detener el modelo):

- El ángulo crece en vez de acercarse a la referencia en los primeros dos segundos: signo invertido.
- Oscilación que crece durante más de tres ciclos.
- Corriente por arriba de 0.5 A durante más de unos segundos, o por arriba de 1.5 A en cualquier momento.
- Voltaje pegado a ±15 V más de dos segundos.
- Motores a más de 50 °C.

Después, con todo validado: `Vsat_despliegue = 24; agente_desplegar = 'gemelo_24V'; modelo_despliegue = 'gemelo'; preparar_despliegue`.

### Cómo saber rápido si el gemelo se desvía

Estas tres mediciones salen de la primera corrida y se comparan con la tabla del mapa estático:

| Medición en el Aero real | Gemelo | Si sale distinto |
| --- | --- | --- |
| Voltaje promedio al sostener 15° | 6.2 V | Más voltaje: el empuje real es menor (`rinv` o `rho`). Menos: es mayor |
| Voltaje promedio al sostener 30° | 8.8 V | Igual que arriba; si pasa de 12 V el agente de 15 V queda corto |
| Periodo de la oscilación con los motores apagados | 6.1 s | Cambia $$K_{sp}$$ con el cuadrado: 6.7 s equivale a −17 % |

Si el voltaje para sostener 15° queda entre 5 y 8 V y el periodo entre 5.5 y 7 s, el Aero real está dentro de lo que el agente vio al entrenar. Fuera de eso, primero se recalibra y se reentrena.

## Qué tan confiable es

| Parte del gemelo | Confianza | Por qué |
| --- | --- | --- |
| Velocidad del rotor contra voltaje y su transitorio | Alta | Medido en un Aero 2 real, FIT 98.8 %; falta el efecto de la altitud |
| Ley cuadrática del empuje hacia adelante | Alta | Medida en un Aero 2 real, error menor de 0.3° |
| Inercia, brazo, encoder, límites eléctricos | Alta | Manual del Aero 2 |
| Rigidez $$K_{sp}$$ | Media | Depende de dónde estén las pesas de cada equipo; el periodo libre la da en un minuto |
| Amortiguamiento y fricción | Media | Medidos en otro equipo; cambian con el desgaste del pivote |
| Fluctuación del empuje | Media | Ajustada a la estadística de otro equipo |
| Efecto de la altitud (`rho`) | Media | Calculado, no medido |
| **Empuje en reversa (`rinv`)** | **Baja** | Sin datos; decide casi la mitad del par en la mezcla diferencial |
| Retardo del lazo | Baja | Estimado; depende de la PC y de QUARC |

## Archivos

| Archivo | Para qué |
| --- | --- |
| `config/gemelo_aero2.json` | Parámetros, fuentes, certeza, rangos de aleatorización y convenciones |
| `config/entrenamiento_gemelo_15V.json`, `..._24V.json` | Configuración de entrenamiento exportada desde `config_entrenamiento.m` |
| `python/aero2_gemelo.py` | Dinámica, entorno, lazo cerrado, entorno de Gymnasium (`crear_gym`) y entrenamiento |
| `python/calibrar_con_datos_publicos.py` | Ajuste a los datos reales de Milán |
| `python/recalibrar_gemelo.py` | Ajuste a los datos de nuestro laboratorio y ensayo sintético |
| `python/evaluar_gemelo.py` | Selección de agentes, comparación, robustez, figuras y tablas |
| `matlab/modelo/gemelo_*.m` | La misma dinámica en MATLAB; `parametros_aero2('gemelo')` |
| `matlab/modelo/verificar_gemelo.m` | Verificación cruzada con Python y con el bloque de QUARC |
| `matlab/despliegue/bloque_dqn.m` | Arma los parámetros del bloque para agentes de 4 o 5 entradas |
