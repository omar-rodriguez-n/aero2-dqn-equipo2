function i = gemelo_corriente(v, w0, w1, p)
e0 = v - min(max(v, -p.Vd), p.Vd);
e1 = -v - min(max(-v, -p.Vd), p.Vd);
i = [(e0 - p.ki*w0)/p.Ri, (e1 - p.ki*w1)/p.Ri];
end
