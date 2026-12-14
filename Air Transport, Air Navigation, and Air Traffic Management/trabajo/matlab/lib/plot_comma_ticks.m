function plot_comma_ticks(f)
% Writes the decimal tick labels of every axis of figure f with a decimal
% comma (Spanish style), freezing those ticks. Call it once the limits are final.
% Input:
%        f = figure handle whose axes are modified
% Output:
%        none; the tick labels of f are changed in place
for ax = findall(f, 'Type', 'axes')'
    for r = [ax.XAxis(:); ax.YAxis(:)]'
        r.Exponent = 0;
        n =nnz(contains(r.TickLabels, '.'));
        if n == 0
            continue;
        end
        r.TickValues = r.TickValues;
        r.TickLabels = strrep(r.TickLabels, '.', ',');
    end
end
end
