function d = gemelo_derivada(x, v, td, C)
v1 = -v;
e0 = v - 0.5*(abs(v + C(4)) - abs(v - C(4)));
e1 = v1 - 0.5*(abs(v1 + C(4)) - abs(v1 - C(4)));
a = x(3);
b = x(4);
aa = abs(a);
ab = abs(b);
tau = C(5)*a*aa + C(6)*a*a - C(7)*b*ab - C(8)*b*b;
d = [x(2)
    (tau + td - (C(10) + C(11)*(aa + ab))*x(2) - C(12)*sin(x(1) - C(14)) - C(13)*tanh(50*x(2)))*C(9)
    C(1)*e0 - C(2)*a - C(3)*a*aa
    C(1)*e1 - C(2)*b - C(3)*b*ab];
end
