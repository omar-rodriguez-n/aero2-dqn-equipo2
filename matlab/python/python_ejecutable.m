function exe = python_ejecutable()
exe = '';
try
    pe = pyenv;
    exe = char(pe.Executable);
catch
end
if isempty(exe)
    if ispc
        exe = 'python';
    else
        exe = 'python3';
    end
end
end
