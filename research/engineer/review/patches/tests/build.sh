#!/bin/sh
# builds /tmp/eng_revpatch/theirs (REF_all, MIX_all, CHECK_M8) and /final (the reviewer's patches) from the read-only clones in /tmp/fw; then: python3 -B clean.py 2027-4-6 101 102 103 104 ; faults.py ; faults2.py ; faults3.py ; mend.py ; look.py final
R=/home/user/mint/research/engineer; W=/tmp/eng_revpatch
one() { d=$W/$1/$2/$(dirname "$3"); mkdir -p "$d"; cp "/tmp/fw/$2/$3" "$d/"; chmod u+w "$W/$1/$2/$3"; (cd "$W/$1/$2" && patch -p1 < "$4"); }
for v in theirs final; do rm -rf "${W:?}/$v"; done
one theirs xkvkx8 research/refine/forward/refined.py $R/faults/patches/REF_all.patch; one theirs vfmj4x research/grand3/forward_mix/mix.py $R/faults/patches/MIX_all.patch; one theirs sac4s0 research/forward_checks/daily_check.py $R/faults/patches/CHECK_M8_watch_upstream.patch
one final xkvkx8 research/refine/forward/refined.py $R/review/patches/REF_final.patch; one final vfmj4x research/grand3/forward_mix/mix.py $R/review/patches/MIX_final.patch; one final sac4s0 research/forward_checks/daily_check.py $R/review/patches/CHECK_final.patch
for v in theirs final; do cp /tmp/fw/vfmj4x/research/grand3/forward_mix/test_mix.py $W/$v/vfmj4x/research/grand3/forward_mix/; cp /tmp/fw/vfmj4x/research/grand3/forward_mix/RULES.md $W/$v/vfmj4x/research/grand3/forward_mix/; done
