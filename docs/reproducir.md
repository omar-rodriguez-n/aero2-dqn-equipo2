---
title: Cómo reproducir
nav_order: 10
---

# Cómo reproducir todo
{: .no_toc }

1. TOC
{:toc}

## Requisitos

| Parte | Requiere |
| --- | --- |
| Identificación, simulación, RE+I, robustez | MATLAB (cualquier versión reciente), sin toolboxes |
| Entrenamiento | MATLAB R2023b o posterior, Reinforcement Learning Toolbox, Deep Learning Toolbox |
| Modelos de Simulink | Simulink |
| Planta real | QUARC con soporte para `quanser_aero2_usb` (PCs del laboratorio) |
| Sitio | Nada: GitHub Pages lo compila con `.github/workflows/pages.yml` |

{: .nota }
Para entrenar, una versión estable (R2024b o R2025a/b) da menos sorpresas que R2026a. Si se usa R2026a, conviene guardar el trabajo antes de cada entrenamiento largo.

Todos los scripts se corren con **MATLAB parado en la carpeta `matlab/`**; el primer renglón de cada script (`r = configurar();`) agrega las subcarpetas al path y crea las carpetas de salida.

## Primero: verificar la instalación

```matlab
cd matlab
verificar
```

`verificar.m` tarda unos minutos y compara cada parte contra valores conocidos:

| Prueba | Qué comprueba | Valor esperado |
| --- | --- | --- |
| 1 | Diseño del RE+I | $$K = [203.32,\ 102.65,\ -188.20]$$ |
| 2 | Modelo, simulador y métricas | IAE del RE+I = 85.582 |
| 3 | Política DQN con los pesos del prototipo (`resultados/pol_prototipo.mat`) | IAE = 100.247 |
| 4 | Que el bloque de QUARC dé los mismos voltajes que el simulador y que el paro se enclave | diferencia 0 V |
| 5 | Identificación completa sobre datos sintéticos de verdad conocida | error < 5 %, FIT E4 > 90 % |
| 6 | Reinforcement Learning Toolbox: entorno, agente, `train` (6 episodios), `rlEvaluator` y selección | sin errores; estima el tiempo de 600 episodios |
| 7 | Simulink: construye los tres modelos y simula el SIL con RE+I y DQN | IAE a menos de 6 % del valor de MATLAB |
| 9 | Python: el mismo entorno y la misma política dan los mismos IAE; estima el tiempo de entrenamiento | 85.582 y 100.247 |

Las pruebas 1 a 5 no necesitan toolboxes. Si la 6 o la 7 fallan, el mensaje de error dice qué función o propiedad no existe en tu versión de MATLAB. La 9 necesita Python con `numpy` y `scipy` ([Conexión Python ↔ MATLAB](python)).

## Orden de ejecución

| Paso | Comando | Produce |
| --- | --- | --- |
| 0. Verificación (sin laboratorio) | `verificar` | Tabla PASA / FALLA de cada parte; el ensayo de identificación queda con prefijo `ensayo_` |
| 1. Señales | `E0_generar_senales` | `datos/senales_identificacion.mat`, `ident_senales.png` |
| 2. Modelos de Simulink | `preparar_despliegue` | `simulink/*.slx` |
| 3. Laboratorio: identificación | Pruebas P1 y P2 y `calibrar_senales('P2_01')`; luego `preparar_experimento('E1')` → compilar y correr `aero2_identificacion_quarc` → `guardar_corrida('E1_01', 'log_ident')` → `revisar_corrida('E1_01')`; igual para E2, E3 y E4 | `datos/P*_NN.mat`, `datos/escala_senales.mat`, `datos/E*_NN.mat` |
| 4. Identificación | `identificar_modelo` | `resultados/modelo_identificado.mat`, tabla y figuras |
| 5. Entrenamiento | `entrenar_python('propuesto', 1:3)` y `entrenar_python('propuesto_dr', 1:3)` (≈ 2 min cada uno); o con el toolbox: `entrenar_agente('propuesto', s)` y `entrenar_agente('propuesto_dr', s)` para `s = 1:3` (≈ 1 h por semilla) | `resultados/agente_*.mat` |
| 6. Estudio comparativo | `usar_python = true; estudio_comparativo` (12 entrenamientos nuevos, ≈ 15 min; reutiliza las semillas 1 y 2 del agente propuesto) | tabla y figuras del estudio |
| 7. Simulación | `evaluar_controladores` | `sim_*.png`, `sim_metricas.md` |
| 8. Robustez | `analisis_robustez` | `rob_*.png`, tablas de robustez |
| 9. Laboratorio: control | `preparar_despliegue`, `preparar_corrida(...)`, correr, `guardar_corrida('EXP_...', 'log_ctrl')` | `datos/EXP_*.mat` |
| 10. Brecha sim-real | `analizar_experimento` | `exp_*.png`, `experimentos.md` |

