import os, re, sys, subprocess, datetime
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def correr(carpeta, funcion):
    s = subprocess.run(['octave', '--no-gui', '--quiet', '--eval', funcion], cwd=os.path.join(RAIZ, 'matlab', carpeta), capture_output=True, text=True).stdout
    return [re.split(r'\s*->\s*', l.strip()) for l in s.splitlines() if '->' in l]


filas = correr('bloque_2gdl', 'probar_bloque_2gdl') + correr('gemelo2', 'verificar_gemelo2')
with open(os.path.join(RAIZ, '_includes', 'tablas', '2gdl_verificacion.md'), 'w', encoding='utf-8') as f:
    f.write('| Prueba | Resultado |\n| --- | --- |\n')
    for a, b in filas:
        f.write(f'| {a} | {b} |\n')
    f.write(f'\n<small>Generada con Octave el {datetime.datetime.now():%Y-%m-%d %H:%M}: arriba, el código del bloque fuera de Simulink contra Python con cuentas grabadas a 2 ms (incluye el paro, el rearme y el modo 0); abajo, el lazo cerrado en MATLAB con el gemelo contra Python.</small>\n')
print(len(filas), 'pruebas')
