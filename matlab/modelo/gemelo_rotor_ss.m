function w = gemelo_rotor_ss(v, p)
e = v - min(max(v, -p.Vd), p.Vd);
a1 = p.kt/p.Rm;
a2 = p.kt*p.km/p.Rm + p.kv;
a3 = p.kq*p.rho;
if a3 < 1e-15
    w = a1*e/a2;
else
    w = sign(e).*(-a2 + sqrt(a2^2 + 4*a3*a1*abs(e)))/(2*a3);
end
end
