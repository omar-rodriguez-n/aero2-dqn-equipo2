# Aero 2 · Control de cabeceo con Deep Q-Learning

Proyecto final de Control Inteligente y Laboratorio (IBERO, Otoño 2026) — Equipo 2: Omar, Valerie y Regina.

Agente DQN que controla el ángulo de cabeceo del Quanser Aero 2 (1 GDL), entrenado sobre un modelo no lineal identificado en la planta real y transferido con QUARC. Se compara contra una retroalimentación de estados con acción integral diseñada por reubicación de autovalores.

**Sitio del proyecto:** https://USUARIO.github.io/aero2-dqn-equipo2/ (reemplazar `USUARIO` aquí y en `_config.yml`)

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

## Carpetas

| Carpeta | Contenido |
| --- | --- |
| `matlab/` | Todo el código del proyecto |
| `simulink/` | Modelos generados por `construir_modelos.m` |
| `datos/` | Corridas del Aero 2 (`E*_NN.mat`, `EXP_*.mat`) |
| `resultados/` | Modelo identificado, agentes y pesos entrenados |
| `docs/`, `index.md` | Sitio en Just the Docs |
| `prototipo/` | Prototipo en Python usado para elegir el MDP |
