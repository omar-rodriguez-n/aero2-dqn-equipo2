| Planta | Escenario | Controlador | IAE [deg s] | e_ss prom [deg] | e_ss max [deg] | Mp [%] | t_s prom [s] | Desv. max pert. [deg] | TV [V] |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| modelo de entrenamiento | seguimiento | DQN nominal | 100.2 | 0.18 | 0.55 | 18.9 | 3.22 | 0.00 | 778 |
| modelo de entrenamiento | seguimiento | DQN con aleatorizacion | 107.5 | 0.30 | 0.77 | 6.9 | 3.45 | 0.00 | 1786 |
| modelo de entrenamiento | seguimiento | RE+I (reubicacion de polos) | 85.6 | 0.03 | 0.05 | 12.4 | 2.64 | 0.00 | 1403 |
| modelo de entrenamiento | perturbacion par | DQN nominal | 28.1 | 0.16 | 0.28 | 20.0 | 25.75 | 3.00 | 275 |
| modelo de entrenamiento | perturbacion par | DQN con aleatorizacion | 37.1 | 0.29 | 0.50 | 25.5 | 20.65 | 3.83 | 1505 |
| modelo de entrenamiento | perturbacion par | RE+I (reubicacion de polos) | 15.7 | 0.01 | 0.01 | 14.0 | 20.80 | 2.10 | 787 |
| modelo de entrenamiento | perturbacion voltaje | DQN nominal | 30.2 | 0.27 | 0.50 | 9.6 | 27.50 | 4.22 | 282 |
| modelo de entrenamiento | perturbacion voltaje | DQN con aleatorizacion | 37.3 | 0.19 | 0.30 | 14.7 | 20.35 | 2.48 | 1504 |
| modelo de entrenamiento | perturbacion voltaje | RE+I (reubicacion de polos) | 16.1 | 0.01 | 0.02 | 10.8 | 21.10 | 1.96 | 783 |
| modelo con no linealidades no modeladas | seguimiento | DQN nominal | 166.6 | 0.98 | 1.94 | 27.8 | 6.90 | 0.00 | 800 |
| modelo con no linealidades no modeladas | seguimiento | DQN con aleatorizacion | 135.1 | 0.57 | 1.05 | 9.0 | 5.19 | 0.00 | 1718 |
| modelo con no linealidades no modeladas | seguimiento | RE+I (reubicacion de polos) | 96.5 | 0.04 | 0.10 | 20.4 | 1.84 | 0.00 | 1302 |
| modelo con no linealidades no modeladas | perturbacion par | DQN nominal | 39.2 | 0.61 | 1.22 | 29.1 | 29.05 | 4.37 | 436 |
| modelo con no linealidades no modeladas | perturbacion par | DQN con aleatorizacion | 33.6 | 0.42 | 0.81 | 25.2 | 28.65 | 3.78 | 1462 |
| modelo con no linealidades no modeladas | perturbacion par | RE+I (reubicacion de polos) | 17.6 | 0.00 | 0.01 | 24.3 | 21.55 | 3.65 | 782 |
| modelo con no linealidades no modeladas | perturbacion voltaje | DQN nominal | 41.1 | 0.59 | 1.17 | 16.3 | 29.05 | 4.94 | 428 |
| modelo con no linealidades no modeladas | perturbacion voltaje | DQN con aleatorizacion | 35.3 | 0.35 | 0.67 | 8.1 | 26.30 | 3.80 | 1444 |
| modelo con no linealidades no modeladas | perturbacion voltaje | RE+I (reubicacion de polos) | 15.8 | 0.00 | 0.01 | 8.2 | 20.80 | 2.16 | 667 |

<small>Prototipo con el codigo de MATLAB (ejecutado en Octave), modelo del Cuadro 3, 2026-11-05 18:22</small>
