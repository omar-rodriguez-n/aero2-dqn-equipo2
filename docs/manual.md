---
title: Manual de usuario
nav_order: 2
---

# Manual de usuario
{: .no_toc }

Para quien nunca ha visto el proyecto y tiene que correrlo en el laboratorio. No hace falta saber nada de redes neuronales.
{: .fs-5 .fw-300 }

1. TOC
{:toc}

## Qué hace

Das *Start*, el Aero espera un segundo y después se queda quieto, con la nariz derecha y apuntando a donde estaba al arrancar. Si lo empujas o lo detienes con la mano, regresa solo. La red ya viene dentro del modelo de Simulink; no hay que cargar nada aparte.

## Lo que necesitas

- Quanser Aero 2 armado como helicóptero de 2 GDL: rotor frontal horizontal (canal 0), rotor trasero vertical (canal 1) y la guiñada libre, sin el seguro.
- La computadora del laboratorio con MATLAB R2025b, Simulink y QUARC.
- El modelo `simulink/laboratorio/q_aero2_2dofVORPrueba2.slx`.

## Paso 1: revisa el armado

Compara el Aero con el manual de Quanser de la configuración de helicóptero: el rotor frontal horizontal, el trasero vertical, cada motor montado como indica el manual, la guiñada girando libre con la mano y nada cerca de las hélices.

{: .seguridad }
No te lo saltes. Del 17 al 24 de noviembre tuvimos los motores volteados y la red parecía fallar: el cabeceo oscilaba de −13° a +5°. Con los motores en su lugar, la misma red se quedó dentro de ±1°.

Si tienes dudas, prueba con el bloque Aero2 voltaje manual. Para tenerlo, corre `crear_bloque_2gdl` en `matlab/bloque_2gdl`; ponlo en lugar del bloque de la red, con las mismas conexiones y el modo en 3. En ese bloque, `ref_manual` son los voltajes [V0 V1]:

| Pones | Debe pasar |
| --- | --- |
| `[3 0]` | La nariz sube y el cabeceo en el *Scope* se vuelve positivo |
| `[0 6]` un par de segundos | El Aero gira y la guiñada en el *Scope* crece |

Si algo hace lo contrario, no corras la red: revisa el armado y los cables.

## Paso 2: conecta y abre el modelo

1. Conecta el USB del Aero y enciende su fuente. Las hélices no deben moverse todavía.
2. En MATLAB, ve a la carpeta del modelo (ahí se guarda tu corrida) y ábrelo.

```mermaid
flowchart LR
    E[HIL Read Encoder Timebase] -->|cuentas de cabeceo y guiñada| B[Aero2 DQN 2GDL<br/>aquí está la red]
    M[Constant 3<br/>modo] --> B
    R["Constant [0 0]<br/>a dónde ir"] --> B
    B -->|voltajes| W[HIL Write Analog<br/>los dos motores]
    B -->|registro| F[To Host File]
    B -->|registro| S[Scope]
```

No cambies nada, salvo el nombre del archivo del paso 3.

## Paso 3: cambia el nombre del archivo

Doble clic en *To Host File1* y escribe un nombre nuevo, por ejemplo `EXP2_r17_01dic_01.mat`. Deja la variable como `data`. Si no lo cambias, la corrida nueva borra la anterior.

## Paso 4: deja el Aero en su cero

Los ángulos se ponen en 0 en el momento en que arrancas, y la red siempre trata de regresar ahí. Antes de arrancar, deja el Aero quieto, con la nariz más o menos horizontal y apuntando hacia donde quieres el 0 de la guiñada.

## Paso 5: arranca

En la pestaña HARDWARE de Simulink, da clic en Monitor & Tune. La primera vez tarda unos minutos en compilar. Al arrancar, los motores esperan 1 s apagados y luego el Aero se queda quieto en [0 0].

Es normal que los motores suenen "nerviosos": la red cambia el voltaje cada 50 ms y a veces los dos motores trabajan uno contra otro.

## Paso 6: pruébalo

Empuja del cuerpo o de la punta del brazo, nunca cerca de las hélices.

