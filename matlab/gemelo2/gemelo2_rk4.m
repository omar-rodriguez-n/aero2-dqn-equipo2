function x = gemelo2_rk4(x, v0, v1, tdp, tdy, C, h)
k1 = gemelo2_derivada(x, v0, v1, tdp, tdy, C);
k2 = gemelo2_derivada(x + 0.5*h*k1, v0, v1, tdp, tdy, C);
k3 = gemelo2_derivada(x + 0.5*h*k2, v0, v1, tdp, tdy, C);
k4 = gemelo2_derivada(x + h*k3, v0, v1, tdp, tdy, C);
x = x + h/6*(k1 + 2*k2 + 2*k3 + k4);
end
