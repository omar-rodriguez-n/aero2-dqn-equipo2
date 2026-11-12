function [a, q] = politica_dqn(pol, o)
h = max(pol.W1*o + pol.b1, 0);
h = max(pol.W2*h + pol.b2, 0);
q = pol.W3*h + pol.b3;
[~, a] = max(q);
end
