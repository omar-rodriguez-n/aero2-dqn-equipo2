---
title: Manual de usuario
nav_order: 1.5
---

# Manual de usuario: el Aero 2 con la red DQN, para dummies
{: .no_toc }

Si nunca has visto el proyecto y te toca correrlo en el laboratorio, esta página es para ti. No necesitas saber nada de redes neuronales. Sigue los pasos en orden.
{: .fs-5 .fw-300 }

1. TOC
{:toc}

---

## Qué hace, en una frase

Das *Start*, el Aero espera un segundo y después **se queda quieto, con la nariz derecha y apuntando a donde estaba al arrancar**. Si lo empujas o lo detienes con la mano, regresa solo.

Eso lo hace una red neuronal (la **red r17**) que aprendió a mover los dos motores practicando miles de veces en una simulación del Aero (el **gemelo digital**). La red ya viene metida en el modelo de Simulink: no tienes que cargar nada aparte.

## Resumen en 30 segundos

1. Arma el Aero como **helicóptero** y revisa que los motores estén bien puestos.
2. Conecta el USB y enciende la fuente del Aero.
3. Abre `q_aero2_2dofVORPrueba2.slx` en MATLAB.
4. Cámbiale el nombre al archivo donde se guarda la corrida.
5. Deja el Aero quieto, con la nariz derecha.
6. Pica **Monitor & Tune**.
7. Haz tus pruebas.
8. Pica **Stop** y espera a que las hélices se detengan.

Abajo está cada paso con detalle.

## Lo que necesitas

| Cosa | Detalle |
| --- | --- |
| Quanser Aero 2 | En configuración de **helicóptero de 2 GDL**: rotor frontal horizontal (mueve la nariz, canal 0) y rotor trasero vertical (gira el Aero, canal 1). La guiñada **libre**, sin el seguro |
| Computadora del laboratorio | MATLAB R2025b con Simulink y QUARC |
| Cable USB y fuente del Aero | Los que vienen con el equipo |
| El modelo | `simulink/laboratorio/q_aero2_2dofVORPrueba2.slx`. Ya trae la red adentro |
| Opcional, para ver tus corridas | Las carpetas `matlab/bloque_2gdl` y `matlab/gemelo2` del repositorio |

## Paso 1: arma el Aero y revisa los motores

{: .seguridad }
**Esto no es opcional.** Del 17 al 24 de noviembre tuvimos los motores volteados y no nos dimos cuenta. La red se veía "rota": el cabeceo oscilaba solo de −13° a +5°. Era el armado. Con los motores bien puestos, la misma red se quedó quieta dentro de ±1°.

Revisa con el manual de Quanser de la configuración de helicóptero:

- [ ] El rotor **frontal** está **horizontal** (empuja hacia arriba o abajo y mueve la nariz).
- [ ] El rotor **trasero** está **vertical** (empuja de lado y hace girar todo el Aero).
- [ ] Cada motor está montado como lo indica el manual (no al revés).
- [ ] La guiñada gira libre con la mano, sin atorarse y sin el seguro puesto.
- [ ] No hay cables ni objetos cerca de las hélices.

**¿Tienes dudas del armado?** Haz esta prueba con el bloque **Aero2 voltaje manual**. Para tenerlo, corre `crear_bloque_2gdl` en la carpeta `matlab/bloque_2gdl` del repositorio: crea `bloque_2gdl.slx` con los tres bloques. Pon el de voltaje manual en lugar del de la red, con las mismas conexiones y el modo en 3. En ese bloque, `ref_manual` son los voltajes [V0 V1] (máximo 10 V):

| Pones | Debe pasar |
| --- | --- |
| `[3 0]` | La nariz **sube** y el cabeceo en el *Scope* se vuelve **positivo** |
| `[0 6]` por un par de segundos | El Aero **gira** y la guiñada en el *Scope* **crece** (positiva) |

Si algo hace lo contrario, **no corras la red**: revisa el armado y los cables de los motores.

## Paso 2: conecta y enciende

