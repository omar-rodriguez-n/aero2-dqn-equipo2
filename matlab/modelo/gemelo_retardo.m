function nd = gemelo_retardo(p, Ts, n)
nd = min(max(round(p.retardo/(Ts/n)), 0), 2*n);
end
