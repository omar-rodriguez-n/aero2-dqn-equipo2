import os, sys, math
import numpy as np
import matplotlib
FOTO = sys.argv[sys.argv.index('--foto') + 1] if '--foto' in sys.argv else None
if FOTO:
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Circle
import aero2_dqn as base
import aero2_gemelo as g

D = 180 / math.pi
C = dict(fondo='#070818', panel='#0e1030', panel2='#151845', texto='#dfe2ff', tenue='#7d83c9', dqn='#9e85ff', rei='#54d1ff', rosa='#ff73c7',
         oro='#facc59', verde='#73f2a6', rojo='#ff5d7a', cuerpo='#c9ccff', sombra='#2b2f7a')


class Visor:
    def __init__(self, d, semilla, animar=True):
        self.d = d; self.cfg = d['cfg']; self.animar = animar
        self.esc = d['escenarios']['seguimiento_suave']
        self.Vsat = float(self.cfg.get('Vsat', self.cfg['Vmax']))
        self.R = []; self.P = []; self.Jx = []; self.Jy = []; self.resp = []
        plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': C['texto'], 'axes.labelcolor': C['texto'], 'xtick.color': C['tenue'], 'ytick.color': C['tenue'], 'toolbar': 'None'})
        self.fig = plt.figure(figsize=(14, 8), facecolor=C['fondo'])
        try:
            self.fig.canvas.manager.set_window_title(f'Entrenamiento del DQN sobre el gemelo · {self.cfg["nombre"]} · semilla {semilla}')
        except Exception:
            pass
        self.ae = self.fig.add_axes([0.015, 0.40, 0.40, 0.50]); self.escena()
        self.ar = self.fig.add_axes([0.055, 0.08, 0.36, 0.25])
        self.ac = self.fig.add_axes([0.49, 0.56, 0.495, 0.34])
        self.aj = self.fig.add_axes([0.49, 0.08, 0.495, 0.36])
        for ax in (self.ar, self.ac, self.aj):
            ax.set_facecolor(C['panel']); ax.grid(True, color=C['tenue'], alpha=0.22, lw=0.6); ax.tick_params(labelsize=8)
            for sp in ax.spines.values():
                sp.set_color(C['sombra'])
        self.titulo = self.fig.text(0.015, 0.955, '', fontsize=13, weight='bold', color=C['texto'])
        self.estado = self.fig.text(0.985, 0.957, '', fontsize=10.5, ha='right', family='DejaVu Sans Mono', color=C['oro'])
        self.barra_f = self.fig.add_axes([0.015, 0.925, 0.97, 0.012]); self.barra_f.axis('off'); self.barra_f.set_xlim(0, 1); self.barra_f.set_ylim(0, 1)
        self.barra_f.add_patch(plt.Rectangle((0, 0), 1, 1, color=C['panel2']))
        self.avance = plt.Rectangle((0, 0), 0, 1, color=C['dqn']); self.barra_f.add_patch(self.avance)
        self.ac.set_title('Recompensa por episodio (lo que el agente intenta subir)', fontsize=10, color=C['texto'])
        self.lR, = self.ac.plot([], [], color=C['dqn'], lw=0.6, alpha=0.35)
        self.lP, = self.ac.plot([], [], color=C['dqn'], lw=2.2, label='promedio de 25 episodios')
        self.ac.axhline(0, color=C['tenue'], lw=0.8, ls=':')
        self.ac.set_xlim(0, self.cfg['episodios']); self.ac.set_ylim(-320, 320); self.ac.set_xlabel('episodio', fontsize=9)
        self.ac.legend(loc='lower right', fontsize=8, facecolor=C['panel2'], edgecolor=C['sombra'], labelcolor=C['texto'])
        self.aj.set_title('Examen cada 25 episodios: error en 11 plantas (menor es mejor)', fontsize=10, color=C['texto'])
        self.lJ, = self.aj.semilogy([], [], '-o', color=C['rei'], ms=4, lw=1.3)
        self.lX, = self.aj.semilogy([], [], 'x', color=C['rojo'], ms=7, mew=2, label='alguna planta llegó al paro')
        self.lM, = self.aj.semilogy([], [], '*', color=C['oro'], ms=17, label='mejor hasta ahora (el que se guarda)')
        self.aj.set_xlim(0, self.cfg['episodios']); self.aj.set_ylim(150, 3000); self.aj.set_xlabel('episodio', fontsize=9); self.aj.set_ylabel('J_val', fontsize=9)
        self.aj.legend(loc='upper right', fontsize=8, facecolor=C['panel2'], edgecolor=C['sombra'], labelcolor=C['texto'])
        t = np.arange(len(self.esc['ref'])) * self.cfg['Ts']
        self.ar.step(t, self.esc['ref'] * D, where='post', color=C['oro'], lw=1.3, ls='--')
        self.ar.set_xlim(0, t[-1]); self.ar.set_ylim(-55, 55); self.ar.set_xlabel('tiempo [s]', fontsize=9); self.ar.set_ylabel('θ [deg]', fontsize=9)
        self.ar.axhspan(50, 55, color=C['rojo'], alpha=0.18); self.ar.axhspan(-55, -50, color=C['rojo'], alpha=0.18)
        self.tr = self.ar.set_title('Prueba del agente actual (aparece en el primer examen)', fontsize=10, color=C['texto'])
        self.cursor = self.ar.axvline(0, color=C['texto'], lw=0.8, alpha=0)
        self.titulo.set_text(f'Entrenamiento del DQN sobre el gemelo · {self.cfg["nombre"].replace("_", " ")} · semilla {semilla}')

    def escena(self):
        ax = self.ae
        ax.set_xlim(-1.45, 1.45); ax.set_ylim(-1.0, 0.95); ax.set_aspect('equal'); ax.axis('off')
        ax.add_patch(plt.Rectangle((-1.45, -1.0), 2.9, 1.95, color=C['panel'], zorder=0))
        r = np.random.default_rng(7)
        ax.scatter(r.uniform(-1.45, 1.45, 130), r.uniform(-1.0, 0.95, 130), s=r.uniform(0.3, 6, 130), color='white', alpha=r.uniform(0.15, 0.8, 130), zorder=1, linewidths=0)
        for rad, a in ((0.9, 0.06), (0.62, 0.08)):
            ax.add_patch(Circle((0.2, 0.15), rad, color=C['dqn'], alpha=a, zorder=1, linewidth=0))
        for sg in (-1, 1):
            for ang in (50, -50):
                ax.plot([0.95 * sg * math.cos(ang / D), 1.3 * sg * math.cos(ang / D)], [0.95 * math.sin(ang / D), 1.3 * math.sin(ang / D)], color=C['rojo'], lw=1.2, alpha=0.7, ls=(0, (3, 3)), zorder=2)
        ax.add_patch(Polygon([(-0.42, -0.95), (0.42, -0.95), (0.28, -0.8), (-0.28, -0.8)], color=C['panel2'], ec=C['tenue'], lw=1.2, zorder=3))
        ax.add_patch(Polygon([(-0.1, -0.8), (0.1, -0.8), (0.055, -0.02), (-0.055, -0.02)], color=C['sombra'], ec=C['tenue'], lw=1.2, zorder=3))
        self.refl, = ax.plot([], [], color=C['oro'], lw=1.5, ls=(0, (5, 4)), zorder=4)
        self.brillo, = ax.plot([-0.92, 0.92], [0, 0], color=C['dqn'], lw=16, solid_capstyle='round', alpha=0.25, zorder=5)
        self.cuerpo, = ax.plot([-0.92, 0.92], [0, 0], color=C['cuerpo'], lw=8, solid_capstyle='round', zorder=6)
        self.rot = [Ellipse((s * 0.92, 0), 0.5, 0.15, color=C['panel2'], ec=c, lw=2.2, zorder=7) for s, c in ((1, C['rei']), (-1, C['rosa']))]
        for e in self.rot:
            ax.add_patch(e)
        ax.add_patch(Circle((0, 0), 0.075, color=C['panel2'], ec=C['cuerpo'], lw=2, zorder=8))
        self.hud = ax.text(-1.4, 0.9, 'Esperando el primer examen...', fontsize=10, va='top', family='DejaVu Sans Mono', color=C['texto'], zorder=10,
                           bbox=dict(boxstyle='round,pad=0.45', facecolor=C['fondo'], edgecolor=C['sombra'], alpha=0.82))

    def pose(self, th, ref, texto):
        ex, ey = 0.92 * math.cos(th), 0.92 * math.sin(th)
        self.cuerpo.set_data([-ex, ex], [-ey, ey]); self.brillo.set_data([-ex, ex], [-ey, ey])
        self.brillo.set_color(C['rojo'] if abs(th) > 50 / D else C['dqn'])
        for e, s in zip(self.rot, (1, -1)):
            e.set_center((s * ex, s * ey)); e.angle = th * D
        self.refl.set_data([-1.25 * math.cos(ref), 1.25 * math.cos(ref)], [-1.25 * math.sin(ref), 1.25 * math.sin(ref)])
        self.hud.set_text(texto)

    def refrescar(self):
        self.fig.canvas.draw_idle()
        plt.pause(0.001)

    def __call__(self, i):
        self.R.append(i['R']); self.P.append(i['promedio'])
        fase = 'explorando al azar' if i['eps'] > 0.5 else ('aprendiendo' if i['eps'] > 0.03 else 'afinando')
        if i['punto'] is None and i['ep'] % 5:
            return
        x = np.arange(1, len(self.R) + 1)
        self.lR.set_data(x, self.R); self.lP.set_data(x, self.P)
        self.avance.set_width(i['ep'] / i['episodios'])
        self.estado.set_text(f'episodio {i["ep"]}/{i["episodios"]} · {fase} (ε = {i["eps"]:.2f}) · {i["pasos"] // 1000} mil pasos · {i["t"] / 60:.1f} min')
        if i['punto'] is not None:
            J, pol = i['punto']
            self.Jx.append(i['ep']); self.Jy.append(J)
            jx = np.array(self.Jx); jy = np.array(self.Jy); ok = jy < 1e4
            self.lJ.set_data(jx[ok], jy[ok]); self.lX.set_data(jx[~ok], np.full(int((~ok).sum()), 2600.0))
            if math.isfinite(i['mejor']) and i['mejor'] < 1e4:
                self.lM.set_data([i['mejor_ep']], [i['mejor']])
            th, u = g.simular_lazo(dict(tipo='dqn', pol=pol, Vsat=self.Vsat), self.d['pnom'], self.esc, self.cfg['Ts'], thlim=62 / D)
            t = np.arange(len(th)) * self.cfg['Ts']
            for k, l in enumerate(reversed(self.resp)):
                l.set_alpha(max(0.32 - 0.09 * k, 0.0)); l.set_linewidth(1.0); l.set_color(C['tenue'])
            for l in self.resp[:-4]:
                l.remove()
            self.resp = self.resp[-4:]
            self.resp.append(self.ar.plot(t, th * D, color=C['dqn'], lw=2.0)[0])
            cae = len(th) < len(self.esc['ref'])
            e = np.mean(np.abs(self.esc['ref'][:len(th)] - th)) * D
            self.tr.set_text(f'Prueba del agente del episodio {i["ep"]}: ' + ('llega al paro' if cae else f'error medio {e:.1f}°') + '  (gris: exámenes anteriores)')
            if self.animar:
                self.cursor.set_alpha(0.6)
                for k in range(0, len(th), 6):
                    self.pose(th[k], self.esc['ref'][k], f'episodio {i["ep"]} · t = {t[k]:4.1f} s\nθ = {th[k] * D:+6.1f}°  ref = {self.esc["ref"][k] * D:+4.0f}°\nu = {u[k]:+5.1f} V')
                    self.cursor.set_xdata([t[k], t[k]])
                    self.refrescar()
                self.cursor.set_alpha(0)
            else:
                self.pose(th[-1], self.esc['ref'][len(th) - 1], f'episodio {i["ep"]}\nJ_val = {J:.0f}' if J < 1e4 else f'episodio {i["ep"]}\nalguna planta llegó al paro')
        self.refrescar()


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if FOTO:
        a.remove(FOTO)
    nombre = a[0] if a else 'gemelo_15V'
    semilla = int(a[1]) if len(a) > 1 else 7
    d = g.cargar_entrenamiento(nombre, [semilla])
    if '--episodios' in sys.argv:
        d['cfg']['episodios'] = int(sys.argv[sys.argv.index('--episodios') + 1])
    v = Visor(d, semilla, '--sin-animacion' not in sys.argv and not FOTO)
    d['aviso'] = v
    if not FOTO:
        plt.show(block=False)
        v.refrescar()
    print(f'Entrenando {nombre}, semilla {semilla}, {d["cfg"]["episodios"]} episodios. Cierra la ventana o Ctrl+C para cancelar.')
    s, J, t, n = base.entrenar(d, semilla)
    print(f'Listo en {t / 60:.1f} min: J_val {J:.1f}. Guardado como resultados/agente_{nombre}_s{semilla}.mat')
    if FOTO:
        v.fig.savefig(FOTO, dpi=110, facecolor=v.fig.get_facecolor())
    else:
        v.estado.set_text(v.estado.get_text() + ' · TERMINADO')
        plt.show()