Con el gemelo digital (no necesita MATLAB ni el laboratorio):

| Paso | Comando | Produce |
| --- | --- | --- |
| G1. Ver el gemelo | `python python/aero2_gemelo.py info` | Mapa estático y ganancias del RE+I en la consola |
| G2. Entrenar | `python python/aero2_gemelo.py entrenar gemelo_15V 1 2 3` y lo mismo con `gemelo_24V` (≈ 5 min por semilla); desde MATLAB: `entrenar_python('gemelo_15V', 1:3)` | `resultados/agente_gemelo_*_s*.mat` |
| G3. Evaluar | `python python/evaluar_gemelo.py todo` | Agentes principales, `gemelo_*.png`, tablas `gemelo_*.md`, `resultados/verificacion_gemelo.json` |
| G4. Verificación cruzada | En MATLAB: `verificar_gemelo`; luego `python python/evaluar_gemelo.py figura_verificacion` | Tabla PASA / FALLA y `gemelo_verificacion.png` |
| G5. Recalibrar con el laboratorio | `python python/recalibrar_gemelo.py datos` y repetir G2 a G4 | `config/gemelo_aero2.json` actualizado, `gemelo_recal_*.png` |
| G5b. Bloque suelto de la red | `python python/exportar_bloque.py`; en MATLAB, dentro de `matlab/bloque_red`: `crear_bloque_red` | `red_dqn_*.m` y `bloque_red_dqn.slx` para pegar en cualquier modelo |
| Todo desde MATLAB | `entrenar_gemelo` (entrena en Python las dos redes, elige la mejor semilla, exporta y arma los bloques); `entrenar_gemelo([])` solo exporta lo ya entrenado | Lo mismo que G2 y G5b con un comando |
| G6. Desplegar | `agente_desplegar = 'gemelo_15V'; modelo_despliegue = 'gemelo'; preparar_despliegue` | `simulink/*.slx` con el agente del gemelo |

`ejecutar_todo.m` encadena los pasos 1, 4, 5, 6, 7 y 8 (en Python, salvo que se defina `usar_python = false` antes). `actualizar_resultados.m` repite solo lo que depende del agente con aleatorización: lo reentrena, corre el estudio comparativo, la simulación y la robustez, y deja la salida de la consola en `resultados/bitacora_<fecha>.txt`.

{: .nota }
`preparar_despliegue` carga `resultados/agente_propuesto.mat`. Si todavía no existe, arma los modelos igual, con el bloque DQN en ceros (siempre elige $$\Delta u = 0$$), lo que basta para identificar y para probar el RE+I.

`parametros_aero2('auto')` usa el modelo identificado si existe `resultados/modelo_identificado.mat`, y el Cuadro 3 si no. Después de identificar hay que **volver a entrenar**: `entrenar_agente` y `entrenar_python` reemplazan el agente principal cuando cambia la fuente del modelo o el criterio de selección.

## Estructura del repositorio

