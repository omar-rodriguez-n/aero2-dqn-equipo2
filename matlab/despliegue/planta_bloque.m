function thdd = planta_bloque(theta, omega, tau_r, td, planta)
thdd = (tau_r + td - planta.Dp*omega - planta.Ksp*sin(theta) - planta.tc*tanh(omega/0.02))/planta.Jp;
end
