---
title: Identificación experimental
nav_order: 4
parent: "Etapa 1: cabeceo (1 GDL)"
---

# Identificación experimental en el Aero 2
{: .no_toc }

1. TOC
{:toc}

## Idea general

Todo se identifica **normalizado por $$J_p$$**. Si se divide la ecuación del modelo entre $$J_p$$:

$$
\ddot\theta + a_1\dot\theta + a_0\sin\theta + c\tanh(\dot\theta/0.02) = g(u), \qquad a_0 = \frac{K_{sp}}{J_p},\quad a_1 = \frac{D_p}{J_p},\quad g = \frac{\tau_r}{J_p}
$$

Con experimentos de ángulo contra voltaje solo se pueden medir esos cocientes: una inercia mayor con pares proporcionalmente mayores produce exactamente las mismas trayectorias. Para simular y controlar eso basta. Para reportar valores absolutos se toma $$J_p = 0.0232$$ kg m², el valor del manual del Aero 2 (calculado por Quanser con el modelo CAD), y se multiplica: $$K_{sp} = J_p a_0$$, $$D_p = J_p a_1$$, $$K_\pm = J_p k_\pm$$. El $$J_p = 0.0219$$ del Cuadro 3 es el del Quanser Aero de primera generación ([Modelo](modelo#lo-que-dice-quanser-del-aero-2)).

En estado estacionario ($$\dot\theta = \ddot\theta = 0$$) la ecuación da directamente el par del rotor a partir del ángulo:

$$
\tau_{ss}(u_i) = J_p\,a_0 \sin\bar\theta_i
$$

Por eso el orden importa: **E1 da $$a_0$$, que convierte los ángulos de E2 en pares**.

## Protocolo

Duración total: ≈ 20 min de señales. Todas están en `senales_identificacion.m`.

![Señales de identificación](../assets/img/ident_senales.png)

{: .seguridad }
Antes de cada experimento: verificar que el paro de emergencia funciona, que el Aero está en reposo al arrancar el modelo (el encoder se pone en cero al iniciar) y que `hw.Vsat` y `hw.th_paro` tienen los valores de la tabla de [implementación](implementacion#seguridad). El bloque `Seguridad` corta los motores y los deja apagados si $$\lvert\theta\rvert > 50°$$.

### Diseño para una planta poco amortiguada

Las señales se diseñaron con los datos de Quanser para el Aero 2 en un grado de libertad ([Modelo](modelo#lo-que-dice-quanser-del-aero-2)): ganancia estática de ~3°/V y amortiguamiento $$\zeta \approx 0.02$$. Con tan poco amortiguamiento, un escalón sobrepasa casi al doble de su valor final y una secuencia de escalones aleatorios puede ir acumulando energía hasta pasar de 50°. Por eso:

- **No hay escalones aleatorios.** E3 usa *dobletes* (+A durante $$w$$ y −A durante $$w$$): tienen mucho contenido a la frecuencia del rotor y casi nada a la del cuerpo.
- **Los voltajes se escalan con una calibración previa.** P2 es una rampa lenta (0.1 V/s), que casi no excita la resonancia; de ella `calibrar_senales.m` obtiene la pendiente estática $$g$$ en °/V y fija el factor $$k = 2.7/g$$ (acotado a [0.5, 1.6]) que multiplica todos los voltajes de E1–E4.
- Se simularon las señales escaladas sobre 192 plantas (amortiguamiento de 0.0007 a 0.0071, rigidez de 0.0175 a 0.0375, ganancia de 0.0008 a 0.0022 N m/V, con y sin zona muerta y curvatura): el ángulo máximo fue de 45° en el peor caso y de 41° en el percentil 95.

| Exp. | Señal (con $$k = 1$$) | Duración | Qué mide | Cuidado |
| --- | --- | --- | --- | --- |
| P1 | 0 V; se mueve el Aero con la mano y al final se pasa de 50° | 40 s | Canal y escala del encoder, que el paro corte | Si $$\theta$$ no cambia, probar otro `hw.canal_pitch` |
| P2 | Rampa 0 → +3 → −3 → 0 V a 0.1 V/s | 140 s | Signo de $$u$$, sentido de la mezcla y pendiente estática para escalar E1–E4 | Si $$+u$$ da $$\theta < 0$$, `hw.signo = -1`; si el cuerpo no se mueve, `hw.mezcla = [1; 1]` |
| E1 | +5 V durante 8 s, 30 s libre, −5 V durante 8 s, 30 s libre | 78 s | $$a_0, a_1, c$$ (oscilación libre) | No tocar el Aero mientras oscila |
| E2 | Escalera 0 → ±8 V de ida y vuelta, 16 s por nivel, pasos finos cerca de 0 | 10.9 min | Mapa $$\tau_{ss}(u)$$: zona muerta, asimetría, curvatura | Si se acerca a 45°, detener |
| E3 | 12 dobletes de ±6, ±9 y ±12 V de 0.4 a 0.8 s, cada 8 s | 104 s | $$\tau_m$$ | — |
| E4 | Escalones de 2–4 V y dos dobletes, otra forma que E1–E3 | 90 s | Validación cruzada (no se usa para ajustar) | — |

### Cómo correr cada experimento

```matlab
preparar_despliegue
preparar_experimento('P2')
guardar_corrida('P2_01', 'log_ident')
calibrar_senales('P2_01')
preparar_experimento('E1')
guardar_corrida('E1_01', 'log_ident')
revisar_corrida('E1_01')
```

`preparar_despliegue` crea `hw`, `planta` y los modelos de Simulink; `preparar_experimento` pone `senal_ident` y `T_exp` en el workspace, aplica el factor de escala guardado por `calibrar_senales` y avisa si la señal pasa de `hw.Vsat`. Entre `preparar_experimento` y `guardar_corrida` se compila y se corre `simulink/aero2_identificacion_quarc.slx` con QUARC (se compila en cada corrida, porque la señal queda dentro del modelo). `guardar_corrida` avisa si el paro se activó y `revisar_corrida` grafica la corrida e imprime su duración, rango y voltaje máximo.

Repetir E1 al menos dos veces (`E1_01`, `E1_02`); `identificar_modelo.m` usa todos los archivos con el mismo prefijo. La guía paso a paso de la sesión está en el documento de laboratorio del equipo.

## Procesamiento (`identificar_modelo.m`)

### E1: oscilación libre

Se toman los tramos que empiezan 0.5 s después de que $$u$$ vuelve a 0 (cuando el rotor ya se detuvo) y duran más de 10 s. Para cada tramo, el estado inicial sale de los datos ($$\theta_0$$ y la derivada del ángulo suavizado) y se simula el modelo sin entrada. `fminsearch` ajusta $$\log a_0, \log a_1, \log c$$ minimizando

$$
J_1 = \sum_{\text{tramos}}\sum_k \left(\theta_k^{sim} - \theta_k^{med}\right)^2
$$

El decaimiento exponencial de la envolvente lo explica el amortiguamiento viscoso; el decaimiento lineal, la fricción de Coulomb. Como el ajuste usa la trayectoria completa, separa ambos efectos.

### E2: mapa estático

Para cada nivel de voltaje se promedia el ángulo sobre un número entero de periodos naturales ($$2\pi/\omega_d$$, que salen de E1): dos si caben en el nivel, si no uno. Así una oscilación residual se cancela en el promedio, lo que importa en una planta que tarda ~45 s en amortiguarse. Como la escalera sube y baja, la histéresis de la fricción también se promedia. Cada punto da $$g_i = a_0\sin\bar\theta_i$$.

Cada sentido se ajusta por separado: se barre la zona muerta $$d \in [0, 3]$$ V en pasos de 0.05 V y, para cada $$d$$, se resuelve por mínimos cuadrados lineales

$$
g = \alpha\,v + \beta\,\frac{v^2}{V_{max}}, \qquad v = \max(\lvert u\rvert - d, 0), \qquad k = \alpha + \beta,\quad c = \beta/k
$$

con $$\alpha, \beta \ge 0$$. Se queda el $$d$$ con menor error.

### E3: dinámica del rotor

Para cada escalón de E3 se simula una ventana de 2 s que arranca en el estado medido justo antes del escalón (rotor en el par estacionario del voltaje anterior). `fminbnd` busca $$\tau_m \in [0.005, 0.5]$$ s. Usar ventanas cortas, en lugar de simular los 120 s seguidos, evita que un error pequeño en $$\omega_n$$ acumule desfase y contamine el ajuste de $$\tau_m$$.

### E4: validación

Se reportan dos índices de ajuste, para el modelo identificado y para el modelo del Cuadro 3:

$$
\text{FIT} = 100\left(1 - \frac{\lVert \theta - \hat\theta\rVert}{\lVert \theta - \bar\theta\rVert}\right)\ [\%]
$$

- **FIT libre**: simulación de los 90 s completos en lazo abierto. Es exigente, porque cualquier error de frecuencia se acumula.
- **FIT por ventanas de 5 s**: cada ventana arranca del estado medido. Es la medida más cercana a lo que importa en lazo cerrado.

## Ensayo con datos sintéticos

Antes de ir al laboratorio se ensayó todo el procedimiento con `generar_datos_sinteticos.m` (cuando `carpeta_datos` es `datos/sinteticos`, el script guarda todo con el prefijo `ensayo_` y en `modelo_ensayo.mat`, así que nunca se mezcla con los resultados reales): se simulan E1–E4 sobre una planta "verdadera" con no linealidades conocidas, con ruido y la cuantización del encoder, y se corre `identificar_modelo.m` sobre esos datos. Sirve para comprobar que el método recupera los parámetros y para practicar el flujo de archivos.

{: .prototipo }
Estos resultados son del **ensayo**, no del Aero real.

| Parámetro | Verdad del ensayo | Identificado |
| --- | --- | --- |
| $$K_{sp}$$ [N m/rad] | 0.0204 | 0.0201 |
| $$D_p$$ [N m s/rad] | 0.00104 | 0.00102 |
| $$K_+$$ [N m/V] | 0.00118 | 0.00119 |
| $$K_-$$ [N m/V] | 0.00097 | 0.00098 |
| Zona muerta $$d_+ / d_-$$ [V] | 0.70 / 0.90 | 0.70 / 0.90 |
| Curvatura $$c_+ / c_-$$ | 0.25 / 0.30 | 0.28 / 0.33 |
| $$\tau_m$$ [s] | 0.120 | 0.115 |
| $$\tau_c$$ [N m] | 2.5e-4 | 2.5e-4 |

La planta "verdadera" del ensayo usa la rigidez y el amortiguamiento que Quanser reporta para el Aero 2 en un grado de libertad, con no linealidades del rotor inventadas, y las señales con $$k = 1$$. Corrida en Octave el 6 de noviembre; `verificar` (prueba 5) la repite en MATLAB y regenera la tabla y las figuras.

Tabla que generó el script en el ensayo, con la comparación contra el Cuadro 3:

{% include tablas/ensayo_identificacion.md %}

El FIT libre en E4 pasa de 22 % con el Cuadro 3 a 96 % con el modelo identificado: si el Aero 2 del laboratorio se parece a lo que reporta Quanser, el Cuadro 3 no sirve como entorno de entrenamiento.

![Ensayo E1](../assets/img/ensayo_ident_E1_oscilacion.png)
![Ensayo E2](../assets/img/ensayo_ident_E2_mapa.png)
![Ensayo E4](../assets/img/ensayo_ident_E4_validacion.png)

## Resultados con el Aero 2 real

{: .pendiente }
Esta sección se llena sola al correr `identificar_modelo.m` con los archivos `datos/E1_*.mat` … `datos/E4_*.mat` del laboratorio.

{% include tablas/identificacion.md %}

![E1 real](../assets/img/ident_E1_oscilacion.png)
![E2 real](../assets/img/ident_E2_mapa.png)
![E4 real](../assets/img/ident_E4_validacion.png)

### Discusión (completar)

- ¿Qué tan lejos quedó cada parámetro del Cuadro 3 y por qué (hélices, desgaste, configuración diferencial de los rotores)?
- ¿Hay asimetría entre sentidos? ¿De qué tamaño es la zona muerta respecto a la resolución de la acción mínima (0.1 V)?
- FIT libre contra FIT por ventanas: si el libre es bajo pero el de ventanas es alto, el error está en $$\omega_n$$ o en el amortiguamiento, no en el rotor.
