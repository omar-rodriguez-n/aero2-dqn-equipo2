| Prueba | Resultado |
| --- | --- |
| aero2_dqn_2gdl  modo 1, guinada del Aero +1: 1641 pasos, diferencia con Python 0.0e+00 V, registro 0.0e+00, signo detectado +1 | PASA |
| aero2_dqn_2gdl  modo 2, guinada del Aero +1: 1241 pasos, diferencia con Python 0.0e+00 V, registro 0.0e+00, signo detectado +1 | PASA |
| aero2_dqn_2gdl  modo 3, guinada del Aero +1: 801 pasos, diferencia con Python 0.0e+00 V, registro 0.0e+00, signo detectado +1 | PASA |
| aero2_lqr_2gdl  modo 1, guinada del Aero +1: 1641 pasos, diferencia con Python 5.7e-15 V, registro 5.7e-15, signo detectado +1 | PASA |
| aero2_lqr_2gdl  modo 2, guinada del Aero +1: 1241 pasos, diferencia con Python 5.3e-15 V, registro 5.3e-15, signo detectado +1 | PASA |
| aero2_dqn_2gdl  modo 3, guinada del Aero +1: 200 pasos, diferencia con Python 0.0e+00 V, registro 0.0e+00, signo detectado +1 | PASA |
| aero2_lqr_2gdl  modo 3, guinada del Aero +1: 200 pasos, diferencia con Python 1.8e-15 V, registro 1.8e-15, signo detectado +1 | PASA |
| paro sostenido mientras el cabeceo sigue en 50 grados 1, rearme 1.55 s despues de volver a 0 grados 1, modo 0 y de regreso reinicia el control 1, modo 0 apaga los motores 1 | PASA |
| aero2_dqn_2gdl  modo 1, guinada del Aero +1: theta 0.0e+00 deg, psi 0.0e+00 deg, voltaje 0.0e+00 V, registro 0.0e+00 | PASA |
| aero2_dqn_2gdl  modo 3, guinada del Aero +1: theta 0.0e+00 deg, psi 0.0e+00 deg, voltaje 0.0e+00 V, registro 0.0e+00 | PASA |
| aero2_dqn_2gdl  modo 2, guinada del Aero +1: theta 0.0e+00 deg, psi 0.0e+00 deg, voltaje 0.0e+00 V, registro 0.0e+00 | PASA |
| aero2_lqr_2gdl  modo 1, guinada del Aero +1: theta 2.5e-14 deg, psi 1.6e-14 deg, voltaje 5.3e-15 V, registro 5.3e-15 | PASA |

<small>Generada con Octave el 2026-11-24 14:40: arriba, el código del bloque fuera de Simulink contra Python con cuentas grabadas a 2 ms (incluye el paro, el rearme y el modo 0); abajo, el lazo cerrado en MATLAB con el gemelo contra Python.</small>
