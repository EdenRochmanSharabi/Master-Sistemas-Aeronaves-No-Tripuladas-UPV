function des = split_for_flaps(des, toFix, vFlap, cfgBefore, hMaxApFt, why)
% Splits the leg of the descent schedule that ends at toFix (flown in approach
% configuration, flap 15) where its straight path and linear IAS reach vFlap,
% the speed at which flap 15 is selected; before that point the leg is flown
% in configuration cfgBefore (e.g. 'flap5').
% Input:  des = schedule {name, d NM, h ft, cas kt, config, leg label, desc};
%         toFix = fix ending the leg; vFlap (kt); hMaxApFt = BADA Hmax,AP (ft);
%         why = origin of vFlap, appended to the description
% Output: des with the row FLAP15 (labels: leg + 'a' before, leg + 'b' flap 15);
%         no split when a part would be shorter than constants().MIN_SUBLEG_NM
i = find(strcmp(des(:,1), toFix)); a = des(i-1,:); b = des(i,:);
fr = (a{4} - vFlap) / (a{4} - b{4});
assert(fr > 0 && fr < 1, 'split_for_flaps: %g kt is not between %g and %g kt', vFlap, a{4}, b{4});
h = a{3} + fr*(b{3} - a{3});
assert(h <= hMaxApFt, 'split_for_flaps: flap 15 at %.0f ft, above %g ft', h, hMaxApFt);
C = constants(); len = b{2} - a{2};
if fr*len < C.MIN_SUBLEG_NM, return; end                                % no split: all flap 15
if (1 - fr)*len < C.MIN_SUBLEG_NM, des{i,5} = cfgBefore; return; end    % no split: flap 15 at the fix
row = {'FLAP15', a{2} + fr*(b{2} - a{2}), h, vFlap, cfgBefore, [b{6} 'a'], ...
       sprintf('PTH %s → selección de flap 15, decelerando %g → %g kt con %s (%s)', a{1}, a{4}, vFlap, ...
               strrep(cfgBefore, 'flap', 'flap '), why)};
des{i,6} = [b{6} 'b'];
des = [des(1:i-1,:); row; des(i:end,:)];
end
