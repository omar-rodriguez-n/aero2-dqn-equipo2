| Parámetro | Símbolo | Valor | Fuente | Certeza |
| --- | --- | --- | --- | --- |
| Inercia de cabeceo [kg m²] | `Jp` | 0.0232 | Manual del Aero 2 (CAD): 2.32e-2 kg m2 | alta |
| Rigidez de cabeceo [N m/rad] | `Ksp` | 0.02422 | Periodo libre de 6.15 s medido en nuestro Aero el 12 nov (Jp w^2); Quanser reporta 0.00744 en su identificacion lineal de 2 GDL | media |
| Amortiguamiento de cabeceo [N m s/rad] | `Dp` | 0.00354 | Decaimiento de 0.65 por ciclo medido el 12 nov | media |
| Fricción seca de cabeceo [N m] | `tc` | 5e-05 | Gemelo de 1 GDL (mediciones de otro Aero 2) | media |
| Brazo de los rotores [m] | `Dt` | 0.168 | Manual del Aero 2: 0.168 m | alta |
| Inercia de guiñada en θ = 0 [kg m²] | `Jy0` | 0.0238 | Manual del Aero 2 (CAD): 2.38e-2 kg m2 | alta |
| Inercia de los rotores en el brazo [kg m²] | `Jc` | 0.02 | Masa de los dos conjuntos de rotor a 0.168 m del pivote (~0.43 kg cada uno): la inercia de guinada baja como Jy0 - Jc sin^2(theta) | media |
| Amortiguamiento de guiñada [N m s/rad] | `Dy` | 0.00192 | Identificacion lineal de Quanser para el helicoptero de 2 GDL (aero2_parameters_id.m) | baja |
| Fricción seca de guiñada [N m] | `tcy` | 0.0005 | Orden de magnitud de la friccion seca de guinada en Dyvik et al. (Quanser Aero, 2023) | baja |
| Reacción del rotor trasero sobre el cabeceo [–] | `kp` | 0.28 | Par de reaccion del rotor trasero sobre el cabeceo, escalado para reproducir Kpy/Kyy = 0.22 de Quanser | baja |
| Reacción del rotor frontal sobre la guiñada [–] | `ky` | -1.26 | Par de reaccion del rotor frontal sobre la guinada, escalado para reproducir Kyp/Kpp = -0.99 de Quanser | baja |
| Coeficiente giroscópico [kg m²] | `cg` | 6.483e-05 | Efecto giroscopico Jeq*omega del rotor frontal; el signo depende del sentido de giro de la helice | baja |
| Factor de empuje del rotor frontal [–] | `g0` | 1.2 | Empuje 21 % mayor que el de las mediciones publicas, medido el 12 nov | media |
| Factor de empuje del rotor trasero [–] | `g1` | 1.2 | Igual que g0 mientras no se mida el rotor trasero | baja |
| Empuje en reversa / empuje adelante [–] | `rinv` | 0.7 | Rm, kt, km, Jeq, kv, kq, kf, rinv, Vd ajustados con mediciones de otro Aero 2 real (Politecnico di Milano) y Vd con nuestro Aero | alta |
| Densidad del aire relativa (altitud) [–] | `rho` | 0.76 | Gemelo de 1 GDL (mediciones de otro Aero 2) | media |
| Zona muerta [V] | `Vd` | 0.3 | Rm, kt, km, Jeq, kv, kq, kf, rinv, Vd ajustados con mediciones de otro Aero 2 real (Politecnico di Milano) y Vd con nuestro Aero | alta |
| Retardo [s] | `retardo` | 0.006 | Gemelo de 1 GDL (mediciones de otro Aero 2) | media |

<small>Generada automaticamente el 2026-11-13 14:15</small>
