function rei = disenar_rei(p, Ts, polos)
if nargin < 3
    polos = [-2, -2 + 1.2i, -2 - 1.2i];
end
if isfield(p, 'tipo') && strcmp(p.tipo, 'gemelo')
    p = gemelo_modelo_lineal(p);
end
a0 = p.Ksp/p.Jp;
a1 = p.Dp/p.Jp;
b = 0.5*(p.Kp + p.Kn)/p.Jp;
A = [0 1 0; -a0 -a1 0; -1 0 0];
B = [0; b; 0];
M = expm([A B; zeros(1, 4)]*Ts);
Ad = M(1:3, 1:3);
Bd = M(1:3, 4);
zd = exp(polos(:)*Ts);
Co = [Bd, Ad*Bd, Ad*Ad*Bd];
K = [0 0 1]/Co*polyvalm(real(poly(zd)), Ad);
rei.K = K;
rei.Ts = Ts;
rei.polos = polos;
rei.polos_z = zd;
rei.polos_lazo_cerrado = eig(Ad - Bd*K);
end
