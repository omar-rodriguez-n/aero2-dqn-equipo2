| Parámetro | Símbolo | Valor | Fuente | Certeza |
| --- | --- | --- | --- | --- |
| Inercia de cabeceo [kg m²] | `Jp` | 0.02071 | Manual del Aero 2 (CAD): 2.32e-2 kg m2 | alta |
| Rigidez de cabeceo [N m/rad] | `Ksp` | 0.004011 | Recalibrado con las Corridas del 17 nov (EXP2_ident_guinada_01 y EXP2_manual_dqn_01; con los motores volteados, ver resultados experimentales); el 13 nov habia dado 0.0074, igual que Quanser para el helicoptero | media |
| Amortiguamiento de cabeceo [N m s/rad] | `Dp` | 0.0003855 | Recalibrado con las Corridas del 17 nov (EXP2_ident_guinada_01 y EXP2_manual_dqn_01; con los motores volteados, ver resultados experimentales) | media |
| Fricción seca de cabeceo [N m] | `tc` | 0.0001869 | Recalibrado con las Corridas del 17 nov (EXP2_ident_guinada_01 y EXP2_manual_dqn_01; con los motores volteados, ver resultados experimentales) | media |
| Brazo de los rotores [m] | `Dt` | 0.168 | Manual del Aero 2: 0.168 m | alta |
| Inercia de guiñada en θ = 0 [kg m²] | `Jy0` | 0.0238 | Manual del Aero 2 (CAD): 2.38e-2 kg m2 | alta |
| Inercia de los rotores en el brazo [kg m²] | `Jc` | 0.02 | Masa de los dos conjuntos de rotor a 0.168 m del pivote (~0.43 kg cada uno): la inercia de guinada baja como Jy0 - Jc sin^2(theta) | media |
| Amortiguamiento de guiñada [N m s/rad] | `Dy` | 0.019 | Identificado el 17 nov solo con tramos en que la guinada se mueve sin manos (EXP2_dqn_final_01 y EXP2_manual_dqn_01), con Jy0 fija; los motores estaban volteados: 0.015 a 0.024 | media-baja |
| Fricción seca de guiñada [N m] | `tcy` | 0.0028 | Identificado el 17 nov solo con tramos en que la guinada se mueve sin manos (EXP2_dqn_final_01 y EXP2_manual_dqn_01), con Jy0 fija; los motores estaban volteados: 0.0017 a 0.0039 | media-baja |
| Reacción del rotor trasero sobre el cabeceo [–] | `kp` | 0.4731 | Recalibrado con las Corridas del 17 nov (EXP2_ident_guinada_01 y EXP2_manual_dqn_01; con los motores volteados, ver resultados experimentales) | media |
| Reacción del rotor frontal sobre la guiñada [–] | `ky` | -0.06 | Identificado el 17 nov solo con tramos en que la guinada se mueve sin manos (EXP2_dqn_final_01 y EXP2_manual_dqn_01), con Jy0 fija; los motores estaban volteados: -0.12 a 0 (casi sin efecto del rotor frontal sobre la guinada) | baja |
| Coeficiente giroscópico [kg m²] | `cg` | 6.483e-05 | Efecto giroscopico Jeq*omega del rotor frontal; el signo depende del sentido de giro de la helice | baja |
| Factor de empuje del rotor frontal [–] | `g0` | 1.16 | Recalibrado con las Corridas del 17 nov (EXP2_ident_guinada_01 y EXP2_manual_dqn_01; con los motores volteados, ver resultados experimentales) | media |
| Factor de empuje del rotor trasero [–] | `g1` | 0.68 | Identificado el 17 nov solo con tramos en que la guinada se mueve sin manos (EXP2_dqn_final_01 y EXP2_manual_dqn_01), con Jy0 fija; los motores estaban volteados: 0.64 a 0.72 | media-baja |
| Empuje en reversa / empuje adelante [–] | `rinv` | 0.6374 | Rm, kt, km, Jeq, kv, kq, kf, rinv, Vd ajustados con mediciones de otro Aero 2 real (Politecnico di Milano) y Vd con nuestro Aero | alta |
| Empuje en reversa del rotor trasero [–] | `rinv1` | 0.79 | Identificado el 17 nov solo con tramos en que la guinada se mueve sin manos (EXP2_dqn_final_01 y EXP2_manual_dqn_01), con Jy0 fija; los motores estaban volteados | media-baja |
| Rigidez del tope [N m/rad] | `ktope` | 20 | Topes mecanicos del cabeceo en +-50 grados, ajustados a los rebotes reales en +49.5, +52.5 y -50 grados (restitucion ~0.3) | media |
| Amortiguamiento del tope [N m s/rad] | `ctope` | 0.45 | Topes mecanicos del cabeceo en +-50 grados, ajustados a los rebotes reales en +49.5, +52.5 y -50 grados (restitucion ~0.3) | media |
| Densidad del aire relativa (altitud) [–] | `rho` | 0.76 | Gemelo de 1 GDL (mediciones de otro Aero 2) | media |
| Zona muerta [V] | `Vd` | 0.3 | Rm, kt, km, Jeq, kv, kq, kf, rinv, Vd ajustados con mediciones de otro Aero 2 real (Politecnico di Milano) y Vd con nuestro Aero | alta |
| Retardo [s] | `retardo` | 0.006 | Gemelo de 1 GDL (mediciones de otro Aero 2) | media |

<small>Generada automaticamente el 2026-11-24 14:41</small>
