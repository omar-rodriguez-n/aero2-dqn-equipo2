function mostrar_tabla(encabezados, filas)
nombres = matlab.lang.makeUniqueStrings(matlab.lang.makeValidName(encabezados));
disp(cell2table(filas, 'VariableNames', nombres));
end
