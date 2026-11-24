---
title: Implementación en el Aero (2 GDL)
nav_order: 6
---

# Bloque todo en uno para el Aero 2 como helicóptero
{: .no_toc }

1. TOC
{:toc}

{: .nota }
Para correrlo paso a paso, sin entrar en detalles, está el [manual de usuario](manual). El modelo final del laboratorio se describe en [resultados en el Aero real](experimentos2#modelo-de-simulink-final).

## Qué es

`matlab/bloque_2gdl/crear_bloque_2gdl.m` arma `bloque_2gdl.slx` con tres bloques que tienen **las mismas 4 entradas y 2 salidas**, así que se cambia uno por otro sin recablear:

| Bloque | Qué hace |
| --- | --- |
| **Aero2 DQN 2GDL** | La red r17 entrenada en el gemelo. Decide los dos voltajes cada 50 ms |
| **Aero2 LQR+I 2GDL** | El controlador clásico de comparación, con la misma lógica de arranque, escenarios, paro y rearme |
| **Aero2 voltaje manual** | Manda los voltajes que escribes en `ref_manual` (máximo 10 V). Sirve para revisar el armado y para identificar |

Adentro de cada uno hay un *MATLAB Function* con los números escritos (pesos de la red o ganancias del LQR) y un reloj. El modelo de Quanser corre a 2 ms y el bloque decide cada 50 ms. Los archivos `aero2_dqn_2gdl.m`, `aero2_lqr_2gdl.m` y `aero2_manual_2gdl.m` los genera `python/bloque_2gdl.py`; el de la red es idéntico, carácter por carácter, al que está dentro de `simulink/laboratorio/q_aero2_2dofVORPrueba2.slx`.

## Conexiones

| Puerto | Qué es | Conexión |
| --- | --- | --- |
| `cuentas_cab` | Cuentas crudas del encoder de cabeceo | Puerto marcado **2** del *HIL Read Encoder Timebase*, antes de la ganancia a radianes |
| `cuentas_gui` | Cuentas crudas del encoder de guiñada | Puerto marcado **3**, antes de la ganancia |
| `modo` | 0 apagado, 1 cambios de referencia, 2 perturbaciones, 3 referencias manuales | *Constant* (en el modelo final, 3), o un *Manual Switch* entre 3 y 0; se puede cambiar mientras corre |
| `ref_manual` | [cabeceo guiñada] en grados, solo en modo 3 (cabeceo limitado a ±20°) | *Constant* `[0 0]`; se puede cambiar mientras corre |
| `V0_V1` | Voltajes de los dos rotores | *Demux* de 2 → *HIL Write Analog* canales 0 y 1 |
| `registro` | θ, ψ, ref θ, ref ψ, V0, V1, modo, fase, paro, signo | *To Host File* y un *Scope* |

## Qué hace al correr

```mermaid
flowchart LR
    A[Fase 0<br/>1 s con los motores en 0] -->|signo_guinada = 1| C[Fase 2<br/>control con el escenario del modo]
    A -->|signo_guinada = 0| B[Fase 1<br/>detecta hacia dónde<br/>gira la guiñada]
    B --> C
    C -->|cabeceo > 40° o guiñada > 250°| P[Paro 1 o 2<br/>motores en 0]
    P -->|1.5 s cerca de 0 y quieto| C
    P -->|modo 0| A
    C -->|modo 0| A
```

**Arranque.** Los encoders empiezan en 0 al dar *Start*, así que el [0 0] es la posición en que estaba el Aero al arrancar. El bloque espera 1 s con los motores apagados y luego entra el control. En el Aero del laboratorio ya se sabe hacia dónde gira la guiñada con V1 > 0, así que el código trae `signo_guinada = 1` y se salta la detección.

**Referencias en rampa.** Cuando cambia la referencia (o cuando el control entra después de un paro), el bloque no la cambia de golpe: la mueve a 15°/s en cabeceo y 20°/s en guiñada (`vref_cab` y `vref_gui`). Con referencia [0 0] fija solo se nota cuando el control entra lejos de 0 (después de un paro o de un modo 0): en vez de pedir 0 de golpe, la referencia sale de donde está el Aero y llega a 0 a esa velocidad.

**Paro.** Si el cabeceo pasa de 40° (paro 1) o la guiñada de 250° desde el arranque (paro 2), los motores se apagan.

**Rearme automático.** Durante un paro 1 o 2, si el Aero se queda **1.5 s seguidos** con $$\lvert\theta\rvert < 10°$$, $$\lvert\dot\theta\rvert < 20°/s$$, $$\lvert\psi\rvert < 200°$$ y $$\lvert\dot\psi\rvert < 30°/s$$, el control vuelve a entrar solo, con las integrales en 0 y la referencia en rampa desde donde está. Se rearma hasta 20 veces por corrida. El paro 3 (la guiñada no se mueve en la detección) no se rearma.

**Interruptor.** `modo = 0` apaga los motores y borra cualquier paro; al regresar a 3, el control entra de inmediato con las integrales en 0. Se puede hacer con un *Manual Switch* entre dos *Constant* (3 y 0) o cambiando el valor del *Constant* mientras corre.

**Escenarios.**

| Modo | Referencias | Para qué |
| --- | --- | --- |
| 1 | Cada 8 s: cabeceo `[0 10 10 -10 -10 15 15 0 0]`°, guiñada `[0 0 40 40 -40 -40 0 0 0]`° (72 s) | Cambios de referencia en los dos ejes |
| 2 | Cabeceo 10°, guiñada 20°; +2.5 V extra en V0 de 20 a 23 s y en V1 de 40 a 43 s | Perturbaciones repetibles |
| 3 | Las de `ref_manual` | Mantenerse donde se le diga; con `[0 0]` es la demostración |

## Verificación

- `probar_bloque_2gdl` corre el código de los bloques fuera de Simulink, a 2 ms, con cuentas grabadas del gemelo, y lo compara con la versión en Python. También revisa que el paro se quede puesto mientras el cabeceo sigue en 50°, que se rearme 1.55 s después de volver a 0, que el modo 0 reinicie el control y que apague los motores.
- `verificar_gemelo2` cierra el lazo en MATLAB con el gemelo y el código del bloque, y lo compara con Python.
- Con el Aero real: las cuentas grabadas en el laboratorio, pasadas por la copia de Python del bloque, dan exactamente los voltajes que se mandaron (`python/analisis/reproducir_corrida_lab.py`).

{% include tablas/2gdl_verificacion.md %}

## Después de cada corrida

`ver_corrida_2gdl('EXP2_r17_01.mat')` grafica θ, ψ, sus velocidades, los voltajes y el estado del bloque, encima de lo que hace el gemelo con el mismo controlador y el mismo escenario, e imprime el IAE, el error final y el voltaje RMS. Si hubo paro, dice cuál.
