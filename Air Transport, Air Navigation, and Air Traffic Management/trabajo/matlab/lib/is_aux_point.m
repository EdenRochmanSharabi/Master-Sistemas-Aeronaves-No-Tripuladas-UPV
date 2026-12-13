function tf = is_aux_point(names)
% True for the aux points FIX-k / FIX+k of a fly-by turn (add_flyby_turns).
tf = ~cellfun(@isempty, regexp(cellstr(names), '^\w+[-+]\d+$', 'once'));
end
