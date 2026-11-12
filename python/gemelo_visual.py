import os, sys, math
import numpy as np
import matplotlib
if '--gif' in sys.argv or '--foto' in sys.argv:
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import animation
from matplotlib.patches import Ellipse, Polygon, Circle, FancyArrow
from matplotlib.widgets import Slider, Button, RadioButtons
import aero2_dqn as base
import aero2_gemelo as g

D = 180 / math.pi
TS = 0.05
VENTANA = 20.0
C = dict(fondo='#070818', panel='#0e1030', panel2='#151845', texto='#dfe2ff', tenue='#7d83c9', dqn='#9e85ff', rei='#54d1ff', rosa='#ff73c7',
         oro='#facc59', verde='#73f2a6', rojo='#ff5d7a', cuerpo='#c9ccff', sombra='#2b2f7a')
RES = os.path.join(g.RAIZ, 'resultados')


class Simulador:
    def __init__(self):
        self.pnom, self.cfg = g.cargar_config()
        self.ctrls = {}
        for nombre, arch, V in (('DQN 15 V', 'agente_gemelo_15V.mat', 15.0), ('DQN 24 V', 'agente_gemelo_24V.mat', 24.0)):
            f = os.path.join(RES, arch)
            if os.path.exists(f):
                self.ctrls[nombre] = dict(tipo='dqn', pol=g.cargar_pol(f), Vsat=V)
        self.ctrls['RE+I 15 V'] = g.controlador_rei(self.pnom, TS, 15.0)
        self.ctrls['Manual'] = dict(tipo='manual', Vsat=24.0)
        self.modo = next(iter(self.ctrls))
        self.rng = np.random.default_rng(1)
        self.ruido = True
        self.ref = 0.0
        self.umanual = 0.0
        self.nominal()

    def nominal(self):
        self.p = dict(self.pnom); self.etiqueta = 'planta nominal'
        self.reiniciar()

    def sortear(self):
        self.p = g.muestrear(self.pnom, dict(activa=True, escala=1.0), self.rng); self.etiqueta = 'planta sorteada'
        self.reiniciar()

    def reiniciar(self):
        self.Cn = g.constantes(self.p); self.nd = g.pasos_retardo(self.p, TS)
        self.x = (0.0, 0.0, 0.0, 0.0); self.thm = 0.0; self.west = 0.0; self.u = 0.0; self.z = 0.0
        self.v1 = self.v2 = 0.0; self.n = (0.0, 0.0); self.t = 0.0; self.paro = False; self.empuje = 0
        self.H = dict(t=[], th=[], ref=[], u=[], w0=[], w1=[], i=[])

    def cambiar(self, modo):
        self.modo = modo; self.z = 0.0

    def paso(self):
        c = self.ctrls[self.modo]
        if self.paro:
            self.u = 0.0
        elif c['tipo'] == 'manual':
            self.u = self.umanual
        else:
            self.u, self.z = base.paso_control(c, self.thm, self.west, self.ref, self.u, self.z, TS)
        v = min(max(self.u, -c['Vsat']), c['Vsat'])
        td = 0.0
        if self.empuje > 0:
            td = 0.02 * self.signo; self.empuje -= 1
        if self.ruido:
            self.n, tn = g.ruido_empuje(self.n, self.x, self.Cn, g.coef_ruido(self.p, TS), self.rng); td += tn
        self.x = g.avanzar(self.x, v, self.v1, self.v2, td, self.Cn, TS / g.NSUB, g.NSUB, self.nd)
        self.v2 = self.v1; self.v1 = v
        thn = g.medir(self.x[0], self.p if self.ruido else dict(self.p, pruido=0.0), self.rng)
        self.west = (thn - self.thm) / TS; self.thm = thn
        if c['tipo'] == 'dqn' and base.con_integral(c['pol']['modo']) and not self.paro:
            self.z = min(max(self.z + (self.ref - self.thm) * TS, -3 * c['pol']['zn']), 3 * c['pol']['zn'])
        if abs(self.x[0]) > 50 / D:
            self.paro = True
        if abs(self.x[0]) > 62 / D:
            self.x = (math.copysign(62 / D, self.x[0]), 0.0, self.x[2], self.x[3])
        self.t += TS
        i0 = max(abs(a) for a in g.corriente(v, self.x[2], self.x[3], self.p))
        for k, val in zip(('t', 'th', 'ref', 'u', 'w0', 'w1', 'i'), (self.t, self.x[0] * D, self.ref * D, v, self.x[2], self.x[3], i0)):
            self.H[k].append(val)
        n = int(VENTANA / TS)
        if len(self.H['t']) > n:
            for k in self.H:
                del self.H[k][0]

    def empujar(self, signo):
        self.empuje = 6; self.signo = signo


