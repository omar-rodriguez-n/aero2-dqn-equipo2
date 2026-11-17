---
title: Implementación en el Aero (2 GDL)
nav_order: 6
---

# Bloque todo en uno para el Aero 2 como helicóptero
{: .no_toc }

1. TOC
{:toc}

## Qué es

`matlab/bloque_2gdl/crear_bloque_2gdl.m` arma `bloque_2gdl.slx` con tres bloques que tienen **las mismas 4 entradas y 2 salidas**, así que se cambia uno por otro sin recablear:

| Bloque | Qué hace |
| --- | --- |
| **Aero2 DQN 2GDL** | La red entrenada en el gemelo. Decide los dos voltajes cada 50 ms |
| **Aero2 LQR+I 2GDL** | El controlador clásico de comparación, con la misma lógica de arranque, escenarios y paro |
| **Aero2 voltaje manual** | Manda los voltajes que escribes en `ref_manual` (máximo 10 V). Solo para diagnóstico |

Adentro de cada uno hay un *MATLAB Function* con los números escritos (pesos de la red o ganancias del LQR) y un reloj. El modelo de Quanser corre a 2 ms y el bloque decide cada 50 ms.

## Conexiones

| Puerto | Qué es | Conexión |
| --- | --- | --- |
| `cuentas_cab` | Cuentas crudas del encoder de cabeceo | Puerto marcado **2** del *HIL Read Encoder Timebase*, antes de la ganancia a radianes |
| `cuentas_gui` | Cuentas crudas del encoder de guiñada | Puerto marcado **3**, antes de la ganancia |
| `modo` | 0 apagado, 1 cambios de referencia, 2 perturbaciones, 3 referencias manuales | *Constant*; se puede cambiar mientras corre |
| `ref_manual` | [cabeceo guiñada] en grados, solo en modo 3 (cabeceo limitado a ±20°) | *Constant* `[0 0]`; se puede cambiar mientras corre |
| `V0_V1` | Voltajes de los dos rotores | *Demux* de 2 → *HIL Write Analog* canales 0 y 1 |
| `registro` | θ, ψ, ref θ, ref ψ, V0, V1, modo, fase, paro, signo | *To Host File* y un *Scope* |

## Qué hace al correr

```mermaid
flowchart LR
    A[Fase 0<br/>1 s con los motores en 0] -->|signo_guinada = 0| B[Fase 1<br/>rotor trasero en reversa, 1 V/s<br/>frontal sostiene la nariz]
    A -->|signo ya fijado| C
    B -->|la guiñada se movió 8°| C[Fase 2<br/>control con el escenario de modo]
    B -->|12 V en los dos sentidos sin moverse| P[Paro 3]
    C -->|cabeceo > 40° o guiñada > 250°| Q[Paro 1 o 2]
```

**Detección del signo de la guiñada.** No se pudo medir hacia dónde gira la guiñada con voltaje positivo en el rotor trasero, ni el sentido del encoder. El bloque lo averigua solo: gira el rotor trasero en reversa cada vez más fuerte (1 V/s, hasta 12 V) mientras el frontal sostiene la nariz con un PD, y cuando la guiñada se mueve 8° define la guiñada positiva como el lado opuesto al que se movió. En reversa, el par de reacción del rotor trasero baja la nariz, y el rotor frontal la sostiene empujando hacia arriba, que es su sentido eficiente. Si con 12 V en reversa no se mueve en 4 s, prueba hacia adelante; si tampoco, activa el paro 3. En el gemelo nominal se mueve con unos 4 V a los 7 s, y con la fricción más alta del rango, con unos 7 a 8 V a los 10 u 11 s. Si ya se sabe el signo, `signo_guinada = 1` o `-1` al inicio del código se salta esa fase.

**Escenarios.**

| Modo | Referencias | Para qué |
| --- | --- | --- |
| 1 | Cada 8 s: cabeceo `[0 10 10 -10 -10 15 15 0 0]`°, guiñada `[0 0 40 40 -40 -40 0 0 0]`° (72 s) | Cambios de referencia en los dos ejes |
| 2 | Cabeceo 10°, guiñada 20°; +2.5 V extra en V0 de 20 a 23 s y en V1 de 40 a 43 s | Perturbaciones repetibles, el equivalente a un $$\tau_d$$ de 3 s |
| 3 | Las de `ref_manual` | Mantenerse donde se le diga |

Cambiar el modo mientras corre reinicia el escenario. Modo 0 apaga los motores sin perder el signo detectado.

## Verificación

- `probar_bloque_2gdl` corre el código de los bloques fuera de Simulink, a 2 ms, con cuentas grabadas del gemelo, y lo compara con la versión en Python: misma salida (0 V con la red, 10⁻¹⁴ V con el LQR+I), con el encoder de guiñada en los dos sentidos y en los tres modos; revisa también el paro y el modo 0.
- `crear_bloque_2gdl` repite la prueba dentro de Simulink.
- `verificar_gemelo2` cierra el lazo en MATLAB con el gemelo y el código del bloque, y lo compara con Python.

{% include tablas/2gdl_verificacion.md %}

## Después de cada corrida

`ver_corrida_2gdl('EXP2_seguimiento_dqn_01.mat')` grafica θ, ψ, sus velocidades, los voltajes y el estado del bloque, encima de lo que hace el gemelo con el mismo controlador y el mismo escenario, e imprime el IAE, el error final y el voltaje RMS. Si hubo paro, dice cuál.
