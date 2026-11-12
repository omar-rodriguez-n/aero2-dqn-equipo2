function [k, c, dz] = ajustar_rama(v, g, Vmax)
mejor = inf;
k = 0; c = 0; dz = 0;
for dzc = 0:0.05:3
    a = max(v - dzc, 0);
    X = [a, a.^2/Vmax];
    coef = X\g;
    if coef(2) < 0
        coef = [X(:, 1)\g; 0];
    end
    if coef(1) < 0
        coef = [0; X(:, 2)\g];
    end
    s = sum((g - X*coef).^2);
    if s < mejor && sum(coef) > 0
        mejor = s;
        k = sum(coef);
        c = coef(2)/k;
        dz = dzc;
    end
end
end