1. Conecta el cable USB del Aero a la computadora.
2. Conecta la fuente y enciende el Aero.
3. Las hélices **no** deben moverse todavía.

## Paso 3: abre el modelo

1. Abre MATLAB.
2. En la carpeta actual de MATLAB (*Current Folder*), ve a donde está `q_aero2_2dofVORPrueba2.slx`. Ahí también se va a guardar tu corrida.
3. Abre el modelo con doble clic.

Debes ver esto (no le cambies nada, salvo el nombre del archivo del paso 4):

```mermaid
flowchart LR
    E[HIL Read Encoder Timebase] -->|cuentas de cabeceo y guiñada| B[Aero2 DQN 2GDL<br/>aquí está la red]
    M[Constant 3<br/>modo] --> B
    R["Constant [0 0]<br/>a dónde ir"] --> B
    B -->|voltajes| W[Demux → HIL Write Analog<br/>los dos motores]
    B -->|registro| F[To Host File<br/>tu archivo .mat]
    B -->|registro| S[Scope]
```

| Lo que ves | Para qué sirve | ¿Lo toco? |
| --- | --- | --- |
| *HIL Initialize* | Le dice a QUARC que hay un Aero 2 por USB | No |
| *HIL Read Encoder Timebase* | Lee los ángulos y marca el ritmo (cada 2 ms) | No |
| **Aero2 DQN 2GDL** | La red. Decide los dos voltajes cada 50 ms | No |
| *Constant* **3** | El modo: 3 = "quédate donde te digo" | Solo para apagar (ver [el interruptor](#el-interruptor-apagar-sin-detener)) |
| *Constant* **[0 0]** | A dónde ir: [cabeceo guiñada] en grados | Puedes probar otros valores, con calma |
| *To Host File1* | Guarda la corrida en un `.mat` | **Sí**: cámbiale el nombre cada vez |
| *Scope* | Muestra las señales en vivo | Ábrelo para ver qué pasa |

## Paso 4: ponle nombre al archivo

1. Doble clic en el bloque *To Host File1*.
2. En el nombre del archivo escribe algo nuevo, por ejemplo `EXP2_r17_01dic_01.mat`.
3. Deja la variable como `data`.

{: .importante }
Si no le cambias el nombre, **la siguiente corrida borra la anterior**. Ahorita el modelo trae `EXP2_r8_motoresbien.mat`, que es el nombre de una corrida vieja.

## Paso 5: deja el Aero en su "cero"

Los ángulos se ponen en 0 **en el momento en que arrancas**. La red va a tratar de regresar siempre a esa posición. Entonces, antes de arrancar:

- Deja el Aero quieto, sin tocarlo.
- Con la nariz más o menos horizontal (como queda en reposo).
- Apuntando hacia donde quieres que sea el 0 de la guiñada.

## Paso 6: arranca

1. En la pestaña **HARDWARE** de Simulink, pica **Monitor & Tune**.
2. La primera vez tarda en compilar (unos minutos). Espera.
3. Cuando arranca:
   - **Durante 1 segundo** no pasa nada: los motores están apagados a propósito.
   - Luego los motores arrancan y el Aero se queda quieto en [0 0].

{: .nota }
Es normal que los motores suenen "nerviosos": la red cambia el voltaje cada 50 ms en pasos pequeños y a veces los dos motores trabajan uno contra otro. No es una falla.

## Paso 7: pruébalo

Esta es la demostración. Empuja **del cuerpo o de la punta del brazo, nunca cerca de las hélices**.

| Prueba | Qué hacer | Qué debe pasar (medido en el Aero real) |
| --- | --- | --- |
| Quieto | No lo toques 20 s | Cabeceo y guiñada dentro de ±1° |
| Empujón | Baja la nariz unos 10° y gíralo unos 10°, y suelta | El cabeceo cruza 0 en ~2 s, se pasa un poco (+2°) y en ~4 s queda dentro de ±1° |
| Sostener | Detén la guiñada con la mano unos segundos y suelta | Regresa hacia 0 |
| Otro lugar | Cambia el *Constant* `[0 0]` a, por ejemplo, `[5 20]` | Va despacio a 5° de cabeceo y 20° de guiñada (rampas de 15°/s y 20°/s) |

{: .pendiente }
**Lo que todavía no hace perfecto:** después de un empujón grande, la guiñada puede quedarse a 3° o 4° de 0 en vez de llegar exacto. Es una limitación conocida de esta red, explicada en [resultados en el Aero real](experimentos2#sostener-0-0-y-aguantar-un-empujón).

## Paso 8: detén la corrida

1. Pica **Stop** en Simulink.
2. Los motores se apagan solos.
3. **Espera a que las hélices dejen de girar** antes de tocar el Aero.
4. Tu archivo `.mat` queda en la carpeta actual de MATLAB.

## El interruptor: apagar sin detener

A veces quieres apagar los motores un momento sin parar todo (por ejemplo, para acomodar el Aero). Para eso está el **modo 0**.

**Opción fácil:** mientras corre, doble clic en el *Constant* que dice **3**, cámbialo a **0** y acepta. Los motores se apagan. Para volver a controlar, cámbialo otra vez a **3**: el control entra de inmediato.

**Opción con interruptor (más cómoda):**

1. Agrega un *Manual Switch* (está en la librería *Simulink → Signal Routing*).
2. Conecta un *Constant* con **3** a la entrada de arriba y otro *Constant* con **0** a la de abajo.
3. Conecta la salida del interruptor a la entrada `modo` del bloque de la red (en lugar del *Constant* 3).
4. Mientras corre, **doble clic en el interruptor** para cambiar entre 3 (control) y 0 (apagado).

{: .nota }
El modo 0 también **borra un paro**. Si el Aero se apagó por un paro, bájalo a 0 y regrésalo a 3: el control vuelve a entrar.

## Si se apaga solo: paro y rearme

Para cuidar el equipo, el bloque apaga los motores si el Aero se va muy lejos:

| Paro | Cuándo pasa | Qué hacer |
| --- | --- | --- |
| **1** | El cabeceo pasa de **40°** | Nada: espera el rearme. O usa el modo 0 y luego 3 |
| **2** | La guiñada pasa de **250°** desde donde arrancó | Igual que el paro 1 |
| **3** | Solo puede pasar si alguien cambia `signo_guinada` a 0 en el código | Deja `signo_guinada = 1` |

**Rearme automático.** Si después de un paro 1 o 2 acercas el Aero a 0 (cabeceo a menos de 10°, guiñada a menos de 200°) y lo dejas **quieto 1.5 s**, el control vuelve a entrar solo. Puede pasar hasta 20 veces por corrida.

## Ver tu corrida

**Lo más fácil**, con las carpetas del repositorio:

```matlab
addpath('matlab/bloque_2gdl')
ver_corrida_2gdl('EXP2_r17_01dic_01.mat')
```

Grafica todo, la compara con el gemelo e imprime los errores y si hubo paro.

**A mano**, sin nada del repositorio:

```matlab
load('EXP2_r17_01dic_01.mat')
t = data(1,:);
plot(t, data(2,:), t, data(3,:)), grid on
legend('cabeceo [°]', 'guiñada [°]'), xlabel('tiempo [s]')
```

### Qué trae el archivo que se guarda

La variable `data` tiene 11 filas, una por señal, con una muestra cada 2 ms:

| Fila | Señal | Unidades |
| --- | --- | --- |
| 1 | Tiempo | s |
| 2 | Cabeceo θ | ° |
| 3 | Guiñada ψ | ° |
| 4 | Referencia de cabeceo | ° |
| 5 | Referencia de guiñada | ° |
| 6 | Voltaje del motor frontal V0 | V |
| 7 | Voltaje del motor trasero V1 | V |
| 8 | Modo | 0, 1, 2 o 3 |
| 9 | Fase: 0 esperando, 2 controlando | — |
| 10 | Paro: 0 normal, 1 cabeceo, 2 guiñada, 3 detección | — |
| 11 | Signo de la guiñada | 1 |

## Si pasa esto, haz esto

| Lo que ves | Qué significa | Qué hacer |
| --- | --- | --- |
| Error al compilar o "no se encuentra la tarjeta" | QUARC no ve al Aero | Revisa el USB y que el Aero esté encendido; cierra y vuelve a abrir el modelo |
| Pasa más de 1 s y los motores no arrancan | El modo está en 0 o hay un paro | Revisa el *Constant* (debe estar en 3) y la fila 10 del registro en el *Scope* |
| Se apaga solo a media prueba | Paro: se fue a más de 40° de cabeceo o 250° de guiñada | Acércalo a 0 y déjalo quieto 1.5 s, o modo 0 y luego 3 |
| El cabeceo oscila lento, de unos −13° a +5°, cada ~12 s | Así se veía con los **motores volteados** | Detén todo y revisa el [paso 1](#paso-1-arma-el-aero-y-revisa-los-motores) |
| La guiñada gira y gira sin parar | El motor trasero empuja al revés de lo que espera la red | Detén todo; revisa el armado y la prueba del bloque de voltaje manual |
| La guiñada se queda a 3° o 4° de 0 después de un empujón | Limitación conocida de esta red | Nada; anótalo en la bitácora |
| El archivo `.mat` no tiene lo de tu corrida | Se sobrescribió o se guardó en otra carpeta | Usa un nombre nuevo cada vez y revisa la carpeta actual de MATLAB |

## Reglas de seguridad

{: .seguridad }
- **Nunca** pongas las manos cerca de las hélices. Empuja del cuerpo o de la punta del brazo.
- Antes de arrancar, revisa que no haya cables ni objetos cerca de las hélices.
- No subas la saturación de 12 V del código: la red se entrenó con ±12 V.
- Para detener: **Stop** en Simulink. Si algo raro pasa y Simulink no responde, apaga la fuente del Aero.
- Espera a que las hélices se detengan antes de tocar el Aero.

## Glosario para dummies

| Palabra | Qué quiere decir |
| --- | --- |
| **Cabeceo** (θ, *pitch*) | Subir o bajar la nariz |
| **Guiñada** (ψ, *yaw*) | Girar todo el Aero a la izquierda o a la derecha |
| **2 GDL** | Dos grados de libertad: el Aero se mueve en cabeceo y en guiñada a la vez |
| **DQN** | *Deep Q-Network*: una red neuronal que aprende por prueba y error qué hacer en cada situación |
| **Red r17** | La versión 17 de la red: la final |
| **Gemelo digital** | Una simulación del Aero en la computadora, donde la red practicó sin romper nada |
| **Modo** | Qué le pides al bloque: 0 apagado, 1 y 2 pruebas automáticas, 3 quedarse donde le digas |
| **Paro** | Apagado de seguridad cuando el Aero se va muy lejos |
| **Rearme** | Cuando el control vuelve a entrar solo después de un paro |
| **Saturación** | El voltaje máximo que se le manda a cada motor (12 V) |
| **Encoder** | El sensor que mide cada ángulo |
| **LQR+I** | El controlador "clásico" con el que comparamos a la red |

## Los archivos que importan

| Archivo | Qué es |
| --- | --- |
| `simulink/laboratorio/q_aero2_2dofVORPrueba2.slx` | El modelo final, listo para correr |
| `matlab/bloque_2gdl/aero2_dqn_2gdl.m` | El código de la red que está dentro del bloque (idéntico) |
| `matlab/bloque_2gdl/aero2_lqr_2gdl.m` | El controlador clásico, con las mismas conexiones |
| `matlab/bloque_2gdl/aero2_manual_2gdl.m` | El bloque de voltaje manual, para revisar el armado |
| `matlab/bloque_2gdl/ver_corrida_2gdl.m` | Para graficar tus corridas |
| `datos/laboratorio/` | Todas las corridas del equipo |
| `web/aero2_3d/` | La [vista 3D en vivo]({{ '/web/aero2_3d/' | relative_url }}): el Aero simulado con la red, en el navegador |
