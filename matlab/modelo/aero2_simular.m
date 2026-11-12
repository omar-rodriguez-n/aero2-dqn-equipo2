function [th, w] = aero2_simular(u, p, Ts, x0, n)
if nargin < 4 || isempty(x0)
    x0 = [0; 0];
end
if nargin < 5
    n = 1;
end
N = numel(u);
th = zeros(N, 1);
w = zeros(N, 1);
x = [x0(1); x0(2); 0];
for k = 1:N
    th(k) = x(1);
    w(k) = x(2);
    x = aero2_paso(x, u(k), 0, p, Ts, n);
end
end
