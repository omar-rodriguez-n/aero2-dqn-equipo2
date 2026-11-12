function p = p_normalizado(a0, a1, cc, kp, kn, cp, cn, dzp, dzn, tm, pnom)
p = pnom;
p.Jp = 1;
p.Ksp = a0;
p.Dp = a1;
p.tc = cc;
p.Kp = kp;
p.Kn = kn;
p.cp = cp;
p.cn = cn;
p.dzp = dzp;
p.dzn = dzn;
p.tm = tm;
end
