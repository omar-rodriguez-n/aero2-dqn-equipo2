# Aero 2 · Cabeceo y guiñada con Deep Q-Learning

Proyecto final de Control Inteligente y Laboratorio (IBERO, Otoño 2026) — Equipo 2: Omar, Valerie y Regina.

Un agente DQN controla a la vez el cabeceo y la guiñada del Quanser Aero 2 armado como helicóptero de 2 GDL. Se entrenó en un gemelo digital identificado con el Aero real y corre en QUARC dentro de un bloque *MATLAB Function*. En el Aero real, la red final (r17) sostiene [0° 0°] dentro de ±1° y aguanta empujones con la mano. Se compara contra un LQR con integrador.

**Para correrlo en el laboratorio:** abre `simulink/laboratorio/q_aero2_2dofVORPrueba2.slx` y sigue el manual de usuario (`docs/manual.md`). Los resultados reales están en `docs/experimentos2.md`.

La etapa 1 (solo cabeceo, 1 GDL) se describe abajo y en `docs/etapa1.md`.

**Sitio del proyecto:** https://omar-rodriguez-n.github.io/aero2-dqn-equipo2/ (reemplazar `omar-rodriguez-n` aquí y en `_config.yml`)

## Inicio rápido

```matlab
cd matlab
verificar
entrenar_python('propuesto', 1:3)
entrenar_python('propuesto_dr', 1:3)
evaluar_controladores
analisis_robustez
preparar_despliegue
```

`verificar` imprime una tabla PASA/FALLA de todo el proyecto sin necesitar el laboratorio; `entrenar_python` entrena tres semillas en paralelo en Python (≈ 2 min) y `entrenar_agente` hace lo mismo con el Reinforcement Learning Toolbox (R2023b o posterior, ≈ 1 h por semilla); `preparar_despliegue` genera los modelos de Simulink y QUARC. El orden completo, incluidas las sesiones de laboratorio, está en `docs/reproducir.md`.

## Gemelo digital

El entrenamiento actual usa un gemelo propio del Aero 2 (rotores, empuje cuadrático, fluctuación del empuje, encoder y retardo), ajustado a mediciones de un Aero 2 real y con las mismas ecuaciones en Python y en MATLAB. No necesita MATLAB ni el laboratorio:

```
python python/gemelo_visual.py
python python/entrenar_visual.py gemelo_15V
python python/aero2_gemelo.py info
python python/aero2_gemelo.py entrenar gemelo_15V 1 2 3
python python/aero2_gemelo.py entrenar gemelo_24V 1 2 3
python python/evaluar_gemelo.py todo
python python/recalibrar_gemelo.py datos
```

El primero abre el gemelo visual: el Aero animado, las gráficas en vivo y controles para cambiar de controlador, mover la referencia, empujarlo y sortear plantas. El último comando recalibra el gemelo con las corridas P1, P2 y E1 a E4 del laboratorio. Para desplegar: `agente_desplegar = 'gemelo_15V'; modelo_despliegue = 'gemelo'; preparar_despliegue`. Todo está explicado en `docs/gemelo.md`.

## Carpetas

| Carpeta | Contenido |
| --- | --- |
| `matlab/` | Todo el código de MATLAB del proyecto |
| `python/` | Entrenamiento rápido, gemelo digital, recalibración y evaluación |
| `config/` | Parámetros del gemelo con sus fuentes y configuraciones de entrenamiento |
| `simulink/` | Modelos generados por `construir_modelos.m` |
| `datos/` | Corridas del Aero 2 (`E*_NN.mat`, `EXP_*.mat`) |
| `resultados/` | Modelo identificado, agentes y pesos entrenados |
| `docs/`, `index.md` | Sitio en Just the Docs |
| `prototipo/` | Prototipo en Python usado para elegir el MDP |
