function b = bloque_dqn(pol, Ts, Vsat, th_paro)
W1 = pol.W1;
zn = 1;
if size(W1, 2) == 4
    W1 = [W1, zeros(size(W1, 1), 1)];
elseif isfield(pol, 'zn')
    zn = pol.zn;
end
b = struct('W1', W1, 'b1', pol.b1(:), 'W2', pol.W2, 'b2', pol.b2(:), 'W3', pol.W3, 'b3', pol.b3(:), 'A', pol.A(:), ...
    'thn', pol.thn, 'wn', pol.wn, 'zn', zn, 'Vmax', pol.Vmax, 'Ts', Ts, 'Vsat', Vsat, 'th_paro', th_paro);
end
