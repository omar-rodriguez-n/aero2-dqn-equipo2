# Prototipo en Python/NumPy

Réplica del entorno y de un DQN equivalente al de MATLAB, usada para elegir la formulación del MDP antes de escribir el código del proyecto. No es el entregable: los resultados del proyecto salen de `matlab/`.

- `aero2.py`: modelo no lineal, entorno, red neuronal y DQN doble en NumPy, controlador RE+I y simulador de lazo cerrado.
- `exp.py`: configuraciones del estudio. Uso: `python3 exp.py "inc_gauss+ep600" 1` entrena la variante incremental con recompensa gaussiana, 600 episodios, semilla 1, y escribe `log_*.txt` y `res_*.pkl`.
- `diseno_rei.py`: comparación de juegos de polos para el RE+I.

Etiquetas de `exp.py`: `inc_gauss`, `inc_quad`, `inc_abs`, `abs_abs`, `absint_abs`, más modificadores `+dr` (aleatorización de dominio), `+hard` (red objetivo dura), `+epN` (episodios), `+sigX` (sigma de la gaussiana), `+h128` (red 128-128), `+lf4` (aprender cada 4 pasos).

El código de MATLAB reproduce a este prototipo exactamente: con los mismos pesos, `simular_lazo.m` y `aero2.py` dan el mismo IAE hasta el tercer decimal.

Requiere `numpy` y `scipy`.
