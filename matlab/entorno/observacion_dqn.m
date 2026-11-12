function o = observacion_dqn(m, e, west, ref, u, z)
switch m.modo
    case 'incremental'
        o = [e/m.thn; west/m.wn; ref/m.thn; u/m.Vmax];
    case 'incremental_integral'
        o = [e/m.thn; west/m.wn; ref/m.thn; u/m.Vmax; z/m.zn];
    case 'absoluto_integral'
        o = [e/m.thn; west/m.wn; ref/m.thn; z/m.zn];
    otherwise
        o = [e/m.thn; west/m.wn; ref/m.thn];
end
end
