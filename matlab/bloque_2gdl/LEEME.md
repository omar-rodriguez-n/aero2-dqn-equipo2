# Bloque todo en uno para el Aero 2 en 2 GDL (helicóptero)

1. En MATLAB, dentro de esta carpeta: `crear_bloque_2gdl`. Prueba el código de los bloques contra el gemelo, arma `bloque_2gdl.slx` y lo vuelve a probar dentro de Simulink. Todo debe decir PASA.
2. Copia **un** bloque a tu modelo de Quanser:
   - **Aero2 DQN 2GDL**: la red.
   - **Aero2 LQR+I 2GDL**: el controlador clásico de comparación (mismas conexiones).
   - **Aero2 voltaje manual**: voltajes a mano (`ref_manual` = [V0 V1], máximo 10 V), solo para diagnóstico.
3. Conexiones (4 entradas, 2 salidas):
   - `cuentas_cab` ← puerto del *HIL Read Encoder Timebase* marcado **2** (cabeceo), **antes** de la ganancia a radianes.
   - `cuentas_gui` ← puerto marcado **3** (guiñada), antes de la ganancia.
   - `modo` ← *Constant*: 0 motores apagados, 1 cambios de referencia, 2 perturbaciones, 3 referencias manuales.
   - `ref_manual` ← *Constant* `[0 0]` = [cabeceo guiñada] en grados (solo se usa en modo 3; el cabeceo se limita a ±20°).
   - `V0_V1` → *Demux* de 2 → *HIL Write Analog* entradas 0 y 1.
   - `registro` → *To Host File* (y un *Scope*). Son 10 señales: θ, ψ, ref θ, ref ψ, V0, V1, modo, fase, paro, signo.
4. Al arrancar (fase 0) espera 1 s con los motores en 0. Luego (fase 1) gira el rotor trasero en reversa cada vez más fuerte (1 V/s, hasta 12 V) mientras el frontal sostiene la nariz, hasta que la guiñada se mueve 8°: así detecta el signo de la guiñada (si en reversa no se mueve, prueba hacia adelante). Después (fase 2) controla. Si ya sabes el signo, ponlo en `signo_guinada` (1 o −1) al inicio del código y se salta la fase 1.
5. Paro (los dos rotores a 0 V hasta volver a correr el modelo): 1 = cabeceo > 40°, 2 = guiñada > 250° desde el arranque, 3 = con 12 V en el rotor trasero, en los dos sentidos, la guiñada no se movió.
6. Después de cada corrida: `ver_corrida_2gdl('EXP2_seguimiento_dqn_01.mat')` grafica la corrida contra el gemelo y da las métricas.
