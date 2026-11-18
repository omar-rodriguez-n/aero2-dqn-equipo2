const Aero = require('./sim.js');
const fs = require('fs');
const d = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const p = d.plantas.nominal;
function mano(t, x) {
  if (t >= 15.0 && t < 15.5) return [0, p.Jy0 * 0.8 / 0.5];
  if (t >= 26.0 && t < 32.0) return [0, -0.3 * (x[2] - 35 * Math.PI / 180) - 0.08 * x[3]];
  if (t >= 42.0 && t < 42.3) return [p.Jp * 0.5 / 0.3, 0];
  if (t >= 50.0 && t < 53.0) return [-0.3 * (x[0] + 10 * Math.PI / 180) - 0.08 * x[1], 0];
  return [0, 0];
}
const sim = new Aero.Simulador(p, d.pol, d.ajustes, { ruido: false });
const N = d.ref.V.length;
let dx = 0, dv = 0, dr = 0, primera = -1;
for (let k = 0; k < N; k++) {
  const X = sim.x.slice();
  const r = sim.paso(3, [0, 0], mano);
  for (let i = 0; i < 6; i++) dx = Math.max(dx, Math.abs(X[i] - d.ref.X[k][i]));
  const e = Math.max(Math.abs(r.v[0] - d.ref.V[k][0]), Math.abs(r.v[1] - d.ref.V[k][1]));
  if (e > 1e-9 && primera < 0) primera = k;
  dv = Math.max(dv, e);
  for (let i = 0; i < 10; i++) dr = Math.max(dr, Math.abs(r.reg[i] - d.ref.R[k][i]));
}
function golpe(t, x) {
  if (t >= 10.0 && t < 10.3) return [p.Jp * 3.0 / 0.3, 0];
  return [0, 0];
}
const sim2 = new Aero.Simulador(p, d.pol, d.ajustes, { ruido: false });
let dx2 = 0, dv2 = 0, thmax = -1e9;
for (let k = 0; k < d.ref2.V.length; k++) {
  const X = sim2.x.slice();
  const r = sim2.paso(3, [0, 0], golpe);
  for (let i = 0; i < 6; i++) dx2 = Math.max(dx2, Math.abs(X[i] - d.ref2.X[k][i]));
  dv2 = Math.max(dv2, Math.abs(r.v[0] - d.ref2.V[k][0]), Math.abs(r.v[1] - d.ref2.V[k][1]));
  thmax = Math.max(thmax, r.reg[0]);
}
console.log(`golpe contra el tope: dif estado ${dx2.toExponential(2)}, dif voltaje ${dv2.toExponential(2)}, theta max ${thmax.toFixed(1)}`);
console.log(`pasos ${N}: dif estado ${dx.toExponential(2)}, dif voltaje ${dv.toExponential(2)}, dif registro ${dr.toExponential(2)}, primer paso distinto ${primera}`);
