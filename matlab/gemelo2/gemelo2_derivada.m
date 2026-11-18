function dx = gemelo2_derivada(x, v0, v1, tdp, tdy, C)
th = x(1); w = x(2); r = x(4); a = x(5); b = x(6);
Vd = C(4);
e0 = v0 - 0.5*(abs(v0 + Vd) - abs(v0 - Vd));
e1 = v1 - 0.5*(abs(v1 + Vd) - abs(v1 - Vd));
aa = abs(a); ab = abs(b);
m0 = C(1)*e0 - C(2)*a;
m1 = C(1)*e1 - C(2)*b;
st = sin(th); ct = cos(th);
T0 = C(5)*a*aa + C(6)*a*a;
T1 = C(7)*b*ab + C(8)*b*b;
g = C(22)*a;
if th > C(25)
    pen = th - C(25);
elseif th < C(24)
    pen = th - C(24);
else
    pen = 0;
end
tope = 0;
if pen ~= 0
    tope = -C(26)*pen - C(27)*w;
    if tope*pen > 0
        tope = 0;
    end
end
dw = (T0 + C(20)*C(23)*m1 + tdp - (C(10) + C(11)*(aa + ab))*w - C(12)*sin(th - C(14)) - C(13)*tanh(50*w) - C(16)*st*ct*r*r - g*r*st + tope)*C(9);
dr = (T1*ct + C(21)*C(23)*m0*ct + tdy - (C(17) + C(19)*(aa + ab))*r - C(18)*tanh(50*r) + 2*C(16)*st*ct*w*r + g*w*st)/(C(15) - C(16)*st*st);
dx = [w; dw; r; dr; m0 - C(3)*a*aa; m1 - C(3)*b*ab];
end
