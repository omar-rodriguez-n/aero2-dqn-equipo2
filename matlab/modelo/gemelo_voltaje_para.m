function u = gemelo_voltaje_para(th, p)
obj = p.Ksp*sin(th - p.th0);
lo = -p.Vmax;
hi = p.Vmax;
for i = 1:60
    m = 0.5*(lo + hi);
    if gemelo_par_estatico(m, p) < obj
        lo = m;
    else
        hi = m;
    end
end
u = 0.5*(lo + hi);
end
