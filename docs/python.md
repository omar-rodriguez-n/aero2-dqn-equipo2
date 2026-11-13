---
title: Conexión Python ↔ MATLAB
nav_order: 6.5
parent: "Etapa 1: cabeceo (1 GDL)"
---

# Entrenar en Python desde MATLAB
{: .no_toc }

1. TOC
{:toc}

## Para qué

El entrenamiento es la parte más lenta del proyecto, y el estudio comparativo pide catorce entrenamientos. Por eso existe una segunda ruta de entrenamiento: **MATLAB define todo y Python solo hace el ciclo pesado**.

```mermaid
flowchart LR
    A["MATLAB<br/>config_entrenamiento.m<br/>parametros_aero2.m<br/>escenarios.m"] -->|JSON| B["Python<br/>python/aero2_dqn.py<br/>entorno + DQN en NumPy<br/>semillas en paralelo"]
    B -->|"agente_*.mat<br/>(mismo formato pol)"| C["MATLAB<br/>evaluar_controladores<br/>analisis_robustez<br/>preparar_despliegue → QUARC"]
```

- **Una sola fuente de verdad.** Python no tiene parámetros propios: recibe en el JSON la configuración del MDP, los parámetros de la planta (el Cuadro 3 o el modelo identificado), los escenarios y las ganancias del RE+I. Si se cambia algo en `config_entrenamiento.m`, Python lo usa en la siguiente corrida.
- **El mismo formato de salida.** Python escribe `resultados/agente_<config>_s<semilla>.mat` con la misma estructura `pol` que `entrenar_agente.m`. Todo lo que sigue (evaluación, robustez, bloque de QUARC) funciona igual sin importar quién entrenó.
- **Equivalencia comprobada.** `verificar.m` (prueba 9) simula en Python el RE+I y la política del prototipo y compara con MATLAB: los IAE coinciden hasta el tercer decimal (85.582 y 100.247).

## Uso

```matlab
entrenar_python('propuesto', [1 2 3])     % tres semillas en paralelo; se queda la mejor
entrenar_python('propuesto_dr', [1 2 3])

usar_python = true;                       % el estudio comparativo entrena con Python
estudio_comparativo
```

`entrenar_python` escribe el JSON, llama al intérprete de Python que tenga configurado MATLAB (`pyenv`), muestra el progreso en la ventana de comandos, actualiza `agente_<config>.mat` con la mejor semilla y genera la curva de aprendizaje con `graficar_entrenamiento.m`.

## Requisitos

- Python 3.9 o posterior con `numpy` y `scipy` (`pip install numpy scipy`).
- Que MATLAB sepa qué Python usar. Se revisa con `pyenv` y se fija una vez con `pyenv('Version', 'C:\ruta\a\python.exe')`. Si no hay ninguno configurado, se usa `python` del PATH.

No se necesita el Reinforcement Learning Toolbox para esta ruta.

## Qué tan rápido

| Ruta | 600 episodios |
| --- | --- |
| MATLAB, `entrenar_agente` | lo estima la prueba 6 de `verificar.m` en cada PC |
| Python, `entrenar_python` | ≈ 1.6 min con dos semillas en paralelo (medido en un CPU de 2 núcleos); la prueba 9 de `verificar.m` da la estimación en cada PC |

El agente entrenado en Python con dos semillas, evaluado con el código de MATLAB en el escenario de seguimiento, dio IAE 102.7 y error estacionario de 0.23°, igual que el prototipo.

## Qué hace igual y qué no

| | MATLAB (`entrenar_agente`) | Python (`entrenar_python`) |
| --- | --- | --- |
| Entorno, recompensa, aleatorización | `aero2_reset.m`, `aero2_step.m` | traducción línea por línea en `aero2_dqn.py` |
| Algoritmo | DQN doble del Reinforcement Learning Toolbox | DQN doble en NumPy con los mismos hiperparámetros |
| Selección del punto de control | `rlEvaluator` guarda el agente cada 25 episodios y `seleccionar_mejor_agente.m` lo evalúa | Se evalúa directamente cada 25 episodios con el mismo escenario y el mismo criterio |
| Generador aleatorio | `rand` de MATLAB | `numpy.random` |
| Archivo de salida | incluye el objeto `rlDQNAgent` | solo los pesos y las curvas |

Los números aleatorios son distintos, así que un mismo número de semilla no produce el mismo agente en las dos rutas; estadísticamente son el mismo experimento. Para el reporte conviene decir cuál ruta se usó en cada resultado, y como el enunciado acepta tanto el Reinforcement Learning Toolbox como Python, cualquiera de las dos es válida.

## Otras formas de conectar Python y MATLAB

- **MATLAB Engine API for Python** (`matlab.engine`): Python controla a MATLAB. Sirve si el flujo principal fuera Python; aquí el flujo principal es MATLAB por QUARC.
- **`pyrun` / `py.` dentro de MATLAB**: Python corre dentro del proceso de MATLAB. Es cómodo para funciones cortas, pero NumPy dentro de MATLAB a veces choca con sus librerías numéricas y no aprovecha varios núcleos para las semillas.
- **Llamar a Python paso a paso como entorno**: cada paso cruzaría la frontera entre los dos lenguajes y sería más lento que cualquiera de las dos rutas solas.

Por eso se usa un proceso de Python aparte con archivos JSON y MAT: es la opción más simple, se puede depurar por separado y corre las semillas en paralelo.
