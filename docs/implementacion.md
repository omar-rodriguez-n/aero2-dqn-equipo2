---
title: Implementación en QUARC
nav_order: 9
parent: "Etapa 1: cabeceo (1 GDL)"
---

# Transferencia a la planta real con QUARC
{: .no_toc }

1. TOC
{:toc}

## Del agente al bloque

El agente no se ejecuta con el Reinforcement Learning Toolbox dentro de QUARC. Se exportan sus pesos y la política voraz se escribe como un bloque **MATLAB Function** (`ctrl_dqn_bloque.m`) que QUARC compila a C como cualquier otro bloque:

$$
h_1 = \max(W_1 s + b_1, 0), \quad h_2 = \max(W_2 h_1 + b_2, 0), \quad q = W_3 h_2 + b_3, \quad a = \arg\max_i q_i, \quad u_k = \operatorname{sat}(u_{k-1} + \Delta u_a)
$$

Ventajas: no depende de la generación de código de redes, el bloque es determinista y se puede probar fuera de Simulink. Se verificó que, con los mismos pesos, el bloque produce **exactamente** los mismos voltajes que el simulador con el que se evalúa el agente (diferencia máxima de 0 V en 800 pasos), y lo mismo para el RE+I.

## Modelos de Simulink

`preparar_despliegue.m` arma tres modelos en `simulink/` con `construir_modelos.m`:

| Modelo | Uso |
| --- | --- |
| `aero2_identificacion_quarc.slx` | Experimentos E1–E4: aplica `senal_ident` en lazo abierto con paro por ángulo |
| `aero2_control_sim.slx` | Prueba en Simulink (SIL) con la planta no lineal continua (ode4, 2 ms) y los **mismos** bloques de control |
| `aero2_control_quarc.slx` | Igual que el anterior, con los bloques HIL del Aero 2 en lugar de la planta |

```mermaid
flowchart TB
    R["ref_ts<br/>From Workspace"] --> Z1[ZOH 50 ms]
    E["HIL Read Encoder<br/>canal de cabeceo"] --> G["× 2π/2880"] --> Z2[ZOH 50 ms]
    Z1 --> DQN["ctrl_dqn_bloque"]
    Z2 --> DQN
    Z1 --> REI["ctrl_rei_bloque"]
    Z2 --> REI
    DQN --> S{"sel_ctrl"}
    REI --> S
    S --> SUM(["suma"])
    D["dv_ts<br/>perturbación en V"] --> SUM
    SUM --> SAT["sat ±Vsat"] --> RT[Rate Transition 2 ms] --> M["mezcla [1; −1]"] --> W["HIL Write Analog<br/>canales 0, 1"]
    DQN --> P["paro"]
    REI --> P
    P --> N["NOT"] --> WD["HIL Write Digital<br/>habilitación 0, 1"]
```

## Configuración de E/S del Aero 2

