function r = recompensa_dqn(e, west, du, u, cfg, Vmax)
R = cfg.rec;
en = e/cfg.thn;
wn = west/cfg.wn;
switch R.tipo
    case 'cuadratica'
        r = -(R.we*en^2 + R.wv*wn^2 + R.wdu*(du/Vmax)^2 + R.wu*(u/Vmax)^2);
    case 'absoluta'
        r = -(R.we*abs(en) + R.wv*abs(wn) + R.wdu*abs(du)/Vmax + R.wu*abs(u)/Vmax);
    case 'gauss'
        gs = exp(-(e/R.sig)^2);
        if isfield(R, 'sig2') && R.sig2 > 0
            gs = 0.5*gs + 0.5*exp(-(e/R.sig2)^2);
        end
        r = gs - R.we*abs(en) - R.wv*wn^2 - R.wdu*(du/Vmax)^2;
    otherwise
        error('Recompensa desconocida: %s', R.tipo);
end
end
