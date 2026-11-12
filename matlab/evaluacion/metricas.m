function m = metricas(S, Ts)
ref = S.refc;
n = numel(S.th);
e = ref(1:n) - S.th;
d = 180/pi;
m.IAE = sum(abs(e))*Ts*d;
m.ISE = sum(e.^2)*Ts*d^2;
m.TV = sum(abs(diff(S.u)));
m.energia = sum(S.u.^2)*Ts;
M = round(2/Ts);
fines = [find(abs(diff(ref)) > 1e-9) - 1; numel(ref) - 1];
ss = zeros(numel(fines), 1);
for i = 1:numel(fines)
    i1 = min(fines(i), n - 1);
    i0 = max(i1 - M + 1, 1);
    ss(i) = mean(abs(e(i0:i1)))*d;
end
m.ess = mean(ss);
m.essmax = max(ss);
inicios = [1; find(abs(diff(ref)) > 1e-9) + 1];
limites = [inicios(2:end) - 1; numel(ref)];
Mp = [];
ts = [];
for i = 2:numel(inicios)
    k0 = inicios(i);
    k1 = min(limites(i), n);
    if isfield(S, 'pert')
        p = find(S.pert(k0:k1), 1);
        if ~isempty(p)
            k1 = k0 + p - 2;
        end
    end
    if k1 <= k0
        continue
    end
    paso = ref(k0) - ref(k0 - 1);
    y = S.th(k0:k1);
    Mp(end+1) = 100*max(0, max((y - ref(k0))*sign(paso)))/abs(paso);
    fuera = find(abs(y - ref(k0)) > max(0.05*abs(paso), 0.5*pi/180), 1, 'last');
    if isempty(fuera)
        fuera = 0;
    end
    ts(end+1) = fuera*Ts;
end
if isempty(Mp)
    m.Mp = 0;
    m.ts = 0;
else
    m.Mp = max(Mp);
    m.ts = mean(ts);
end
if isfield(S, 'pert') && any(S.pert(1:n))
    activo = conv(double(S.pert(1:n)), ones(round(3/Ts), 1));
    m.dmax = max(abs(e(activo(1:n) > 0)))*d;
else
    m.dmax = 0;
end
m.completo = n == numel(ref);
end
