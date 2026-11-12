function tau = gemelo_par_estatico(u, p)
u = min(max(u, -p.Vmax), p.Vmax);
C = gemelo_constantes(p);
a = gemelo_rotor_ss(u, p);
b = gemelo_rotor_ss(-u, p);
tau = C(5)*a.*abs(a) + C(6)*a.*a - C(7)*b.*abs(b) - C(8)*b.*b;
end
