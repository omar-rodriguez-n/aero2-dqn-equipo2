| Parámetro | Símbolo | Valor | Fuente | Certeza |
| --- | --- | --- | --- | --- |
| Inercia de cabeceo [kg m²] | `Jp` | 0.0232 | Manual del Aero 2 (CAD): 2.32e-2 kg m2 | alta |
| Rigidez de cabeceo [N m/rad] | `Ksp` | 0.007364 | Ajustado con la corrida del 13 nov en nuestro Aero como helicoptero (datos/laboratorio/lab_13nov_ident2dof.mat); coincide con 0.00744 de Quanser para el helicoptero | media-alta |
| Amortiguamiento de cabeceo [N m s/rad] | `Dp` | 0.001691 | Ajustado con la corrida del 13 nov en nuestro Aero como helicoptero (datos/laboratorio/lab_13nov_ident2dof.mat) | media-alta |
| Fricción seca de cabeceo [N m] | `tc` | 2.442e-05 | Ajustado con la corrida del 13 nov en nuestro Aero como helicoptero (datos/laboratorio/lab_13nov_ident2dof.mat) | media |
| Brazo de los rotores [m] | `Dt` | 0.168 | Manual del Aero 2: 0.168 m | alta |
| Inercia de guiñada en θ = 0 [kg m²] | `Jy0` | 0.0238 | Manual del Aero 2 (CAD): 2.38e-2 kg m2 | alta |
| Inercia de los rotores en el brazo [kg m²] | `Jc` | 0.02 | Masa de los dos conjuntos de rotor a 0.168 m del pivote (~0.43 kg cada uno): la inercia de guinada baja como Jy0 - Jc sin^2(theta) | media |
| Amortiguamiento de guiñada [N m s/rad] | `Dy` | 0.00192 | Identificacion lineal de Quanser para el helicoptero de 2 GDL (aero2_parameters_id.m) | baja |
| Fricción seca de guiñada [N m] | `tcy` | 0.002 | 13 nov: con 3 V en un rotor (0.0007 N m) la guinada no se movio; Dyvik et al. reportan ~0.004-0.005 N m de friccion estatica. Se sortea entre 0.0008 y 0.005 | media |
| Reacción del rotor trasero sobre el cabeceo [–] | `kp` | 0.5106 | Ajustado con la corrida del 13 nov en nuestro Aero como helicoptero (datos/laboratorio/lab_13nov_ident2dof.mat) | media |
| Reacción del rotor frontal sobre la guiñada [–] | `ky` | -1.26 | Reaccion del rotor frontal sobre la guinada en el marco del bloque (psi positivo = hacia donde empuja V1 > 0). En la identificacion de Quanser para el helicoptero Kyp/Kyy < 0 y Kpy > 0; nuestro Aero tambien dio kp > 0 (V1 > 0 sube la nariz), asi que se toma ky < 0. Se sortea entre -1.7 y -0.6 | baja |
| Coeficiente giroscópico [kg m²] | `cg` | 6.483e-05 | Efecto giroscopico Jeq*omega del rotor frontal; el signo depende del sentido de giro de la helice | baja |
| Factor de empuje del rotor frontal [–] | `g0` | 0.8129 | Ajustado con la corrida del 13 nov en nuestro Aero como helicoptero (datos/laboratorio/lab_13nov_ident2dof.mat) | media |
| Factor de empuje del rotor trasero [–] | `g1` | 0.81 | Igual que g0 (mismas helices) mientras no se mida la guinada | baja |
| Empuje en reversa / empuje adelante [–] | `rinv` | 0.7 | Rm, kt, km, Jeq, kv, kq, kf, rinv, Vd ajustados con mediciones de otro Aero 2 real (Politecnico di Milano) y Vd con nuestro Aero | alta |
| Densidad del aire relativa (altitud) [–] | `rho` | 0.76 | Gemelo de 1 GDL (mediciones de otro Aero 2) | media |
| Zona muerta [V] | `Vd` | 0.3 | Rm, kt, km, Jeq, kv, kq, kf, rinv, Vd ajustados con mediciones de otro Aero 2 real (Politecnico di Milano) y Vd con nuestro Aero | alta |
| Retardo [s] | `retardo` | 0.006 | Gemelo de 1 GDL (mediciones de otro Aero 2) | media |

<small>Generada automaticamente el 2026-11-17 01:40</small>
