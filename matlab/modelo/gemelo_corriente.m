function i = gemelo_corriente(v, w0, w1, p)
e0 = v - min(max(v, -p.Vd), p.Vd);
e1 = -v - min(max(-v, -p.Vd), p.Vd);
i = [(e0 - p.km*w0)/p.Rm, (e1 - p.km*w1)/p.Rm];
end
