const Aero = (() => {
  const NSUB = 5;
  const PI = Math.PI;

  function envolver(e) {
    const q = 2 * PI;
    let r = (e + PI) % q;
    if (r < 0) r += q;
    return r - PI;
  }

  function lim(x, a) {
    return Math.min(Math.max(x, -a), a);
  }

  function constantes(p) {
    const baseF = p.Dt * p.kf * p.rho;
    const cs = baseF * (1 + p.rinv) / 2, ca = baseF * (1 - p.rinv) / 2;
    const r1 = p.rinv1 !== undefined ? p.rinv1 : p.rinv;
    const cs1 = baseF * (1 + r1) / 2, ca1 = baseF * (1 - r1) / 2;
    return [p.kt / (p.Rm * p.Jeq), (p.kt * p.km / p.Rm + p.kv) / p.Jeq, p.kq * p.rho / p.Jeq, p.Vd,
      cs * p.g0, ca * p.g0, cs1 * p.g1, ca1 * p.g1, 1 / p.Jp, p.Dp, p.ka, p.Ksp, p.tc, p.th0,
      p.Jy0, p.Jc, p.Dy, p.tcy, p.kay, p.kp, p.ky, p.cg, p.Jeq,
      p.tope_inf !== undefined ? p.tope_inf : -10, p.tope_sup !== undefined ? p.tope_sup : 10, p.ktope || 0, p.ctope || 0];
  }

  function derivada(th, w, ps, r, a, b, v0, v1, tdp, tdy, C) {
    const [a1, a2, a3, Vd, s0, c0, s1, c1, iJp, Dp, ka, Ksp, tc, th0, Jy0, Jc, Dy, tcy, kay, kp, ky, cg, Jeq, ti, ts, kto, cto] = C;
    const e0 = v0 - 0.5 * (Math.abs(v0 + Vd) - Math.abs(v0 - Vd));
    const e1 = v1 - 0.5 * (Math.abs(v1 + Vd) - Math.abs(v1 - Vd));
    const aa = Math.abs(a), ab = Math.abs(b);
    const m0 = a1 * e0 - a2 * a, m1 = a1 * e1 - a2 * b;
    const st = Math.sin(th), ct = Math.cos(th);
    const T0 = s0 * a * aa + c0 * a * a;
    const T1 = s1 * b * ab + c1 * b * b;
    const g = cg * a;
    const pen = th > ts ? th - ts : (th < ti ? th - ti : 0);
    let tope = 0;
    if (pen !== 0) {
      tope = -kto * pen - cto * w;
      if (tope * pen > 0) tope = 0;
    }
    const dw = (T0 + kp * Jeq * m1 + tdp - (Dp + ka * (aa + ab)) * w - Ksp * Math.sin(th - th0) - tc * Math.tanh(50 * w) - Jc * st * ct * r * r - g * r * st + tope) * iJp;
    const dr = (T1 * ct + ky * Jeq * m0 * ct + tdy - (Dy + kay * (aa + ab)) * r - tcy * Math.tanh(50 * r) + 2 * Jc * st * ct * w * r + g * w * st) / (Jy0 - Jc * st * st);
    return [w, dw, r, dr, m0 - a3 * a * aa, m1 - a3 * b * ab];
  }

  function rk4(x, v0, v1, tdp, tdy, C, h) {
    const [th, w, ps, r, a, b] = x;
    const k1 = derivada(th, w, ps, r, a, b, v0, v1, tdp, tdy, C);
    const h2 = 0.5 * h;
    const k2 = derivada(th + h2 * k1[0], w + h2 * k1[1], ps + h2 * k1[2], r + h2 * k1[3], a + h2 * k1[4], b + h2 * k1[5], v0, v1, tdp, tdy, C);
    const k3 = derivada(th + h2 * k2[0], w + h2 * k2[1], ps + h2 * k2[2], r + h2 * k2[3], a + h2 * k2[4], b + h2 * k2[5], v0, v1, tdp, tdy, C);
    const k4 = derivada(th + h * k3[0], w + h * k3[1], ps + h * k3[2], r + h * k3[3], a + h * k3[4], b + h * k3[5], v0, v1, tdp, tdy, C);
    const h6 = h / 6;
    const out = new Array(6);
    for (let i = 0; i < 6; i++) out[i] = x[i] + h6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]);
    return out;
  }

  function pasosRetardo(p, Ts) {
    const r = Math.round(p.retardo / (Ts / NSUB));
    return Math.trunc(Math.min(Math.max(r, 0), 2 * NSUB));
  }

  function avanzar(x, v, va, vb, tdp, tdy, C, h, n, nd) {
    for (let j = 0; j < n; j++) {
      const u = j >= nd ? v : (j + n >= nd ? va : vb);
      x = rk4(x, u[0], u[1], tdp, tdy, C, h);
    }
    return x;
  }

  function empuje(w, p, g, rinv) {
    const k = p.Dt * p.kf * p.rho * g;
    return w >= 0 ? k * w * w : -k * rinv * w * w;
  }

  function reaccion(w, p) {
    return p.kq * p.rho * w * Math.abs(w);
  }

  function politica(pol, o) {
    const n1 = pol.b1.length, n2 = pol.b2.length, n3 = pol.b3.length, ni = o.length;
    const h1 = new Float64Array(n1), h2 = new Float64Array(n2);
    for (let i = 0; i < n1; i++) {
      let s = 0;
      const row = pol.W1[i];
      for (let j = 0; j < ni; j++) s += row[j] * o[j];
      s += pol.b1[i];
      h1[i] = s > 0 ? s : 0;
    }
    for (let i = 0; i < n2; i++) {
      let s = 0;
      const row = pol.W2[i];
      for (let j = 0; j < n1; j++) s += row[j] * h1[j];
      s += pol.b2[i];
      h2[i] = s > 0 ? s : 0;
    }
    let mejor = -Infinity, jm = 0;
    const q = new Float64Array(n3);
    for (let i = 0; i < n3; i++) {
      let s = 0;
      const row = pol.W3[i];
      for (let j = 0; j < n2; j++) s += row[j] * h2[j];
      s += pol.b3[i];
      q[i] = s;
      if (s > mejor) { mejor = s; jm = i; }
    }
    return { j: jm, q };
  }

  const SEC_P = [0, 10, 10, -10, -10, 15, 15, 0, 0];
  const SEC_Y = [0, 0, 40, 40, -40, -40, 0, 0, 0];

  class Bloque {
    constructor(pol, ajustes) {
      this.pol = pol;
      this.a = Object.assign({}, ajustes);
      this.ini = false;
      this.q = null;
    }

    paso(cc, cg, modo, refManual, t) {
      const a = this.a, Ts = a.Ts, pol = this.pol;
      const theta = 2 * PI / 2880 * cc;
      const psiEnc = 2 * PI / 4096 * cg;
      if (!this.ini) {
        this.ini = true;
        this.fase = 0; this.signo = a.signo_guinada; this.psiIni = psiEnc; this.v1d = 0; this.tLim = -1; this.parado = 0; this.dir = -1;
        this.modoAnt = 0; this.tIni = t; this.tEsc = t; this.thAnt = theta; this.psAnt = psiEnc; this.u = [0, 0]; this.zp = 0; this.zy = 0;
        this.refp = 0; this.refy = 0; this.dv = [0, 0]; this.tSig = t; this.v = [0, 0]; this.primero = 1;
        this.tOk = 0; this.nre = 0; this.rpf = 0; this.ryf = 0;
      }
      if (this.parado === 0 && Math.abs(theta) * 180 / PI > a.paro_cabeceo_grados) this.parado = 1;
      if (this.parado === 0 && Math.abs(psiEnc) * 180 / PI > a.paro_guinada_grados) this.parado = 2;
      if (t >= this.tSig - 1e-6) {
        this.tSig = this.tSig + Ts;
        const mo = Math.round(modo);
        const wp = (theta - this.thAnt) / Ts;
        const wyEnc = (psiEnc - this.psAnt) / Ts;
        this.thAnt = theta; this.psAnt = psiEnc;
        if (this.parado === 1 || this.parado === 2) {
          const ok = a.rearme > 0 && mo > 0 && this.nre < a.rearme_max && Math.abs(theta) * 180 / PI < a.rearme_cab && Math.abs(wp) * 180 / PI < a.rearme_vcab
            && Math.abs(psiEnc) * 180 / PI < a.rearme_gui && Math.abs(wyEnc) * 180 / PI < a.rearme_vgui;
          this.tOk = ok ? this.tOk + Ts : 0;
          if (this.tOk >= a.rearme_t - 1e-6) { this.parado = 0; this.tOk = 0; this.nre += 1; }
        }
        if (mo <= 0 && this.parado > 0) { this.parado = 0; this.tOk = 0; }
        if (this.parado > 0 || mo <= 0) {
          this.u = [0, 0]; this.zp = 0; this.zy = 0; this.dv = [0, 0]; this.refp = 0; this.refy = 0; this.modoAnt = 0;
          this.v = [0, 0];
          if (this.fase === 1) { this.fase = 0; this.tIni = t; this.v1d = 0; }
        } else {
          if (this.fase === 0) {
            this.v = [0, 0]; this.u = [0, 0];
            if (t - this.tIni >= a.espera - 1e-6) {
              if (this.signo === 0) { this.fase = 1; this.psiIni = psiEnc; this.v1d = 0; this.tLim = -1; this.dir = -1; }
              else { this.fase = 2; this.modoAnt = 0; }
            }
          } else if (this.fase === 1) {
            this.v1d = lim(this.v1d + this.dir * a.rampa * Ts, a.Vdet);
            if (Math.abs(this.v1d) >= a.Vdet && this.tLim < 0) this.tLim = t + a.tdet;
            const v0d = lim(-a.kpd * theta - a.kdd * wp, a.V0det);
            const d = (psiEnc - this.psiIni) * 180 / PI;
            this.u = [v0d, this.v1d]; this.v = [v0d, this.v1d];
            if (Math.abs(d) >= a.umbral_grados) {
              this.signo = d > 0 ? this.dir : -this.dir;
              this.fase = 2; this.modoAnt = 0;
            } else if (this.tLim >= 0 && t >= this.tLim - 1e-6) {
              if (this.dir < 0) {
                this.dir = 1; this.v1d = 0; this.tLim = -1; this.psiIni = psiEnc;
                this.u = [v0d, 0]; this.v = [v0d, 0];
              } else {
                this.parado = 3; this.u = [0, 0]; this.v = [0, 0];
              }
            }
          }
          if (this.fase === 2 && this.parado === 0) {
            if (mo !== this.modoAnt) {
              this.tEsc = t; this.modoAnt = mo; this.zp = 0; this.zy = 0; this.primero = 1;
              this.rpf = theta; this.ryf = this.signo * psiEnc;
            }
            const tc = t - this.tEsc;
            let rp, ry;
            if (mo === 1) {
              const k = Math.min(Math.floor((tc + 1e-6) / 8), 8);
              rp = SEC_P[k]; ry = SEC_Y[k]; this.dv = [0, 0];
            } else if (mo === 2) {
              rp = 10; ry = 20;
              this.dv = [(tc + 1e-6 >= 20 && tc + 1e-6 < 23) ? a.dpert : 0, (tc + 1e-6 >= 40 && tc + 1e-6 < 43) ? a.dpert : 0];
            } else {
              rp = lim(refManual[0], a.refp_max); ry = refManual[1]; this.dv = [0, 0];
            }
            const rpt = rp * PI / 180, ryt = ry * PI / 180;
            if (a.vref_cab > 0) this.rpf = this.rpf + lim(rpt - this.rpf, a.vref_cab * PI / 180 * Ts);
            else this.rpf = rpt;
            if (a.vref_gui > 0) this.ryf = this.ryf + lim(envolver(ryt - this.ryf), a.vref_gui * PI / 180 * Ts);
            else this.ryf = ryt;
            this.refp = this.rpf; this.refy = this.ryf;
            const psi = this.signo * psiEnc, wy = this.signo * wyEnc;
            const ey = envolver(this.refy - psi);
            const ep = this.refp - theta;
            if (this.primero === 0) {
              this.zp = lim(this.zp + ep * Ts, 3 * pol.zn);
              this.zy = lim(this.zy * pol.fy + ey * Ts, 3 * pol.zyn);
            }
            this.primero = 0;
            const o = [ep / pol.thn, wp / pol.wn, this.refp / pol.thn, ey / pol.psn, wy / pol.rn, this.u[0] / pol.Vmax, this.u[1] / pol.Vmax, this.zp / pol.zn, this.zy / pol.zyn];
            const r = politica(pol, o);
            this.q = r.q; this.accion = r.j;
            this.u = [lim(this.u[0] + pol.A[r.j][0], a.Vsat), lim(this.u[1] + pol.A[r.j][1], a.Vsat)];
            this.v = [lim(this.u[0] + this.dv[0], a.Vsat), lim(this.u[1] + this.dv[1], a.Vsat)];
          }
        }
      }
      if (this.parado > 0) { this.v = [0, 0]; this.u = [0, 0]; }
      const s = this.signo !== 0 ? this.signo : 1;
      const reg = [theta * 180 / PI, s * psiEnc * 180 / PI, this.refp * 180 / PI, this.refy * 180 / PI, this.v[0], this.v[1], Math.round(modo), this.fase, this.parado, this.signo];
      return { v: [this.v[0], this.v[1]], reg };
    }
  }

  function gauss(rng) {
    let u = 0, v = 0;
    while (u === 0) u = rng();
    while (v === 0) v = rng();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * PI * v);
  }

  class Simulador {
    constructor(p, pol, ajustes, opciones) {
      this.p = Object.assign({}, p);
      this.pol = pol;
      this.aj = ajustes;
      this.op = Object.assign({ ruido: true, rng: Math.random }, opciones || {});
      this.reiniciar();
    }

    reiniciar() {
      const p = this.p, Ts = this.aj.Ts;
      this.C = constantes(p);
      this.nd = pasosRetardo(p, Ts);
      this.h = Ts / NSUB;
      const a = Math.exp(-Ts / Math.max(p.tauF !== undefined ? p.tauF : 0.5, 1e-3));
      this.kn = this.op.ruido ? [a, (p.sigF || 0) * Math.sqrt(1 - a * a)] : [0, 0];
      this.n = [0, 0];
      this.x = [0, 0, 0, 0, 0, 0];
      this.va = [0, 0]; this.vb = [0, 0];
      this.k = 0; this.t = 0;
      this.bloque = new Bloque(this.pol, this.aj);
      this.v = [0, 0]; this.reg = null;
    }

    medir(v, q) {
      let m = Math.round(v / q) * q;
      const pr = this.op.ruido ? this.p.pruido : 0;
      if (pr > 0 && this.op.rng() < pr) m += this.op.rng() < 0.5 ? q : -q;
      return m;
    }

    paso(modo, refManual, pert, dvExtra) {
      const p = this.p, x = this.x;
      const t = this.k * this.aj.Ts;
      this.t = t;
      const thm = this.medir(x[0], p.qp), psm = this.medir(x[2], p.qy);
      const cc = Math.round(thm / p.qp), cg = Math.round(psm / p.qy);
      const r = this.bloque.paso(cc, cg, modo, refManual, t);
      this.v = r.v; this.reg = r.reg;
      let n0 = 0, n1 = 0;
      if (this.kn[1] > 0) {
        const C = this.C;
        this.n = [this.kn[0] * this.n[0] + this.kn[1] * gauss(this.op.rng), this.kn[0] * this.n[1] + this.kn[1] * gauss(this.op.rng)];
        const a = x[4], b = x[5];
        n0 = this.n[0] * (C[4] * a * Math.abs(a) + C[5] * a * a);
        n1 = this.n[1] * (C[6] * b * Math.abs(b) + C[7] * b * b) * Math.cos(x[0]);
      }
      if (pert) {
        const e = pert(t, x);
        n0 += e[0]; n1 += e[1];
      }
      const u = [r.v[0], r.v[1]];
      if (dvExtra && r.reg[8] === 0 && Math.round(modo) > 0 && this.bloque.fase === 2) {
        const V = this.aj.Vsat;
        u[0] = lim(u[0] + dvExtra[0], V); u[1] = lim(u[1] + dvExtra[1], V);
        r.v = [u[0], u[1]]; r.reg[4] = u[0]; r.reg[5] = u[1];
      }
      this.x = avanzar(x, u, this.va, this.vb, n0, n1, this.C, this.h, NSUB, this.nd);
      this.vb = this.va; this.va = u;
      this.k += 1;
      return r;
    }
  }

  return { constantes, derivada, rk4, avanzar, envolver, politica, Bloque, Simulador, empuje, reaccion, SEC_P, SEC_Y, NSUB };
})();

if (typeof module !== 'undefined') module.exports = Aero;