Verificada con la [referencia de QUARC](https://docs.quanser.com/quarc/documentation/quanser_aero2_usb.html), el manual del Aero 2 y los modelos y el driver de Python de Quanser en [Quanser Academic Resources](https://github.com/quanser/Quanser_Academic_Resources):

| Elemento | Configuración | En este proyecto |
| --- | --- | --- |
| Tarjeta | `quanser_aero2_usb`, identificador 0 | `HIL_Initialize` |
| Motores | Salidas analógicas 0 (rotor frontal) y 1 (rotor trasero), ±24 V | `hw.mezcla = [1; -1]` |
| Habilitación de amplificadores | Salidas digitales 0 y 1 (alto = habilitado) | Ligada al paro |
| Encoder de cabeceo | Canal 2, 2880 cuentas por vuelta (cuadratura 4X) | `hw.canal_pitch = 2`, `hw.cuentas = 2880` |
| Otros encoders | 0 y 1: motores (2048 cuentas); 3: guiñada (4096) | No se usan |
| Corriente de los motores | Entradas analógicas 0 y 1, ±3 A | Gráfica `Corriente_motores` |
| Tacómetros | Otras entradas 14000–14003, en cuentas/s | No se usan; la velocidad se estima por diferencias |
| Fallas | Entradas digitales 0–1 (amplificador) y 2–5 (rotor trabado) | Revisar si los motores no responden |
| LED de la base | Otras salidas 11000–11002 (rojo, verde, azul, de 0 a 1) | No se usan |

`construir_modelos.m` configura `HIL_Initialize` igual que los modelos de Quanser: salidas analógicas de −24 a 24 V que empiezan y terminan en 0, salidas digitales 0 y 1 que empiezan en 1 (habilitadas) y terminan en 0, y los cuatro encoders en cero al arrancar.

{: .importante }
El signo (`hw.signo`) y el sentido de la mezcla se comprueban en la prueba P2 de la [identificación](identificacion#diseño-para-una-planta-poco-amortiguada). Si el script no logra configurar algún parámetro de un bloque HIL (los nombres internos cambian entre versiones de QUARC), lo avisa con un `warning` y ese parámetro se ajusta a mano en el diálogo del bloque. Si en la PC no está QUARC, el modelo se genera con bloques marcadores (`Ground` y `Terminator`) que se reemplazan por los bloques HIL.

Alternativa igual de válida: copiar los bloques `DQN`, `REI`, `Selector`, `Suma_dv` y `Saturacion` a un modelo de QUARC del Aero 2 que ya funcione (por ejemplo, el de Control Avanzado) y conectar ángulo, voltaje y habilitación.

### Rate Transition sin retardo

El voltaje pasa de la tasa del controlador (50 ms) a la de la planta o de QUARC (2 ms) por un bloque *Rate Transition*. Con su configuración por defecto (*Ensure deterministic data transfer*), una transición de tasa lenta a rápida **se comporta como un retardo unitario** ([documentación de MathWorks](https://www.mathworks.com/help/simulink/slref/ratetransition.html)): 50 ms de atraso que el agente nunca vio. `verificar.m` lo detectó (DQN con IAE 113.9 en Simulink contra 100.2 en MATLAB) y el simulador lo confirmó:

| IAE en el escenario de seguimiento [deg·s] | DQN nominal | DQN con aleatorización | RE+I |
| --- | --- | --- | --- |
| Agentes del proyecto, sin retardo | 93.5 | 106.5 | 85.6 |
| Agentes del proyecto, con retardo de 50 ms | 100.0 (+7 %) | 110.8 (+4 %) | 88.4 (+3 %) |
| Prototipo, sin retardo | 100.2 | 107.5 | 85.6 |
| Prototipo, con retardo de 50 ms | 109.6 (+9 %) | 104.7 (−3 %) | 88.4 (+3 %) |

Por eso `construir_modelos.m` crea los *Rate Transition* con `Integrity` y `Deterministic` apagados (pasan el valor sin retardo) y el modelo en monotarea, donde no hay riesgo de que una tarea interrumpa a otra a media transferencia.

Un retardo de una muestra le cuesta 7–9 % al agente nominal. El agente con aleatorización, que entrenó con retardos aleatorios (probabilidad 0.3 por episodio), lo resiente menos: en el proyecto pierde 4 % y en el prototipo incluso mejoró. En la planta real puede haber latencia de la comunicación USB, así que conviene medirla en las primeras corridas (comparando el instante del escalón de voltaje con el primer cambio del encoder) y, si existe, entrenar con ella.

## Seguridad

{: .seguridad }
Capas de protección, de la más interna a la externa:

| Capa | Qué hace | Valor |
| --- | --- | --- |
| Acción del agente | El DQN solo puede cambiar el voltaje en ±4 V por periodo | 80 V/s |
| Saturación por software | Bloque `Saturacion` y saturación interna de cada controlador | `hw.Vsat` = 15 V al inicio; 24 V solo después de validar (el fabricante recomienda ±18 V en operación continua) |
| Paro por ángulo | Si $$\lvert\theta\rvert > 50°$$, el voltaje va a 0 y los amplificadores se deshabilitan; queda enclavado hasta reiniciar el modelo | `hw.th_paro` |
| Habilitación | `habilitar = 0` en el workspace apaga los motores sin detener el modelo | — |
| Paro de emergencia | Botón físico y *Stop* de QUARC | siempre a la mano |

Los topes mecánicos del cabeceo están aproximadamente en −62° y +54°, así que el paro a 50° actúa antes de llegar a ellos. El manual pide vigilar la corriente de los motores (0.5 A continuos) y su temperatura (menos de 50 °C); la gráfica `Corriente_motores` muestra la corriente en cada corrida.

## Procedimiento de cada corrida

1. Aero en reposo en $$\theta \approx 0$$, guiñada bloqueada, cables libres.
2. `preparar_despliegue` (una vez por sesión; carga el agente `propuesto`, o el que se indique con `agente_desplegar = 'propuesto_dr'` antes de correrlo).
3. `preparar_corrida('seguimiento_suave', 'rei')`: la primera corrida siempre es con el RE+I, para validar signos y paro con un controlador conocido.
4. Compilar y correr `aero2_control_quarc` en modo externo de QUARC.
5. Al terminar: `guardar_corrida('EXP_seguimiento_suave_rei_01', 'log_ctrl')`.
6. Repetir con `'dqn'`; después subir `hw.Vsat` a 24, volver a correr `preparar_despliegue` y pasar a los escenarios de ±30° y de perturbación.
7. Al final de la sesión: `analizar_experimento` y subir `datos/EXP_*.mat` al repositorio.

{: .nota }
Si `log_ctrl` llega truncado, aumentar la duración del registro en el panel de control del modo externo, o cambiar el bloque `Registro` por un bloque *To Host File* de QUARC con el mismo orden de señales: `[ref, θ, u, velocidad estimada, dv, acción, paro]`.

## Prueba SIL antes del laboratorio

```matlab
preparar_despliegue
preparar_corrida('seguimiento', 'dqn')
out = sim('aero2_control_sim');
log_ctrl = out.log_ctrl;            % en versiones recientes queda dentro de out
guardar_corrida('SIL_seguimiento_dqn_01', 'log_ctrl')
```

La respuesta debe coincidir con la de `evaluar_controladores.m` salvo diferencias pequeñas: aquí la planta es continua (ode4 a 2 ms) y en la evaluación se integra con RK4 a 10 ms.
