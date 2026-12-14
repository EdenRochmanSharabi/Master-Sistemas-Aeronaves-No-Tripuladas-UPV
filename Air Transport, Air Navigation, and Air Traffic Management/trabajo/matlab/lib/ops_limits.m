function O = ops_limits()
% Operational limits read by name from data/ops_limits.csv (value, unit and
% source of each one live in the file).
% Output: O = struct, one field per row (nombre -> valor)
persistent K
if isempty(K)
    T = readtable(fullfile(fileparts(mfilename('fullpath')), '..', 'data', 'ops_limits.csv'), ...
                  'TextType', 'string');
    K = cell2struct(num2cell(T.valor), cellstr(T.nombre), 1);
end
O = K;
end
