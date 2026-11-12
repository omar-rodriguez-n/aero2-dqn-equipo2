function tau = rotor_bloque(u, planta)
u = min(max(u, -planta.Vmax), planta.Vmax);
vp = max(u - planta.dzp, 0);
vn = max(-u - planta.dzn, 0);
tau = planta.Kp*((1 - planta.cp)*vp + planta.cp*vp^2/planta.Vmax) - planta.Kn*((1 - planta.cn)*vn + planta.cn*vn^2/planta.Vmax);
end
