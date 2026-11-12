| Configuracion | IAE seguimiento | e_ss prom [deg] | e_ss max [deg] | e_ss con par externo [deg] | IAE con +/-2 % (min - max) | e_ss max peor +/-2 % [deg] | IAE planta alterna | e_ss planta alterna [deg] |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Incr. + gaussiana, 400 ep, seleccion antigua | 101.7 | 0.34 | 0.73 | 0.11 | 97.2 - 105.8 | 0.41 | 141.2 | 0.52 |
| Incr. + gaussiana, 400 ep, seleccion antigua (semilla 1) | 368.0 | 7.26 | 39.96 | 0.78 | 116.6 - 383.1 | 7.76 | 351.9 | 6.07 |
| Incr. + gaussiana, 600 ep (semilla 1) | 105.2 | 0.20 | 0.61 | 0.12 | 98.7 - 117.0 | 0.24 | 162.9 | 0.73 |
| Incr. + gaussiana, 600 ep (semilla 2) | 100.2 | 0.18 | 0.55 | 0.16 | 97.5 - 106.6 | 0.33 | 166.6 | 0.98 |
| Incr. + gaussiana, 800 ep | 99.9 | 0.37 | 0.84 | 0.07 | 98.0 - 107.7 | 0.46 | 159.6 | 1.23 |
| Incr. + gaussiana sigma = 2 grados | 114.2 | 0.56 | 1.68 | 0.13 | 111.5 - 120.6 | 0.70 | 150.5 | 0.62 |
| Incr. + gaussiana, red objetivo dura C = 1000 | 143.5 | 1.52 | 2.45 | 1.63 | 139.4 - 148.9 | 1.66 | 178.1 | 1.75 |
| Incr. + gaussiana, red 128-128 | 101.4 | 0.26 | 0.50 | 0.05 | 96.9 - 103.6 | 0.29 | 148.0 | 0.91 |
| Incr. + gaussiana, aprende cada 4 pasos | 120.3 | 0.71 | 1.71 | 0.68 | 113.3 - 125.4 | 0.98 | 192.9 | 1.54 |
| Incr. + gaussiana + aleatorizacion de dominio | 107.5 | 0.30 | 0.77 | 0.29 | 99.1 - 111.9 | 0.47 | 135.1 | 0.57 |
| Incr. + cuadratica | 466.1 | 9.56 | 17.99 | 8.69 | 456.4 - 474.2 | 9.81 | 415.6 | 7.96 |
| Incr. + absoluta | 195.9 | 2.89 | 4.47 | 2.06 | 185.4 - 200.5 | 3.10 | 222.7 | 2.89 |
| Absoluta 21 niveles | 109.5 | 1.39 | 2.71 | 0.98 | 102.3 - 111.8 | 1.45 | 140.6 | 0.92 |
| Absoluta + integral del error | 138.4 | 1.73 | 3.01 | 1.60 | 130.9 - 141.7 | 1.73 | 196.8 | 2.74 |

<small>Prototipo en Python/NumPy (prototipo/). Referencia: RE+I por reubicacion de polos, IAE 85.6, e_ss 0.03 deg; en planta alterna IAE 96.5.</small>
