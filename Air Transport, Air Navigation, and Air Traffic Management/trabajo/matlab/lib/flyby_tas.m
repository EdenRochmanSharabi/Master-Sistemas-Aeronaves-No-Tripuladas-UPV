function tas = flyby_tas(wp, iasNoLimitKt, iasMaxDefault)
% TAS (kt) for the fly-by turn at each fix, from the table limits (not the
% BADA profile): IAS max of the fix (iasNoLimitKt where it is the "no limit"
% value iasMaxDefault) at the minimum altitude of the fix (ISA, cas2tas).
% Input:  wp with ias_max (kt) and alt_min (ft); iasNoLimitKt, iasMaxDefault (kt)
KTS2MPS = 1852/3600; FT2M = 0.3048;
ias = [wp.ias_max]; ias(ias >= iasMaxDefault) = iasNoLimitKt;
tas = arrayfun(@(v, h) cas2tas(v*KTS2MPS, h*FT2M), ias, [wp.alt_min]) / KTS2MPS;
end
