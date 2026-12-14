function tf = is_aux_point(names)
% True for the aux points FIX-k / FIX+k of a fly-by turn (add_flyby_turns).
% Input:
%        names = fix names, cell array of char (or string array)
% Output:
%        tf = logical array, same size as names, true where the name has the
%             form FIX-k or FIX+k (word characters, then - or +, then digits)
tf = ~cellfun(@isempty, regexp(cellstr(names), '^\w+[-+]\d+$', 'once'));
end
