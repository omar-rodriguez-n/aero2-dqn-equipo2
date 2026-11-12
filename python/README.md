# Entrenamiento en Python

`aero2_dqn.py` es la ruta rápida de entrenamiento. Se usa desde MATLAB con `entrenar_python('propuesto', [1 2 3])`; MATLAB le pasa la configuración en un JSON y Python devuelve `resultados/agente_*.mat` con el mismo formato que `entrenar_agente.m`.

Uso directo (sin MATLAB), con un JSON creado por `exportar_config_python.m`:

```
python aero2_dqn.py entrenar config.json
python aero2_dqn.py verificar config.json ../resultados/pol_prototipo.mat
```

Requiere `numpy` y `scipy`. Detalles en `docs/python.md`.

## Gemelo digital

| Archivo | Uso |
| --- | --- |
| `aero2_gemelo.py` | Dinámica del gemelo, entorno (`Entorno`, `crear_gym` para Gymnasium) y entrenamiento: `python aero2_gemelo.py info` y `python aero2_gemelo.py entrenar gemelo_15V 1 2 3` |
| `evaluar_gemelo.py` | `python evaluar_gemelo.py todo`: elige los agentes principales y genera comparación, robustez, figuras y tablas |
| `recalibrar_gemelo.py` | `python recalibrar_gemelo.py datos`: ajusta el gemelo a las corridas del laboratorio; `ensayo` prueba el procedimiento con datos sintéticos |
| `calibrar_con_datos_publicos.py` | Ajuste a las mediciones reales del Politecnico di Milano (hay que clonar su repositorio) |

Los parámetros viven en `../config/gemelo_aero2.json`. `evaluar_gemelo.py` necesita además `matplotlib`; el entorno de Gymnasium, `gymnasium`.