| Prueba | Qué debe pasar (medido en el Aero real) |
| --- | --- |
| No lo toques 20 s | Cabeceo y guiñada dentro de ±1° |
| Baja la nariz unos 10°, gíralo unos 10° y suelta | El cabeceo regresa a ±1° en unos 4 s; la guiñada puede quedarse a 3°–4° de 0 |
| Detén la guiñada con la mano unos segundos y suelta | Regresa hacia 0 |
| Cambia el *Constant* `[0 0]` a `[5 20]` | Va despacio a 5° de cabeceo y 20° de guiñada |

## Paso 7: detén la corrida

Da clic en Stop. Los motores se apagan solos. Espera a que las hélices se detengan antes de tocar el Aero. Tu archivo `.mat` queda en la carpeta actual de MATLAB.

## Apagar sin detener (interruptor)

El modo 0 apaga los motores y borra cualquier paro; al regresar a 3, el control entra de inmediato.

- Lo fácil: mientras corre, doble clic en el *Constant* que dice 3, cámbialo a 0, y luego otra vez a 3.
- Con interruptor: agrega un *Manual Switch* (librería *Signal Routing*), conecta un *Constant* 3 arriba y un *Constant* 0 abajo, y su salida a la entrada `modo`. Doble clic en el interruptor cambia entre control y apagado.

## Si se apaga solo: paro y rearme

| Paro | Cuándo | Qué hacer |
| --- | --- | --- |
| 1 | El cabeceo pasa de 40° | Esperar el rearme, o modo 0 y luego 3 |
| 2 | La guiñada pasa de 250° desde donde arrancó | Igual que el paro 1 |

Rearme automático: si después de un paro acercas el Aero a 0 (cabeceo a menos de 10°, guiñada a menos de 200°) y lo dejas quieto 1.5 s, el control vuelve a entrar solo. Puede pasar hasta 20 veces por corrida.

## Ver tu corrida

Con las carpetas del repositorio:

```matlab
addpath('matlab/bloque_2gdl')
ver_corrida_2gdl('EXP2_r17_01dic_01.mat')
```

Sin nada del repositorio:

```matlab
load('EXP2_r17_01dic_01.mat')
t = data(1,:);
plot(t, data(2,:), t, data(3,:)), grid on
legend('cabeceo [°]', 'guiñada [°]'), xlabel('tiempo [s]')
```

### Qué trae el archivo que se guarda

La variable `data` tiene una muestra cada 2 ms y 11 filas: 1 tiempo [s]; 2 cabeceo θ [°]; 3 guiñada ψ [°]; 4 y 5 referencias de cabeceo y guiñada [°]; 6 y 7 voltajes V0 y V1 [V]; 8 modo; 9 fase (0 esperando, 2 controlando); 10 paro (0 normal, 1 cabeceo, 2 guiñada); 11 signo de la guiñada.

## Si pasa esto

| Lo que ves | Qué hacer |
| --- | --- |
| Error al compilar o no encuentra la tarjeta | Revisa el USB y que el Aero esté encendido; cierra y vuelve a abrir el modelo |
| Pasa más de 1 s y los motores no arrancan | Revisa que el *Constant* del modo esté en 3 y la fila de paro en el *Scope* |
| El cabeceo oscila lento, de −13° a +5°, cada ~12 s | Así se veía con los motores volteados: detén todo y revisa el paso 1 |
| La guiñada gira y gira | El motor trasero empuja al revés: detén todo y haz la prueba del paso 1 |
| El `.mat` no trae tu corrida | Usa un nombre nuevo cada vez y revisa la carpeta actual de MATLAB |

## Seguridad

{: .seguridad }
Nunca pongas las manos cerca de las hélices. No subas el límite de 12 V del código: la red se entrenó así. Para detener, Stop en Simulink; si Simulink no responde, apaga la fuente del Aero.

## Palabras que vas a oír

| Palabra | Qué es |
| --- | --- |
| Cabeceo (θ) | Subir o bajar la nariz |
| Guiñada (ψ) | Girar todo el Aero a la izquierda o a la derecha |
| DQN | Una red neuronal que aprende por prueba y error qué voltaje poner en cada situación |
| Gemelo digital | La simulación del Aero donde la red practicó |
| Paro y rearme | El apagado de seguridad y el regreso automático del control |
| LQR+I | El controlador clásico con el que comparamos la red |
