# Bloques de Simulink para el Aero 2 en 2 GDL (helicóptero)

1. En MATLAB, dentro de esta carpeta: `crear_bloque_2gdl`. Prueba los controladores contra el gemelo, arma `bloque_2gdl.slx` con tres bloques y los vuelve a probar dentro de Simulink. Todo debe decir PASA.
2. Copia a tu modelo de Quanser **uno** de los tres bloques:
   - **Prueba manual 2 GDL**: voltajes a mano (máximo 10 V). Para revisar signos al inicio de cada sesión.
   - **DQN 2 GDL**: la red.
   - **LQR+I 2 GDL**: el controlador clásico de comparación.
3. Conexiones:
   - `cuentas_cab` ← salida 1 del *HIL Read Encoder Timebase* (cabeceo), **antes** de la ganancia a radianes.
   - `cuentas_gui` ← salida 2 del mismo bloque (guiñada), antes de la ganancia.
   - `ref_cab_grados`, `ref_gui_grados` ← constantes o *Repeating Sequence Stair* (en grados).
   - `habilitar` ← constante 1.
   - `V0_V1` → *Demux* de 2 → *HIL Write Analog* entradas 1 y 2.
   - `angulos_grados`, `u`, `ref_cab_grados`, `ref_gui_grados`, `paro` → *Mux* de 7 → *To Host File* (`EXP2_<escenario>_<controlador>_<nn>.mat`).
4. Signos: con la prueba manual, V0 > 0 debe subir la nariz y V1 > 0 debe aumentar la guiñada que marca `angulos_grados(2)`. Si alguno sale al revés, cambia `signo_V0`, `signo_V1`, `signo_cabeceo` o `signo_guinada` al inicio del código de **los tres** bloques.
5. Paro: el cabeceo pasa de 40° o la guiñada de 300° → los dos rotores a 0 V hasta volver a correr el modelo.
