| Parametro | Clave | Valor | Unidad | Certeza | Fuente |
| --- | --- | --- | --- | --- | --- |
| Inercia de cabeceo | `Jp` | 0.0232 | kg m^2 | alta | Manual del Aero 2 V3, Tabla 2 (CAD: 23188500.45 g mm^2) y aero2_parameters.m |
| Rigidez por gravedad | `Ksp` | 0.02443 | N m/rad | media-alta | Ajustado a mediciones de un Aero 2 real: github.com/Lmarzi/QuanserAereo-Control-Lab-Project (Politecnico di Milano, Aero 2 real, 500 Hz). Otro equipo, a nivel del mar; falta confirmarlo en el nuestro |
| Amortiguamiento viscoso | `Dp` | 0.0004828 | N m s/rad | media-alta | Ajustado a mediciones de un Aero 2 real: github.com/Lmarzi/QuanserAereo-Control-Lab-Project (Politecnico di Milano, Aero 2 real, 500 Hz). Otro equipo, a nivel del mar; falta confirmarlo en el nuestro |
| Amortiguamiento aerodinamico | `ka` | 1.552e-05 | N m s/rad por rad/s de rotor | media-alta | Ajustado a mediciones de un Aero 2 real: github.com/Lmarzi/QuanserAereo-Control-Lab-Project (Politecnico di Milano, Aero 2 real, 500 Hz). Otro equipo, a nivel del mar; falta confirmarlo en el nuestro |
| Friccion de Coulomb del pivote | `tc` | 8.26e-05 | N m | media-alta | Ajustado a mediciones de un Aero 2 real: github.com/Lmarzi/QuanserAereo-Control-Lab-Project (Politecnico di Milano, Aero 2 real, 500 Hz). Otro equipo, a nivel del mar; falta confirmarlo en el nuestro |
| Brazo del empuje | `Dt` | 0.167 | m | alta | Manual del Aero 2, Tabla 2 (0.168) y aero2_parameters.m (0.16743) |
| Resistencia del motor | `Rm` | 8.4 | ohm | alta | Manual del Aero 2, Tabla 2; sube ~0.4 %/C al calentarse el motor |
| Constante de par | `kt` | 0.042 | N m/A | alta | Manual del Aero 2, Tabla 2 |
| Constante contraelectromotriz | `km` | 0.042 | V s/rad | alta | Manual del Aero 2, Tabla 2 |
| Inercia de rotor y helice | `Jeq` | 6.483e-05 | kg m^2 | media-alta | Ajustado a mediciones de un Aero 2 real: github.com/Lmarzi/QuanserAereo-Control-Lab-Project (Politecnico di Milano, Aero 2 real, 500 Hz). Otro equipo, a nivel del mar; falta confirmarlo en el nuestro |
| Arrastre viscoso del rotor | `kv` | 8.429e-05 | N m s/rad | media-alta | Ajustado a mediciones de un Aero 2 real: github.com/Lmarzi/QuanserAereo-Control-Lab-Project (Politecnico di Milano, Aero 2 real, 500 Hz). Otro equipo, a nivel del mar; falta confirmarlo en el nuestro |
| Arrastre cuadratico de la helice | `kq` | 4.915e-07 | N m s^2/rad^2 | media-alta | Ajustado a mediciones de un Aero 2 real: github.com/Lmarzi/QuanserAereo-Control-Lab-Project (Politecnico di Milano, Aero 2 real, 500 Hz). Otro equipo, a nivel del mar; falta confirmarlo en el nuestro |
| Coeficiente de empuje | `kf` | 3.73e-06 | N s^2/rad^2 | media-alta | Ajustado a mediciones de un Aero 2 real: github.com/Lmarzi/QuanserAereo-Control-Lab-Project (Politecnico di Milano, Aero 2 real, 500 Hz). Otro equipo, a nivel del mar; falta confirmarlo en el nuestro |
| Empuje en reversa / hacia adelante | `rinv` | 0.7 | - | baja | Estimado: empuje en reversa respecto al empuje hacia adelante. Quanser solo dice que es asimetrico (l9_gain_scheduling); en Milan la guinada en reversa necesito 1.3 a 1.6 veces mas friccion al suponer empuje simetrico, lo que equivale a 0.63 a 0.75. P2 y E2 fijan la ganancia total en nuestro equipo |
| Factor de empuje del rotor 0 | `g0` | 1 | - | media | Factor de empuje del rotor 0 (frontal); 1 nominal |
| Factor de empuje del rotor 1 | `g1` | 1 | - | media | Factor de empuje del rotor 1 (trasero); 1 nominal |
| Densidad relativa del aire | `rho` | 0.76 | - | media | Calculado: densidad del aire en la IBERO Santa Fe (~2450 m, 20 C) respecto a Milan (~120 m), donde se midieron kf y kq. El manual especifica operacion hasta 2000 m |
| Voltaje muerto | `Vd` | 0.4006 | V | media-alta | Ajustado a mediciones de un Aero 2 real: github.com/Lmarzi/QuanserAereo-Control-Lab-Project (Politecnico di Milano, Aero 2 real, 500 Hz). Otro equipo, a nivel del mar; falta confirmarlo en el nuestro |
| Fluctuacion del empuje | `sigF` | 0.04 | - | media | Fluctuacion relativa del empuje de cada rotor (ruido de Ornstein-Uhlenbeck). Elegida para reproducir la oscilacion de 0.5 a 2 grados que muestra el Aero 2 real con un rotor a voltaje constante (datos del Politecnico di Milano) |
| Correlacion de la fluctuacion | `tauF` | 0.3 | s | baja | Tiempo de correlacion de la fluctuacion del empuje; estimado |
| Voltaje maximo | `Vmax` | 24 | V | alta | Manual del Aero 2: +-24 V maximo, +-18 V recomendado |
| Resolucion del encoder | `q` | 0.002182 | rad | alta | Manual del Aero 2: encoder de cabeceo de 2880 cuentas por vuelta |
| Retardo del lazo | `retardo` | 0.006 | s | baja | Estimado: USB y Rate Transition con el hardware a 2 ms. En los datos de Milan el rotor responde sin retardo apreciable a 500 Hz |
| Ruido del encoder | `pruido` | 0.02 | - | baja | Estimado: probabilidad por muestra de que la vibracion mueva una cuenta del encoder |
| Desfase del cero del encoder | `th0` | 0 | rad | media | Diferencia entre el cero del encoder (pose al arrancar QUARC) y el equilibrio; 0 si se arranca en reposo |
| Resistencia aparente del sensor de corriente | `Ri` | 8.76 | ohm | media-alta | Resistencia aparente del sensor de corriente del amplificador: i = (V - Vd - ki w)/Ri, ajustada a github.com/Lmarzi/QuanserAereo-Control-Lab-Project (Politecnico di Milano, Aero 2 real, 500 Hz) |
| Constante aparente del sensor de corriente | `ki` | 0.06 | V s/rad | media-alta | Constante aparente del sensor de corriente; solo se usa para estimar la corriente que muestra QUARC |

<small>Generada automaticamente el 2026-11-12 12:01</small>
