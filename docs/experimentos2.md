---
title: Resultados en el Aero real
nav_order: 7
---

# Resultados en el Aero real
{: .no_toc }

1. TOC
{:toc}

{: .importante }
Probamos la red r17 en el Aero real el 24 de noviembre, con los motores bien armados, y funcionó. Sin tocarlo, mantuvo cabeceo y guiñada dentro de ±1° de [0° 0°] en las dos corridas, sin paros. Aguantó un empujón de −11° en cabeceo y −10° en guiñada: el cabeceo regresó a ±1° en unos 4 s y la guiñada se quedó a 3°–4° de 0.

## Cómo corre en el Aero

El modelo de Simulink que usamos es `simulink/laboratorio/q_aero2_2dofVORPrueba2.slx` (MATLAB R2025b con QUARC, paso de 2 ms). La red va dentro de un bloque *MATLAB Function*:

```mermaid
flowchart LR
    E[HIL Read Encoder Timebase<br/>canales 2 y 3] -->|cuentas de cabeceo y guiñada| B[Aero2 DQN 2GDL]
    M[Constant 3<br/>modo] --> B
    R["Constant [0 0]<br/>referencia"] --> B
    B -->|V0 y V1| W[HIL Write Analog<br/>canales 0 y 1]
    B -->|registro| F[To Host File]
```

- Arranque: los encoders empiezan en 0, el bloque espera 1 s con los motores apagados y luego entra la red.
- Paro: si el cabeceo pasa de 40° o la guiñada de 250°, apaga los motores.
- Rearme: si después de un paro el Aero queda 1.5 s quieto cerca de 0, el control vuelve a entrar solo. Se ve en el [video](evidencias#video-en-el-laboratorio).
- Interruptor: el modo 0 apaga los motores y borra el paro; el modo 3 los vuelve a encender.

El código del bloque es idéntico al que probamos en simulación. Lo comprobamos con las corridas reales: al pasar las cuentas grabadas por la versión de Python del bloque, los voltajes salen iguales a los que se mandaron al Aero. Los pasos para correrlo están en el [manual de usuario](manual).

## Las corridas

{% include tablas/2gdl_lab_corridas.md %}

El RMS cuenta desde 5 s después de que arranca el control e incluye las perturbaciones con la mano. Los archivos están en `datos/laboratorio/`.

## Sostener [0 0] y aguantar un empujón

![Corrida con empujón](../assets/img/2gdl_lab_empujon.png)

| Momento | Cabeceo θ | Guiñada ψ |
| --- | --- | --- |
| Quieto, corrida de 36 s | RMS 0.3°, máximo 0.8° | RMS 0.1°, máximo 0.3° |
| Quieto, corrida con empujón (8 a 34 s) | entre −0.75° y +0.4° | entre +0.2° y +1.0° |
| Empujón a los 36 s | baja a −11.4° | baja a −10.2° |
| Después de soltarlo | cruza 0 a los ~2 s, se pasa a +2° y queda en ±1° a los ~4 s; en los últimos segundos baja hasta −2.7° | sube a −2.3° en ~2 s y se queda entre −3° y −4° |

Durante el empujón se cargaron las integrales del error de los dos ejes. La del cabeceo no se descarga del todo y por eso el cabeceo baja un poco al final. La de la guiñada tiene fuga para no pasarse al soltarla, y con 3° o 4° de error no junta fuerza suficiente para vencer la fricción seca. Es la mejora pendiente más clara.

## Lo que aprendimos de los motores volteados

Del 17 al 24 de noviembre los motores estuvieron volteados sin que lo supiéramos. Con ellos, la misma red dejaba oscilar el cabeceo de −13° a +5°. Al revisar el código con las cuentas grabadas vimos que el bloque hacía exactamente lo esperado, así que el problema tenía que estar en el Aero. Con los motores en su lugar, la red funcionó sin cambiarle nada.

![r17 con los motores volteados y bien armados](../assets/img/2gdl_lab_volteados_vs_bien.png)

## Real contra simulación

| | Simulación (manos simuladas) | Aero real |
| --- | --- | --- |
| Error medio quieto θ / ψ | 0.40° / 0.53° | 0.27° / 0.08° |
| Cabeceo después de un empujón (dentro de ±3°) | 3.7 s | ~2 s |
| Guiñada después de un empujón | 4.2 s hasta ±8°, luego a 2°–3° de 0 | ~2 s hasta −2.3°, luego a 3°–4° de 0 |
| Paros | ninguno | ninguno |

La simulación predijo bien lo importante: sin paros, regreso del cabeceo en pocos segundos y un residuo de unos grados en la guiñada. Las diferencias se explican porque la fricción de la guiñada y el acoplamiento entre rotores se identificaron con los motores volteados.
