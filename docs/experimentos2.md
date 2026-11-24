---
title: Resultados en el Aero real (2 GDL)
nav_order: 7
---

# El DQN en el Aero 2 real como helicóptero
{: .no_toc }

1. TOC
{:toc}

{: .importante }
**Resultado final.** Con el Aero bien armado, la red **r17** sostiene cabeceo y guiñada en [0° 0°] dentro de **±1°** sin ningún paro. Después de un empujón de −11° en cabeceo y −10° en guiñada al mismo tiempo, el cabeceo cruza 0 a los **~2 s** de soltarlo, se pasa hasta +2° y queda dentro de ±1° a los ~4 s. La guiñada vuelve hasta −2.3° en unos 2 s, pero ahí se queda (−3° a −4°) hasta el final de la corrida.

## Modelo de Simulink final

El modelo con el que se hicieron las corridas finales es `simulink/laboratorio/q_aero2_2dofVORPrueba2.slx` (MATLAB R2025b con QUARC, tarjeta `quanser_aero2_usb`, paso fijo de 2 ms con `ode1` y tiempo final infinito).

```mermaid
flowchart LR
    E[HIL Read Encoder Timebase<br/>canales 2 y 3] -->|cuentas de cabeceo| B[Aero2 DQN 2GDL]
    E -->|cuentas de guiñada| B
    M[Constant 3<br/>modo] --> B
    R["Constant [0 0]<br/>ref_manual"] --> B
    B -->|V0_V1| D[Demux] --> W[HIL Write Analog<br/>canales 0 y 1]
    B -->|registro| F[To Host File<br/>variable data]
    B -->|registro| S[Scope]
```

