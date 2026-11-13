---
title: Modelo no lineal
nav_order: 3
parent: "Etapa 1: cabeceo (1 GDL)"
---

# Modelo no lineal del cabeceo
{: .no_toc }

1. TOC
{:toc}

{: .importante }
Esta página describe el modelo del Cuadro 3 con el que empezó el proyecto. Desde el 12 de noviembre el entrenamiento usa el [gemelo digital propio](gemelo), que modela cada rotor por separado, el empuje cuadrático y la fluctuación del empuje, y está ajustado a mediciones de un Aero 2 real.

## Por qué un modelo propio y no el gemelo digital

El enunciado permite entrenar sobre el gemelo digital de Quanser o sobre el modelo no lineal propuesto. El gemelo digital no funcionó en las computadoras del CPB05, y además el modelo propio tiene ventajas para este proyecto:

- **Es transparente**: cada término tiene un significado físico y un experimento que lo mide.
- **Permite el análisis de robustez que pide el enunciado**: variar $$J_p, D_p, K_{sp}, K_p, V_{max}$$ un ±2 % es cambiar un número; en un gemelo cerrado no lo es.
- **Permite aleatorización de dominio**: el entorno muestrea una planta distinta en cada episodio.
- **Es rápido**: el entorno es una función de MATLAB (`rlFunctionEnv`) y entrena sin Simulink en el lazo, del orden de minutos por cada mil episodios.

El costo es que el modelo hay que **identificarlo y validarlo en el Aero real**, que es justo lo que pide el enunciado ([Identificación](identificacion)).

## Ecuaciones

Con la guiñada bloqueada, la dinámica de cabeceo es la ecuación (8) del enunciado, extendida con la dinámica del rotor, la fricción de Coulomb y la característica no lineal del rotor:

$$
J_p\,\ddot\theta + D_p\,\dot\theta + K_{sp}\sin\theta + \tau_c \tanh\!\left(\frac{\dot\theta}{0.02}\right) = \tau_r + \tau_d
$$

$$
\tau_m\,\dot\tau_r = \tau_{ss}(u) - \tau_r
$$

La característica estática par-voltaje separa los dos sentidos de giro, con zona muerta, curvatura y saturación:

$$
\tau_{ss}(u) = K_+\left[(1-c_+)\,v_+ + c_+\frac{v_+^2}{V_{max}}\right] - K_-\left[(1-c_-)\,v_- + c_-\frac{v_-^2}{V_{max}}\right]
$$

$$
v_+ = \max(\bar u - d_+,\,0), \qquad v_- = \max(-\bar u - d_-,\,0), \qquad \bar u = \operatorname{sat}_{\pm V_{max}}(u)
$$

| Símbolo | Significado | Cómo se obtiene |
| --- | --- | --- |
| $$J_p$$ | Momento de inercia en cabeceo | Cuadro 3 (dato de Quanser); no es identificable por separado, ver abajo |
| $$D_p$$ | Amortiguamiento viscoso | E1, oscilación libre |
| $$K_{sp}$$ | Par restaurador del centro de masa ($$K_{sp}\sin\theta$$) | E1, oscilación libre |
| $$\tau_c$$ | Fricción de Coulomb del pivote | E1, forma de la envolvente de decaimiento |
| $$K_\pm,\ d_\pm,\ c_\pm$$ | Ganancia, zona muerta y curvatura de cada sentido | E2, mapa estático |
| $$\tau_m$$ | Constante de tiempo del conjunto motor-hélice | E3, transitorios después de cada escalón |
| $$V_{max}$$ | Saturación del amplificador | 24 V (QUARC: rango de las salidas analógicas) |

La curvatura $$c_\pm$$ existe porque el empuje de una hélice crece aproximadamente con el cuadrado de su velocidad; con $$c=0$$ el mapa es lineal con zona muerta y con $$c=1$$ es cuadrático. Cada sentido de giro tiene su propia ganancia porque las hélices no empujan igual en reversa.

### Actuación

