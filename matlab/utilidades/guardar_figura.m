function guardar_figura(f, archivo)
set(f, 'PaperPositionMode', 'auto', 'InvertHardcopy', 'off');
print(f, archivo, '-dpng', '-r130');
end
