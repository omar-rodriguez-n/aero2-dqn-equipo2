# Entrenamiento en Python

`aero2_dqn.py` es la ruta rápida de entrenamiento. Se usa desde MATLAB con `entrenar_python('propuesto', [1 2 3])`; MATLAB le pasa la configuración en un JSON y Python devuelve `resultados/agente_*.mat` con el mismo formato que `entrenar_agente.m`.

Uso directo (sin MATLAB), con un JSON creado por `exportar_config_python.m`:

```
python aero2_dqn.py entrenar config.json
python aero2_dqn.py verificar config.json ../resultados/pol_prototipo.mat
```

Requiere `numpy` y `scipy`. Detalles en `docs/python.md`.
