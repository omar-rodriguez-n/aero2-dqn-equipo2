function estilo_figura(f)
c = colores_galaxia();
set(f, 'Color', c.fondo, 'InvertHardcopy', 'off');
ax = findall(f, 'Type', 'axes');
for i = 1:numel(ax)
    set(ax(i), 'Color', c.ejes, 'XColor', c.texto, 'YColor', c.texto, 'GridColor', c.rejilla, 'GridAlpha', 0.35, 'FontSize', 10, 'LineWidth', 0.8);
    set(get(ax(i), 'Title'), 'Color', c.texto);
    set(get(ax(i), 'XLabel'), 'Color', c.texto);
    set(get(ax(i), 'YLabel'), 'Color', c.texto);
end
lg = findall(f, 'Type', 'legend');
for i = 1:numel(lg)
    set(lg(i), 'Color', c.ejes, 'TextColor', c.texto, 'EdgeColor', c.rejilla);
end
end
