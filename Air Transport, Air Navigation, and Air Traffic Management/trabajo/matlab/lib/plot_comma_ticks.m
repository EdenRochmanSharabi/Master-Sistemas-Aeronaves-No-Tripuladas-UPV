function plot_comma_ticks(f)
% Writes the decimal tick labels of every axis of figure f with a decimal
% comma (Spanish style), freezing those ticks. Call it once the limits are final.
for ax = findall(f, 'Type', 'axes')'
    for r = [ax.XAxis(:); ax.YAxis(:)]'
        n = nnz(contains(r.TickLabels, '.'));
        fprintf(2, '%s [devlog] plot_comma_ticks.axis ticks=%d with_comma=%d\n', ...
                char(datetime('now', 'Format', 'HH:mm:ss')), numel(r.TickValues), n);
        if n == 0, continue; end
        r.TickValues = r.TickValues;
        r.TickLabels = strrep(r.TickLabels, '.', ',');
    end
end
end
