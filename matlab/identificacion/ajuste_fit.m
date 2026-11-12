function F = ajuste_fit(y, yh)
F = 100*(1 - norm(y(:) - yh(:))/norm(y(:) - mean(y(:))));
end