El Aero 2 tiene dos motores. En la configuración de un grado de libertad se usan en modo diferencial: $$V_0 = u$$, $$V_1 = -u$$ (vector `hw.mezcla = [1; -1]`). El voltaje equivalente $$u$$ es la entrada del modelo y la acción del agente; si el equipo decide otra mezcla (por ejemplo, solo el rotor frontal) basta con cambiar `hw.mezcla` y **repetir la identificación**, porque $$\tau_{ss}(u)$$ se mide con la misma mezcla que después se usa para controlar.

### Medición

El encoder de cabeceo del Aero 2 tiene 2880 cuentas por vuelta en cuadratura, es decir $$q = 2\pi/2880$$ rad (0.125°). El modelo cuantiza el ángulo igual que el encoder y el controlador estima la velocidad con una diferencia hacia atrás a 20 Hz:

$$
\hat{\dot\theta}_k = \frac{\theta^{q}_k - \theta^{q}_{k-1}}{T_s}
$$

Así, el agente entrena con el mismo ruido de cuantización que verá en la planta real, y el bloque desplegado en QUARC usa exactamente el mismo estimador.

### Integración numérica

`aero2_paso.m` aplica la acción con retención de orden cero durante $$T_s$$ y avanza con Runge-Kutta 4 en 5 subpasos; la dinámica del rotor se integra con su solución exponencial exacta dentro de cada subpaso. El mismo código se usa en el entrenamiento, en la evaluación y en la identificación.

## Lo que dice el Cuadro 3

Con los valores nominales ($$J_p = 0.0219$$, $$D_p = 0.0071$$, $$K_{sp} = 0.0375$$, $$K_p = 0.0011$$, $$V_{max} = 24$$):

| Cantidad | Expresión | Valor | Consecuencia para el control |
| --- | --- | --- | --- |
| Frecuencia natural | $$\omega_n = \sqrt{K_{sp}/J_p}$$ | 1.31 rad/s (periodo 4.8 s) | La planta es lenta: $$T_s = 0.05$$ s da ~96 muestras por periodo |
| Amortiguamiento | $$\zeta = D_p / (2\sqrt{K_{sp}J_p})$$ | 0.124 | En lazo abierto oscila ~25 s; hace falta inyectar amortiguamiento |
| Ganancia estática | $$K_p/K_{sp}$$ | 1.68 °/V | 0.1 V de resolución equivalen a 0.17° |
| Aceleración máxima en $$\theta=0$$ | $$K_p V_{max}/J_p$$ | 1.2 rad/s² | Escalones grandes saturan cualquier controlador razonable |
| Ángulo máximo sostenible | $$\arcsin(K_p V_{max}/K_{sp})$$ | 44.7° | Por eso las referencias se limitan a ±30° |

Voltaje necesario para sostener un ángulo ($$u = K_{sp}\sin\theta/K_p$$):

| $$\theta$$ | 10° | 15° | 20° | 30° | 40° |
| --- | --- | --- | --- | --- | --- |
| $$u$$ [V] | 5.9 | 8.8 | 11.7 | 17.0 | 21.9 |

{: .seguridad }
Con la saturación inicial de 15 V solo se pueden sostener ángulos de hasta ≈ 26°. Las primeras pruebas en la planta usan el escenario `seguimiento_suave` (±15°); los escenarios de ±30° se corren hasta subir `hw.Vsat` a 24 V.

## Lo que dice Quanser del Aero 2