| Bloque | Ajuste |
| --- | --- |
| *HIL Initialize* | Aero 2 por USB; salidas analógicas de ±24 V (el bloque las limita a ±12 V); los encoders empiezan en 0 al arrancar |
| *HIL Read Encoder Timebase* | Canales 2 (cabeceo) y 3 (guiñada). Las cuentas crudas van directo al bloque, antes de las ganancias a radianes |
| **Aero2 DQN 2GDL** | El *MATLAB Function* con la red r17. Es **idéntico, carácter por carácter**, a `matlab/bloque_2gdl/aero2_dqn_2gdl.m` del repositorio: `signo_guinada = 1`, `vref_cab = 15`, `fy = 0.9875` |
| `modo` | *Constant* en 3: sostener lo que diga `ref_manual` |
| `ref_manual` | *Constant* `[0 0]` |
| *To Host File* | Guarda las 11 filas de `data`: tiempo y las 10 señales del registro (ver el [manual](manual#qué-trae-el-archivo-que-se-guarda)) |

{: .nota }
Las dos corridas finales se grabaron con este modelo. Al repetir las cuentas de encoder grabadas en la copia de Python del bloque, los voltajes calculados coinciden al 100 % con los que se mandaron al Aero (diferencia de 0 V), así que lo que corrió en el laboratorio es exactamente la red entrenada (`python/analisis/reproducir_corrida_lab.py`).

## Todas las corridas en 2 GDL

{% include tablas/2gdl_lab_corridas.md %}

El RMS cuenta desde 5 s después de que arranca el control e **incluye las perturbaciones con la mano**. Los archivos están en `datos/laboratorio/`, en el mismo orden: `lab_17nov_EXP2_manual_dqn_01.mat`, `lab_17nov_EXP2_dqn_final_01.mat`, `lab_24nov_EXP2_dqn_final_r17_motores_volteados.mat`, `lab_24nov_EXP2_r17_motoresbien_sostener.mat` y `lab_24nov_EXP2_r17_motoresbien_empujon.mat`.

## Lo que pasó con los motores volteados

Del 17 al 24 de noviembre, los dos motores del Aero estaban **volteados** (lo encontró el equipo el 24 nov). Todo lo que se identificó en esas sesiones, la guiñada incluida, describe un Aero mal armado. Por eso:

- El 17 nov, la red r8 sostuvo el cabeceo en ±1.5° mientras nadie la tocaba, pero con perturbaciones la guiñada se atoró lejos de 0.
- El 24 nov, la red r17 (entrenada con el gemelo identificado el 17 nov) dejó la guiñada en ±2.5°, pero el cabeceo osciló de −13° a +5° con un periodo de unos 12 s.

Al repetir las cuentas de esa corrida en el bloque de Python, los voltajes coincidieron exactamente: el código y el modelo de Simulink estaban bien. El problema era la planta. Con los motores en su lugar, **la misma red, sin cambiar nada**, se quedó en [0 0]:

![r17 con los motores volteados y bien armados](../assets/img/2gdl_lab_volteados_vs_bien.png)

## Sostener [0 0] y aguantar un empujón

![Corrida con empujón](../assets/img/2gdl_lab_empujon.png)

| Fase | Cabeceo θ | Guiñada ψ |
| --- | --- | --- |
| Sostener sin tocarlo (corrida 2, 36 s) | RMS 0.3°, máximo 0.8° | RMS 0.1°, máximo 0.3° |
| Sostener sin tocarlo (corrida 1, de 8 a 34 s) | entre −0.75° y +0.4° | entre +0.2° y +1.0° |
| Empujón a los 36 s | baja a −11.4° | baja a −10.2° |
| Después de soltarlo | cruza 0 a los ~2 s, se pasa a +2° y queda en ±1° a los ~4 s | sube a −2.3° en unos 2 s y se queda entre −3° y −4° |

**Por qué la guiñada no termina de regresar.** El bloque reconstruye los estados internos de la red a partir de las cuentas grabadas:

1. Durante el empujón, los dos integradores del error se cargan. La integral del cabeceo pasa de 0.6 a 2.3 (en la escala que ve la red, con tope en 3) y no se descarga, porque el cabeceo se queda un poco abajo de 0.
2. La integral de la guiñada tiene una **fuga** de 4 s (`fy = 0.9875`) que se puso para que no se cargara de más mientras alguien la sostiene. Con un error de 3° a 4°, esa integral se estabiliza en 0.4–0.5: no alcanza para vencer la fricción seca de la guiñada.
3. Al sostener, los dos rotores trabajan uno contra otro: en la corrida 1, $$V_0 \approx -2.5$$ V y $$V_1 \approx +4$$ V, y en la corrida 2, $$\approx +1$$ V y $$-1$$ V. El par de reacción de cada rotor compensa el efecto del otro, así que hay muchas combinaciones de voltaje que dejan quieto al Aero.

## Real contra gemelo

| | Gemelo (manos simuladas) | Aero real |
| --- | --- | --- |
| Error medio quieto θ / ψ | 0.40° / 0.53° | 0.27° / 0.08° (corrida 2); 0.22° / 0.54° (corrida 1) |
| Cabeceo después de un empujón (dentro de ±3°) | 3.7 s | ~2 s |
| Guiñada después de un empujón | 4.2 s hasta quedar dentro de ±8°; después se queda a 2°–3° de 0 | ~2 s hasta −2.3°; después se queda a 3°–4° de 0 |
| Paros | ninguno | ninguno |

El gemelo predijo bien que la red aguantaría sin paros, que el cabeceo regresaría en pocos segundos y que la guiñada se quedaría unos grados lejos de 0 después de una perturbación (en el gemelo, 2°–3°). En el Aero real el cabeceo fue más rápido y el residuo de guiñada un poco mayor. Las diferencias son de esperarse: la fricción de la guiñada y el acoplamiento entre rotores se identificaron con el Aero mal armado.

## Lo que falta para cerrar la brecha

1. **Volver a identificar con los motores bien.** Con escalones de ±4 V en cada motor (bloque de voltaje manual) se ajusta otra vez la guiñada y el acoplamiento entre rotores.
2. **Antiwindup en el bloque.** Congelar las integrales mientras el error es grande, o reentrenar con el gemelo nuevo para que la red aprenda a terminar de regresar la guiñada.
3. **El LQR+I en el Aero real.** Se resintonizó con el gemelo (ver [resultados de 2 GDL](resultados2)), pero no se probó en el laboratorio. Su bloque, `aero2_lqr_2gdl`, tiene las mismas entradas y salidas que el de la red.
