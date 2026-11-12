function x = gemelo_rk4(x, v, td, C, h)
k1 = gemelo_derivada(x, v, td, C);
k2 = gemelo_derivada(x + 0.5*h*k1, v, td, C);
k3 = gemelo_derivada(x + 0.5*h*k2, v, td, C);
k4 = gemelo_derivada(x + h*k3, v, td, C);
x = x + h/6*(k1 + 2*k2 + 2*k3 + k4);
end
