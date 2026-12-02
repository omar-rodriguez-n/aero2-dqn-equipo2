# Aero 2 · Cabeceo y guiñada con Deep Q-Learning

Proyecto final de Control Inteligente y Laboratorio (IBERO, Otoño 2026) — Equipo 2: Omar Rodriguez, Valerie Santos y Regina Cándano.

Una red DQN controla a la vez el cabeceo y la guiñada del Quanser Aero 2 armado como helicóptero. Se entrenó en un gemelo digital identificado con el Aero real y corre en QUARC dentro de un bloque *MATLAB Function*. En el Aero real mantiene [0° 0°] dentro de ±1° y aguanta empujones. Se compara contra un LQR con integrador.

Sitio del proyecto: https://omar-rodriguez-n.github.io/aero2-dqn-equipo2/

Para correrlo en el laboratorio: abre `simulink/laboratorio/q_aero2_2dofVORPrueba2.slx` y sigue el manual de usuario del sitio.

## Carpetas

| Carpeta | Qué tiene |
| --- | --- |
| `simulink/laboratorio/` | Modelo de Simulink que se usó en el laboratorio |
| `matlab/bloque_2gdl/` | Código de los bloques (red, LQR+I y voltaje manual), pruebas y `ver_corrida_2gdl` |
| `matlab/gemelo2/` | El gemelo en MATLAB y su verificación contra Python |
| `python/` | Gemelo, entrenamiento, evaluación y figuras |
| `config/` | Parámetros del gemelo y de cada ronda de entrenamiento |
| `resultados/2gdl/` | Pesos de las redes (`agente_gemelo2.mat` es la final) y registros de entrenamiento |
| `datos/laboratorio/` | Corridas grabadas en el Aero |
| `docs/`, `index.md`, `_includes/`, `assets/` | El sitio (Just the Docs) |
| `web/aero2_3d/` | Vista 3D en vivo |

## Cómo reproducir

Desde la raíz del repositorio, con Python 3 (numpy, scipy, matplotlib):

| Qué | Comando |
| --- | --- |
| Entrenar la ronda 17 | `python python/aero2_2gdl.py entrenar config/entrenamiento_r17.json 22` |
| Elegir entre las redes candidatas | `python python/evaluar_mano_2gdl.py salida.json 0 <candidatas>` |
| Exportar el código de los bloques | `python python/bloque_2gdl.py` |
| Resultados en simulación (red y LQR+I) | `python python/evaluar_final_2gdl.py` |
| Tablas de parámetros del gemelo | `cd python && python -c "import evaluar_2gdl as e; e.tablas_config()"` |
| Figuras y tabla de las corridas reales | `python python/analisis/figuras_lab_2gdl.py` |
| Comprobar que una corrida real usó la red | `python python/analisis/reproducir_corrida_lab.py datos/laboratorio/<archivo>.mat` |
| Verificar MATLAB contra Python | En MATLAB u Octave: `probar_bloque_2gdl` (en `matlab/bloque_2gdl`) y `verificar_gemelo2` (en `matlab/gemelo2`) |
| Ver una corrida del Aero | En MATLAB: `ver_corrida_2gdl('archivo.mat')` |

El sitio se publica solo con GitHub Actions en cada push a `main`.