El Cuadro 3 del enunciado coincide con los parámetros del **Quanser Aero de primera generación** (por ejemplo, $$J_\theta = 0.0219$$ kg m² en el [curso AE4610 de Georgia Tech](https://gtae.gitbook.io/ae4610/archive/aero-lqr/2-dof-helicopter)). El laboratorio tiene un **Aero 2**, que es otro equipo. Su documentación oficial está en el repositorio [Quanser Academic Resources](https://github.com/quanser/Quanser_Academic_Resources) y en la [referencia de QUARC para `quanser_aero2_usb`](https://docs.quanser.com/quarc/documentation/quanser_aero2_usb.html):

| Dato | Aero 2 | Fuente |
| --- | --- | --- |
| Inercia de cabeceo $$J_p$$ | 0.0232 kg m² (CAD) | Manual del Aero 2, tabla 2 |
| Masa del cuerpo $$M_b$$ / bajada del centro de masa $$D_m$$ | 1.07 kg / 2.4 mm | Manual y `aero2_parameters.m` |
| Distancia del pivote a cada hélice $$D_t$$ | 0.167 m | `aero2_parameters.m` |
| Rigidez $$K_{sp}$$ / amortiguamiento $$D_p$$ en 1 GDL | 0.0204 N m/rad / 0.00104 N m s/rad | Live script del laboratorio de control PID de Quanser |
| Empuje por velocidad del rotor $$K_{pp}$$ | 2.52e-4 N/(rad/s) | Mismo live script |
| Velocidad del rotor | ~1800 rpm con 15 V (12.6 rad/s por volt); el laboratorio de control de velocidad usa 19 rad/s por volt, que no coincide con las mediciones reales ([gemelo](gemelo#lo-que-no-cuadra-en-la-documentación)) | Procedimiento de interfaz de hardware |
| Motores | 18 V nominales, 0.54 A nominal, 8.4 Ω | Manual, tabla 2 |
| Amplificador | ±18 V recomendado, ±24 V máximo, 0.5 A continuos, 2 A pico | Manual, tabla 2 |
| Encoders | 0 y 1: motores (2048 cuentas); **2: cabeceo (2880)**; 3: guiñada (4096) | Manual y driver `pal/products/aero2.py` |
| E/S | Salidas analógicas 0 y 1: motores; salidas digitales 0 y 1: habilitación (alto = habilitado); entradas analógicas 0 y 1: corriente (±3 A) | Referencia de QUARC |

Con esos valores:

| Cantidad | Cuadro 3 | Aero 2 (Quanser) |
| --- | --- | --- |
| Frecuencia natural $$\sqrt{K_{sp}/J_p}$$ | 1.31 rad/s (4.8 s) | 0.94 rad/s (6.7 s) |
| Amortiguamiento $$\zeta$$ | 0.124 | 0.024 |
| Constante de decaimiento en lazo abierto $$1/(\zeta\omega_n)$$ | 6 s | 45 s |
| Ganancia estática | 1.7 °/V | ~3 °/V (con los dos rotores en diferencial y ~12.6 rad/s por volt) |
| Voltaje para sostener 30° | 17 V | ~10 V |

Consecuencias para el proyecto:

- El Aero 2 es casi **cinco veces menos amortiguado** que el modelo del Cuadro 3: un escalón sobrepasa casi al doble y la oscilación tarda ~45 s en apagarse. Las señales de identificación se rediseñaron por eso ([Identificación](identificacion#diseño-para-una-planta-poco-amortiguada)).
- Para el control, inyectar amortiguamiento es todavía más importante; el agente y el RE+I se reentrenan y rediseñan con el modelo identificado.
- El análisis de robustez de ±2 % se sigue haciendo sobre el Cuadro 3, como pide el enunciado.
- En sus propios ejemplos de un grado de libertad, Quanser manda cada rotor solo en su sentido de empuje (0 a 24 V) con un lazo de velocidad por rotor. Este proyecto usa el modo diferencial ($$V_0 = u$$, $$V_1 = -u$$): también es válido, pero una hélice gira en reversa, y por eso el mapa del rotor tiene ganancia y zona muerta distintas por sentido.

## Lineal contra no lineal

El modelo lineal (7) sirve para diseñar el controlador de referencia, pero para entrenar no basta:

- $$\sin 30° = 0.500$$ contra $$30° = 0.524$$ rad: el par restaurador real es 4.5 % menor que el lineal a 30°, y 10 % menor a 45°.
- La saturación de ±24 V se alcanza en casi cualquier escalón mayor a 10°.
- La zona muerta, la asimetría y la constante del rotor cambian el comportamiento cerca del equilibrio, que es donde se decide el error en estado estacionario.

El prototipo lo mostró con números: un agente entrenado sin estas no linealidades y probado sobre una planta que sí las tiene pasa de IAE 100 a 167 y su error estacionario crece de 0.18° a casi 1° (ver [MDP](mdp#estudio-preliminar-con-el-prototipo)). Por eso el orden del proyecto es **identificar primero y entrenar después**.