class Ventana:
    def __init__(self, sim):
        self.s = sim; self.pausa = False; self.fase = [0.0, 0.0]
        plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': C['texto'], 'axes.labelcolor': C['texto'], 'xtick.color': C['tenue'], 'ytick.color': C['tenue'], 'toolbar': 'None'})
        self.fig = plt.figure(figsize=(14, 8), facecolor=C['fondo'])
        try:
            self.fig.canvas.manager.set_window_title('Gemelo digital · Quanser Aero 2 · Equipo 2')
        except Exception:
            pass
        self.ax = self.fig.add_axes([0.015, 0.25, 0.52, 0.72]); self.escena()
        self.g1 = self.fig.add_axes([0.625, 0.70, 0.36, 0.25]); self.g2 = self.fig.add_axes([0.625, 0.40, 0.36, 0.24]); self.g3 = self.fig.add_axes([0.625, 0.10, 0.36, 0.24])
        self.graficas(); self.controles()
        self.fig.canvas.mpl_connect('key_press_event', self.tecla)

    def escena(self):
        ax = self.ax
        ax.set_xlim(-1.45, 1.45); ax.set_ylim(-1.05, 1.0); ax.set_aspect('equal'); ax.axis('off')
        ax.add_patch(plt.Rectangle((-1.45, -1.05), 2.9, 2.05, color=C['panel'], zorder=0))
        r = np.random.default_rng(7)
        ax.scatter(r.uniform(-1.45, 1.45, 170), r.uniform(-1.05, 1.0, 170), s=r.uniform(0.3, 7, 170), color='white', alpha=r.uniform(0.15, 0.8, 170), zorder=1, linewidths=0)
        for rad, a in ((0.95, 0.06), (0.7, 0.07), (0.45, 0.08)):
            ax.add_patch(Circle((0.25, 0.2), rad, color=C['dqn'], alpha=a, zorder=1, linewidth=0))
        ax.add_patch(Circle((-0.7, -0.3), 0.6, color=C['rei'], alpha=0.05, zorder=1, linewidth=0))
        for s in (-1, 1):
            for ang in (50, -50):
                x, y = 1.3 * s * math.cos(ang / D), 1.3 * math.sin(ang / D)
                ax.plot([0.95 * s * math.cos(ang / D), x], [0.95 * math.sin(ang / D), y], color=C['rojo'], lw=1.3, alpha=0.7, ls=(0, (3, 3)), zorder=2)
        ax.text(1.02, 0.86, 'paro 50°', color=C['rojo'], fontsize=8, alpha=0.9, zorder=3)
        ax.add_patch(Polygon([(-0.42, -0.98), (0.42, -0.98), (0.28, -0.82), (-0.28, -0.82)], color=C['panel2'], ec=C['tenue'], lw=1.2, zorder=3))
        ax.add_patch(Polygon([(-0.1, -0.82), (0.1, -0.82), (0.055, -0.02), (-0.055, -0.02)], color=C['sombra'], ec=C['tenue'], lw=1.2, zorder=3))
        self.led = Circle((0, -0.9), 0.035, color=C['verde'], zorder=4); ax.add_patch(self.led)
        self.refl, = ax.plot([], [], color=C['oro'], lw=1.6, ls=(0, (5, 4)), alpha=0.9, zorder=4)
        self.barra, = ax.plot([], [], color=C['cuerpo'], lw=9, solid_capstyle='round', zorder=6)
        self.brillo, = ax.plot([], [], color=C['dqn'], lw=17, solid_capstyle='round', alpha=0.25, zorder=5)
        ax.add_patch(Circle((0, 0), 0.075, color=C['panel2'], ec=C['cuerpo'], lw=2, zorder=8))
        self.rot = []
        for i in range(2):
            aro = Ellipse((0, 0), 0.5, 0.15, color=C['panel2'], ec=C['rei'] if i == 0 else C['rosa'], lw=2.2, zorder=7)
            disco = Ellipse((0, 0), 0.44, 0.1, color=C['rei'] if i == 0 else C['rosa'], alpha=0.15, zorder=7, linewidth=0)
            ax.add_patch(aro); ax.add_patch(disco)
            aspas = [ax.plot([], [], color='white', lw=2.2, alpha=0.9, solid_capstyle='round', zorder=8)[0] for _ in range(4)]
            self.rot.append((aro, disco, aspas))
        self.flechas = []
        self.rot_txt = [ax.text(0, 0, '', fontsize=8.5, ha='center', color=C['rei'] if i == 0 else C['rosa'], zorder=9) for i in range(2)]
        self.hud = ax.text(-1.4, 0.95, '', fontsize=10.5, va='top', family='DejaVu Sans Mono', color=C['texto'], zorder=10, linespacing=1.5, bbox=dict(boxstyle='round,pad=0.5', facecolor=C['fondo'], edgecolor=C['sombra'], alpha=0.82))
        self.aviso = ax.text(0, 0.62, '', fontsize=26, ha='center', weight='bold', color=C['rojo'], zorder=11)
        ax.text(1.4, -1.0, 'Quanser Aero 2 · cabeceo 1 GDL · Equipo 2', fontsize=8.5, ha='right', color=C['tenue'], zorder=10)

    def graficas(self):
        self.L = {}
        for ax, yl, lim in ((self.g1, 'θ [deg]', (-55, 55)), (self.g2, 'u [V]', (-25, 25)), (self.g3, 'rotores [rad/s]', (-320, 320))):
            ax.set_facecolor(C['panel']); ax.set_ylabel(yl, fontsize=9); ax.set_ylim(*lim); ax.set_xlim(-VENTANA, 0)
            ax.grid(True, color=C['tenue'], alpha=0.22, lw=0.6); ax.tick_params(labelsize=8)
            for sp in ax.spines.values():
                sp.set_color(C['sombra'])
        self.g1.axhspan(50, 55, color=C['rojo'], alpha=0.18); self.g1.axhspan(-55, -50, color=C['rojo'], alpha=0.18)
        self.L['ref'], = self.g1.step([], [], where='post', color=C['oro'], lw=1.4, ls='--', label='referencia')
        self.L['th'], = self.g1.plot([], [], color=C['dqn'], lw=2.2, label='θ')
        self.g1.legend(loc='upper left', fontsize=8, ncol=2, facecolor=C['panel2'], edgecolor=C['sombra'], labelcolor=C['texto'])
        self.L['u'], = self.g2.step([], [], where='post', color=C['verde'], lw=1.6)
        self.L['w0'], = self.g3.plot([], [], color=C['rei'], lw=1.6, label='rotor 0')
        self.L['w1'], = self.g3.plot([], [], color=C['rosa'], lw=1.6, label='rotor 1')
        self.g3.legend(loc='upper left', fontsize=8, ncol=2, facecolor=C['panel2'], edgecolor=C['sombra'], labelcolor=C['texto'])
        self.g3.set_xlabel('tiempo [s] (últimos 20 s)', fontsize=9)
        self.metr = self.g1.set_title('', fontsize=10, color=C['texto'], loc='right')

    def controles(self):
        f = self.fig
        ar = f.add_axes([0.015, 0.02, 0.135, 0.2], facecolor=C['panel'])
        self.radio = RadioButtons(ar, list(self.s.ctrls), activecolor=C['dqn'])
        for t in self.radio.labels:
            t.set_color(C['texto']); t.set_fontsize(10)
        ar.set_title('Controlador', fontsize=10, color=C['tenue'])
        self.radio.on_clicked(self.s.cambiar)
        self.sref = Slider(f.add_axes([0.235, 0.165, 0.29, 0.03], facecolor=C['panel2']), 'Referencia [°]', -40, 40, valinit=0, valstep=1, color=C['oro'])
        self.sman = Slider(f.add_axes([0.235, 0.115, 0.29, 0.03], facecolor=C['panel2']), 'Voltaje manual [V]', -15, 15, valinit=0, valstep=0.1, color=C['verde'])
        for sl in (self.sref, self.sman):
            sl.label.set_color(C['texto']); sl.valtext.set_color(C['texto']); sl.label.set_fontsize(9.5); sl.track.set_facecolor(C['sombra'])
        self.sref.on_changed(lambda v: setattr(self.s, 'ref', v / D))
        self.sman.on_changed(lambda v: setattr(self.s, 'umanual', v))
        self.bot = []
        for i, (txt, fn) in enumerate((('Empujón ↑', lambda e: self.s.empujar(1)), ('Empujón ↓', lambda e: self.s.empujar(-1)), ('Pausa', self.pausar),
                                       ('Reiniciar', lambda e: self.s.reiniciar()), ('Planta nominal', lambda e: self.s.nominal()), ('Sortear planta', lambda e: self.s.sortear()))):
            b = Button(f.add_axes([0.165 + 0.063 * i, 0.03, 0.058, 0.045]), txt, color=C['panel2'], hovercolor=C['sombra'])
            b.label.set_color(C['texto']); b.label.set_fontsize(8.5); b.on_clicked(fn); self.bot.append(b)
        self.bruido = Button(f.add_axes([0.543, 0.03, 0.05, 0.045]), 'Ruido: sí', color=C['panel2'], hovercolor=C['sombra'])
        self.bruido.label.set_color(C['texto']); self.bruido.label.set_fontsize(8.5); self.bruido.on_clicked(self.alternar_ruido)
        f.text(0.165, 0.218, 'Teclas: ← → referencia · ↑ ↓ empujón · espacio pausa · R reiniciar · N / S planta · 1 a 4 controlador', fontsize=8, color=C['tenue'])

    def alternar_ruido(self, e=None):
        self.s.ruido = not self.s.ruido
        self.bruido.label.set_text('Ruido: sí' if self.s.ruido else 'Ruido: no')

    def pausar(self, e=None):
        self.pausa = not self.pausa
        self.bot[2].label.set_text('Seguir' if self.pausa else 'Pausa')

    def tecla(self, e):
        k = e.key
        if k in ('left', 'right'):
            self.sref.set_val(min(max(self.sref.val + (5 if k == 'right' else -5), -40), 40))
        elif k in ('up', 'down'):
            self.s.empujar(1 if k == 'up' else -1)
        elif k == ' ':
            self.pausar()
        elif k == 'r':
            self.s.reiniciar()
        elif k == 'n':
            self.s.nominal()
        elif k == 's':
            self.s.sortear()
        elif k in '1234' and int(k) <= len(self.s.ctrls):
            self.radio.set_active(int(k) - 1)

    def dibujar(self, _=None):
        s = self.s
        if not self.pausa:
            s.paso()
        th = s.x[0]; L = 0.92
        ex, ey = math.cos(th), math.sin(th)
        self.barra.set_data([-L * ex, L * ex], [-L * ey, L * ey]); self.brillo.set_data([-L * ex, L * ex], [-L * ey, L * ey])
        self.brillo.set_color(C['rojo'] if s.paro else C['dqn'])
        self.refl.set_data([-1.25 * math.cos(s.ref), 1.25 * math.cos(s.ref)], [-1.25 * math.sin(s.ref), 1.25 * math.sin(s.ref)])
        for f in self.flechas:
            f.remove()
        self.flechas = []
        F = g.par_rotores(s.x[2], 0.0, s.p) / s.p['Dt'], g.par_rotores(0.0, s.x[3], s.p) / s.p['Dt']
        for i, sg in enumerate((1, -1)):
            cx, cy = sg * L * ex, sg * L * ey
            aro, disco, aspas = self.rot[i]
            for o in (aro, disco):
                o.set_center((cx, cy)); o.angle = th * D
            w = s.x[2 + i]
            self.fase[i] += w * TS * 0.35
            disco.set_alpha(min(0.12 + abs(w) / 500, 0.55))
            for j, a in enumerate(aspas):
                c = math.cos(self.fase[i] + j * math.pi / 4) * 0.21
                a.set_data([cx - c * ex, cx + c * ex], [cy - c * ey, cy + c * ey]); a.set_alpha(max(0.9 - abs(w) / 220, 0.25))
            f = F[i] * sg
            if abs(f) > 1e-3:
                m = min(0.08 + abs(f) * 5.5, 0.6) * math.copysign(1, f)
                self.flechas.append(self.ax.add_patch(FancyArrow(cx, cy, -m * ey, m * ex, width=0.022, head_width=0.075, head_length=0.06, color=C['rei'] if i == 0 else C['rosa'], alpha=0.95, zorder=9, length_includes_head=True)))
            self.rot_txt[i].set_position((cx, cy - 0.19 if abs(th) < 0.6 else cy - 0.24)); self.rot_txt[i].set_text(f'M{i}: {sg * s.v1:+.1f} V')
        c = s.ctrls[s.modo]
        i_max = s.H['i'][-1] if s.H['i'] else 0.0
        self.hud.set_text(f't = {s.t:6.1f} s      {s.modo} · {s.etiqueta}\nθ = {th * D:+6.1f}°     ref = {s.ref * D:+5.0f}°     error = {(s.ref - th) * D:+5.1f}°\n'
                          f'u = {s.v1:+6.2f} V   rotores = {s.x[2]:+5.0f} / {s.x[3]:+5.0f} rad/s   corriente ≈ {i_max:4.2f} A')
        self.aviso.set_text('PARO · pulsa Reiniciar' if s.paro else '')
        self.led.set_color(C['rojo'] if s.paro else C['verde'])
        if s.H['t']:
            t = np.array(s.H['t']) - s.t
            for k in ('th', 'ref', 'u', 'w0', 'w1'):
                self.L[k].set_data(t, s.H[k])
            n = int(8 / TS)
            e = np.array(s.H['ref'][-n:]) - np.array(s.H['th'][-n:])
            self.metr.set_text(f'error medio de los últimos 8 s: {np.mean(np.abs(e)):.2f}°')
        return []

    def correr(self):
        self.anim = animation.FuncAnimation(self.fig, self.dibujar, interval=TS * 1000, cache_frame_data=False)
        plt.show()

    def demo(self, archivo, gif):
        guion = {20: ('ref', 20), 150: ('ref', -25), 280: ('emp', 1), 360: ('ref', 10), 470: ('ctrl', 'RE+I 15 V'), 500: ('ref', -15), 620: ('ref', 0)}
        cuadros = []
        def paso(k):
            for _ in range(2):
                a = guion.get(self.s.H['t'].__len__() and int(round(self.s.t / TS)))
                if a:
                    if a[0] == 'ref':
                        self.sref.set_val(a[1])
                    elif a[0] == 'emp':
                        self.s.empujar(a[1])
                    elif a[1] in self.s.ctrls:
                        self.radio.set_active(list(self.s.ctrls).index(a[1]))
                self.dibujar()
            return []
        if gif:
            an = animation.FuncAnimation(self.fig, paso, frames=360, blit=False)
            an.save(archivo, writer=animation.PillowWriter(fps=10), dpi=62)
        else:
            for k in range(130):
                paso(k)
            self.fig.savefig(archivo, dpi=110, facecolor=self.fig.get_facecolor())
        print('Guardado', archivo)


if __name__ == '__main__':
    v = Ventana(Simulador())
    if '--gif' in sys.argv:
        v.demo(sys.argv[sys.argv.index('--gif') + 1], True)
    elif '--foto' in sys.argv:
        v.demo(sys.argv[sys.argv.index('--foto') + 1], False)
    else:
        v.correr()
