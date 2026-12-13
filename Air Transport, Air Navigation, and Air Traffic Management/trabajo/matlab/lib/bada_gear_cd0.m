function cd0 = bada_gear_cd0(opfFile)
% Landing gear drag increment CD0,LDG of a BADA 3 OPF file (manual 6.4.5,
% dataline 10: 'CD 2 DOWN' of the Gear block), not read by LoadAircraftBADA.
% Input:  opfFile = path of the .OPF file
% Output: cd0 = CD0,LDG (dimensionless)
txt = fileread(opfFile);
tok = regexp(txt, 'Gear\s*/\s*CD\s+1\s+UP\s*/\s*CD\s+2\s+DOWN\s+(\S+)', 'tokens', 'once');
assert(~isempty(tok), 'bada_gear_cd0: no Gear DOWN line in %s', opfFile);
cd0 = str2double(tok{1});
end