```text
├── index.md, docs/              páginas del sitio (Just the Docs)
├── _config.yml, _sass/, _includes/   configuración del sitio; _includes/tablas la llenan los scripts
├── assets/img/                  figuras (las generan los scripts)
├── matlab/
│   ├── configurar.m, ejecutar_todo.m
│   ├── modelo/                  parámetros, mapa del rotor, paso RK4, simulación en lazo abierto
│   ├── identificacion/          señales E0–E4, carga de datos, ajuste y validación, datos sintéticos
│   ├── entorno/                 MDP: configuración, observación, recompensa, reset, step, rlFunctionEnv
│   ├── agente/                  red, agente, entrenamiento, selección del punto de control, estudio
│   ├── control_referencia/      RE+I por reubicación de polos
│   ├── evaluacion/              escenarios, simulador de lazo cerrado, métricas, gráficas, robustez
│   ├── despliegue/              bloques MATLAB Function, constructor de modelos, análisis de corridas
│   ├── python/                  puente con Python: exportar configuración, llamar al entrenamiento
│   └── utilidades/              estilo de figuras, tablas markdown, guardado de corridas
├── simulink/                    modelos generados por construir_modelos.m
├── datos/                       corridas del laboratorio (E*, EXP_*) y datos sintéticos
├── resultados/                  modelo identificado, agentes y pesos entrenados
├── python/                      entrenamiento en Python (aero2_dqn.py), llamado desde MATLAB
└── prototipo/                   prototipo en Python/NumPy usado para elegir el MDP
```

## Sitio web

El sitio está en https://omar-rodriguez-n.github.io/aero2-dqn-equipo2/ y se publica con GitHub Actions (*Settings → Pages → GitHub Actions*): cada *push* a `main` lo vuelve a compilar y publicar. Si el repositorio cambia de cuenta, hay que cambiar `omar-rodriguez-n` en `_config.yml` y en el README.

Para verlo localmente: `bundle install` y `bundle exec jekyll serve`.

## Proyecto de 2 GDL

| Paso | Comando | Qué produce |
| --- | --- | --- |
| Calibrar, entrenar, exportar y armar los bloques | En MATLAB: `entrenar_2gdl(1:2, 'datos/laboratorio/lab_13nov_ident2dof.mat')` | Gemelo calibrado, `resultados/2gdl/agente_gemelo2.mat`, `matlab/bloque_2gdl/bloque_2gdl.slx` |
| Solo exportar y armar los bloques con la red actual | `entrenar_2gdl([])` | Los bloques y sus pruebas |
| Entrenar en Python | `python python/aero2_2gdl.py entrenar 1 2` | `resultados/2gdl/agente_gemelo2_s*.mat` |
| Exportar el código de los bloques | `python python/bloque_2gdl.py` | `aero2_dqn_2gdl.m`, `aero2_lqr_2gdl.m`, `aero2_manual_2gdl.m` y los datos de prueba |
| Verificar el código de los bloques | En MATLAB: `probar_bloque_2gdl` y `verificar_gemelo2` | Tablas PASA / FALLA |
| Resultados en el gemelo (red final y LQR+I) | `python python/evaluar_final_2gdl.py` | Tablas `2gdl_final_*.md` y figuras `2gdl_final_*.png` |
| Parámetros del gemelo para el sitio | `python -c "import evaluar_2gdl as e; e.tablas_config()"` (desde `python/`) | `2gdl_parametros.md`, `2gdl_dr.md` |
| Tabla de verificación con Octave | `python python/tabla_verificacion_octave.py` | `2gdl_verificacion.md` |
| Corridas reales de 2 GDL | `python python/analisis/figuras_lab_2gdl.py` | `2gdl_lab_corridas.md` y figuras `2gdl_lab_*.png` |
| Comprobar que una corrida real usó la red | `python python/analisis/reproducir_corrida_lab.py datos/laboratorio/<archivo>.mat` | Diferencia entre los voltajes grabados y los que calcula el bloque |
| Entrenar la ronda 17 (desde la raíz del repositorio) | `python python/aero2_2gdl.py entrenar config/entrenamiento_r17.json 22` | Red y las 8 candidatas en `resultados/2gdl/` |
| Elegir entre candidatas | `python python/evaluar_mano_2gdl.py salida.json 0 <candidatas>` | Paros y tiempos de regreso en 12 plantas nuevas |
| Correr en el Aero | Ver el [manual de usuario](manual) | `EXP2_*.mat` |
| Ver una corrida del Aero | En MATLAB: `ver_corrida_2gdl('EXP2_r17_01.mat')` | Gráfica real contra gemelo y métricas |
