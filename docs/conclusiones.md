---
title: Conclusiones
nav_order: 9
---

# Conclusiones
{: .no_toc }

1. TOC
{:toc}

## Qué logramos

Un solo agente DQN controla a la vez el cabeceo y la guiñada del Aero 2 armado como helicóptero. Se entrenó solo en simulación y funcionó en el Aero real sin reentrenarlo: con los motores bien armados y sin tocarlo, mantuvo cabeceo y guiñada dentro de ±1° de [0° 0°], sin paros, y aguantó un empujón en los dos ejes. El bloque que corrió en el laboratorio es el mismo código que probamos en simulación.

## La red contra el LQR+I

En simulación, con el mismo bloque, la misma saturación y las mismas perturbaciones:

| | DQN r17 | LQR+I |
| --- | --- | --- |
| Cabeceo tras un empujón o tras soltarlo | 3.7 a 4.1 s | 5.6 a 6.0 s |
| Guiñada tras un empujón o tras soltarla | 4.0 a 4.2 s | 3.6 a 3.7 s |
| Error quieto θ / ψ | 0.40° / 0.53° | 0.98° / 0.01° |
| Paros en 30 plantas nuevas | 0 | 6 |
| Cambio del IAE con ±2 % (medio / máximo) | 5.0 % / 13 % | 0.7 % / 1.9 % |
| Perturbaciones de voltaje, IAE θ / ψ | 301 / 167 ° s | 107 / 117 ° s |

La red es mejor en lo que se le entrenó: regresar rápido después de una perturbación y no perder el control cuando la planta cambia mucho. El LQR+I es mejor en lo que da su estructura: su integrador lleva la guiñada a 0 exacto, rechaza mejor una perturbación constante y casi no cambia con variaciones pequeñas de la planta.

## Efecto de las variaciones de ±2 %

Con ±2 % en $$J_p, K_{sp}, D_p, J_{y0}, D_y, g_0$$ y $$g_1$$ (54 casos), ninguno de los dos pierde el control. El desempeño de la red cambia más (hasta 13 % en el IAE) porque elige entre 49 acciones: un cambio chico en la planta hace que en algún instante tome otra acción y la trayectoria se separa. Aun así siempre regresa a [0 0].

## Brecha entre simulación y realidad

1. El armado físico fue la brecha más grande. Con los motores volteados la red parecía fallar; con los motores en su lugar funcionó igual que en simulación. Hay que revisar el armado antes de identificar y al inicio de cada sesión.
2. Repetir las cuentas grabadas en la versión de Python del bloque separó en minutos un error de código de un problema de la planta.
3. Identificar bien la planta ayudó más que aleatorizar mucho: con rangos muy anchos la red se volvía tímida; con la guiñada identificada y rangos angostos regresó rápido.
4. El gemelo necesitaba cosas que al principio no tenía: los topes del cabeceo y la fricción seca de la guiñada, que es la que deja el residuo de 3°–4°.

## Recompensa, acciones y aleatorización frente a la reubicación de polos

En el control por variables de estado, el desempeño sale del modelo lineal: se eligen los polos (o los pesos del LQR) y las ganancias quedan fijas. Funciona muy bien cerca del punto de diseño y se degrada cuando la planta se aleja de ese modelo, como en las plantas donde el LQR+I llegó al paro.

Con DQN, el desempeño sale de tres decisiones:

- La recompensa define qué es "bueno": las campanas dan la precisión, los términos de esfuerzo evitan voltajes bruscos y la recompensa por avanzar acelera el regreso. Cambiarla cambió el comportamiento más que cualquier hiperparámetro.
- La discretización de las acciones: con incrementos de 7 niveles por motor la red logra voltajes finos con solo 49 acciones, pero eso mismo la hace sensible a cambios pequeños de la planta.
- La aleatorización de dominio: entrenar con muchas plantas le dio robustez ante cambios grandes (cero paros en 30 plantas nuevas) sin rediseñar nada, a cambio de un error quieto un poco mayor.

## Qué falta

- Volver a identificar el gemelo con los motores bien armados.
- Quitar el residuo de guiñada después de un empujón, con antiwindup en el bloque o reentrenando con el gemelo nuevo.
- Correr el LQR+I en el Aero real para tener la comparación también en la planta.

## Relación con los objetivos del curso

- Trabajo en equipo: roles con responsable y revisor en el [plan](plan) y registro en la [bitácora](bitacora).
- Modelo no lineal identificado y validado con corridas del Aero ([modelo](gemelo2)).
- MDP justificado: estado con integrales, acciones incrementales y recompensa ([agente](agente2)).
- Entrenamiento en simulación y transferencia a la planta real ([resultados reales](experimentos2)).
- Análisis crítico frente a un controlador clásico ([resultados en simulación](resultados2)).
- Comunicación: este sitio y el [manual de usuario](manual).
