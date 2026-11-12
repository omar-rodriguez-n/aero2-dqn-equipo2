function tau = aero2_par_rotor(u, p)
u = min(max(u, -p.Vmax), p.Vmax);
vp = max(u - p.dzp, 0);
vn = max(-u - p.dzn, 0);
tau = p.Kp*((1 - p.cp)*vp + p.cp*vp.^2/p.Vmax) - p.Kn*((1 - p.cn)*vn + p.cn*vn.^2/p.Vmax);
end
