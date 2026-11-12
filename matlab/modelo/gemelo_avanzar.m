function x = gemelo_avanzar(x, v, v1, v2, td, C, h, n, nd)
for j = 0:n-1
    if j >= nd
        va = v;
    elseif j + n >= nd
        va = v1;
    else
        va = v2;
    end
    x = gemelo_rk4(x, va, td, C, h);
end
end
