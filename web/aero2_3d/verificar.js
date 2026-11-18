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
console.log(`pasos ${N}: dif estado ${dx.toExponential(2)}, dif voltaje ${dv.toExponential(2)}, dif registro ${dr.toExponential(2)}, primer paso distinto ${primera}`);
