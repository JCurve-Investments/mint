"""Reviewer b, part 5: empty or boilerplate fields."""
import json,glob,re,collections,difflib
E={};[E.__setitem__((e:=json.load(open(f)))['code'],e) for f in glob.glob('/home/user/mint/research/p226/teams/*/entries/*.json')]
K='aim why_unresolved missing fix test corrected_result evidence_needed'.split();N=lambda s:re.sub(r'[\d.,+-]+','#',str(s or '')).strip().lower()
for k in K:
    e=[c for c in E if not str(E[c].get(k) or '').strip() or str(E[c].get(k)).strip().lower() in('none','n/a','-')];cnt=collections.defaultdict(list);[cnt[N(E[c].get(k))].append(c) for c in E]
    L=sorted(len(str(E[c].get(k) or '')) for c in E);print(f'\n== {k}: empty {e}; length min/median {L[0]}/{L[113]}')
    for t,c in sorted(cnt.items(),key=lambda x:-len(x[1])):
        if len(c)>1: print('  SAME',len(c),c if len(c)<45 else c[:45],'|',t[:160])
    print('  SHORT',[(c,E[c][k]) for c in E if 0<len(str(E[c].get(k) or ''))<25][:25])
